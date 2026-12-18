"""A daily archive of intraday bars, so the model's history is not capped at Yahoo's 60 days.

Yahoo serves 5-minute bars for the last 60 days only, which caps the model at about 40 trading days and
makes every evaluation small. The training job writes each finished day it fetched to ``bar_archive``
(one row per day, every symbol in it) and reads older days back, so the history grows by a day a day.

Rows are compact: bar times as minutes after 09:15, prices to two decimals. A day of 100 stocks is a few
hundred kilobytes. Reading is capped at ``MAX_ARCHIVE_DAYS`` older days to keep a training run inside a
serverless function's time limit.
"""

from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from typing import Any

from ..clock import IST, now_ist
from ..models import Candle

log = logging.getLogger(__name__)

TABLE = "bar_archive"
MAX_ARCHIVE_DAYS = 60  # days read back from the archive, on top of the ~40 Yahoo still serves
OPEN_MIN = 9 * 60 + 15


def pack_day(data: dict[str, list[Candle]], day: date) -> dict[str, list[list[float]]]:
    out: dict[str, list[list[float]]] = {}
    for sym, bars in data.items():
        rows = [[b.ts.hour * 60 + b.ts.minute - OPEN_MIN, round(b.open, 2), round(b.high, 2), round(b.low, 2), round(b.close, 2),
                 int(b.volume)] for b in bars if b.ts.date() == day]
        if rows:
            out[sym] = rows
    return out


def unpack_day(day: date, packed: dict[str, list[list[float]]]) -> dict[str, list[Candle]]:
    base = datetime.combine(day, datetime.min.time(), tzinfo=IST) + timedelta(minutes=OPEN_MIN)
    return {sym: [Candle(base + timedelta(minutes=int(r[0])), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[5]))
                  for r in rows] for sym, rows in packed.items()}


def save(store: Any, data: dict[str, list[Candle]], interval_minutes: int = 5, now: datetime | None = None) -> list[str]:
    """Write every finished day in ``data`` that the archive does not have yet. Returns the days written."""
    now = now or now_ist()
    have = {str(r.get("day"))[:10]: int(r.get("symbols") or 0) for r in _rows(store, limit=400, columns_only=True)}
    days = sorted({b.ts.date() for bars in data.values() for b in bars})
    written = []
    for d in days:
        finished = d < now.date() or (d == now.date() and now.hour * 60 + now.minute >= 15 * 60 + 35)
        if not finished:
            continue
        packed = pack_day(data, d)
        if len(packed) < max(1, len(data) // 2):
            continue  # a day most symbols are missing from is a feed gap, not a trading day worth keeping
        if d.isoformat() in have and have[d.isoformat()] >= len(packed):
            continue  # kept already, with at least as many stocks; a wider run rewrites the day (an upsert on day)
        try:
            # "id" keys the row in the local journal; Supabase's table has no id column and the store drops it.
            store.insert(TABLE, {"id": f"bars-{d.isoformat()}", "day": d.isoformat(), "interval_minutes": interval_minutes,
                                 "symbols": len(packed), "bars": packed})
            written.append(d.isoformat())
        except Exception as e:  # the archive is an aid; a failure must not sink the training run
            log.warning("could not archive %s: %s", d, e)
            break
    return written


def load_older(store: Any, before: date, limit: int = MAX_ARCHIVE_DAYS) -> dict[str, list[Candle]]:
    """Archived bars for days before ``before`` (the first day the live feed still has), oldest first."""
    out: dict[str, list[Candle]] = {}
    for row in sorted(_rows(store, limit=limit + 60), key=lambda r: str(r.get("day"))):
        d = date.fromisoformat(str(row["day"])[:10])
        if d >= before:
            continue
        for sym, bars in unpack_day(d, row.get("bars") or {}).items():
            out.setdefault(sym, []).extend(bars)
    if out:
        days = sorted({b.ts.date() for bars in out.values() for b in bars})[-limit:]
        keep = set(days)
        out = {s: [b for b in bars if b.ts.date() in keep] for s, bars in out.items()}
    return out


def merge(older: dict[str, list[Candle]], recent: dict[str, list[Candle]]) -> dict[str, list[Candle]]:
    syms = set(older) | set(recent)
    return {s: sorted(older.get(s, []) + recent.get(s, []), key=lambda b: b.ts) for s in syms}


def _rows(store: Any, limit: int, columns_only: bool = False) -> list[dict[str, Any]]:
    try:
        rows = store.select(TABLE, None, order="day", desc=True, limit=limit)
    except Exception as e:  # no table yet (migration not applied) reads as an empty archive
        log.info("no bar archive: %s", e)
        return []
    return [{"day": r.get("day"), "symbols": r.get("symbols")} for r in rows] if columns_only else rows
