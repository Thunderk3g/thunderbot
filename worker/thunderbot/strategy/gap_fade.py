"""Opening-gap fade (intraday, MIS): bet that a large opening gap gives some of itself back.

The one family of intraday setups with a reported gross move above retail costs on NSE stocks is the
fade of large opening gaps (practitioner studies; see reports/Making the intraday desk profitable.md).
On the desk's own 40 days of Nifty 100 bars, fading gaps of 2% or more, entered at 09:30 and held to the
flatten time, made about +0.19% a trade before costs (133 trades; not significant).

The rule: after the first 15 minutes, if the stock opened at least ``min_gap_pct`` away from the
previous close and the first 15 minutes have not already filled most of the gap, trade against the
gap. The stop sits just beyond the first 15 minutes' extreme; the target is the previous close, the
level a filled gap returns to.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from ..models import Candle, Product, Side, Signal
from .base import Strategy


@dataclass
class GapFadeParams:
    min_gap_pct: float = 2.0  # gaps smaller than this carried no edge in the desk's data
    entry_bars: int = 3  # wait this many bars (15 minutes) before fading
    max_filled: float = 0.6  # skip if the first 15 minutes already gave back this share of the gap
    stop_buffer_pct: float = 0.1  # stop this far beyond the first 15 minutes' extreme
    allow_short: bool = True


class GapFade(Strategy):
    name = "gap_fade"
    label = "Opening-gap fade"
    description = (
        "Fades a stock that opened at least 2% away from the previous close, at 09:30, if the first 15 minutes "
        "have not already filled most of the gap. Stop beyond the first 15 minutes' extreme, target the previous close."
    )
    params_cls = GapFadeParams
    param_specs = [
        {"name": "min_gap_pct", "label": "Smallest gap %", "type": "float", "min": 0.5, "max": 8.0, "step": 0.1},
        {"name": "entry_bars", "label": "Wait N bars", "type": "int", "min": 1, "max": 12, "step": 1},
        {"name": "max_filled", "label": "Skip if this share already filled", "type": "float", "min": 0.1, "max": 1.0, "step": 0.05},
    ]

    def __init__(self, params: GapFadeParams | None = None) -> None:
        self.p = params or GapFadeParams()
        self._fired: set[str] = set()

    def reset_day(self) -> None:
        self._fired.clear()

    def on_bar(self, symbol: str, session_bars: Sequence[Candle], prior_bars: Sequence[Candle] = ()) -> Signal | None:
        p = self.p
        if symbol in self._fired or len(session_bars) != p.entry_bars or not prior_bars:
            return None
        prev_close = prior_bars[-1].close
        if prior_bars[-1].ts.date() >= session_bars[0].ts.date() or prev_close <= 0:
            return None
        self._fired.add(symbol)  # one look per stock per day, at the entry bar
        open_ = session_bars[0].open
        gap = open_ - prev_close
        if abs(gap) / prev_close * 100 < p.min_gap_pct:
            return None
        up = gap > 0
        if up and not p.allow_short:  # a gap up is faded by selling short; a gap down by buying
            return None
        last = session_bars[-1]
        filled = (open_ - last.close) / gap  # share of the gap already given back
        if filled >= p.max_filled:
            return None
        hi = max(b.high for b in session_bars)
        lo = min(b.low for b in session_bars)
        side = Side.SELL if up else Side.BUY
        entry = last.close
        stop = hi * (1 + p.stop_buffer_pct / 100) if up else lo * (1 - p.stop_buffer_pct / 100)
        target = prev_close
        if (side is Side.SELL and not (target < entry < stop)) or (side is Side.BUY and not (stop < entry < target)):
            return None
        return Signal(
            symbol=symbol, side=side, product=Product.MIS, entry=round(entry, 2), stop=round(stop, 2), target=round(target, 2),
            strategy=self.name, ts=last.ts,
            reason=(f"Opened {abs(gap) / prev_close * 100:.1f}% {'above' if up else 'below'} the previous close {prev_close:.2f}; "
                    f"{max(filled, 0) * 100:.0f}% of the gap filled in the first 15 minutes"),
            features={"gap_pct": round(gap / prev_close * 100, 2), "filled": round(filled, 3), "prev_close": round(prev_close, 2),
                      "bars_into_session": len(session_bars)},
        )
