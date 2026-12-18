"""Research jobs queued from the dashboard: backtests and walk-forward parameter sweeps.

The dashboard inserts a row into ``jobs`` with ``status="queued"``; ``JobRunner``
picks it up, runs it with the same strategy/risk/cost code as live trading, and
writes the result back to the row. Jobs never place orders.

Sweeps rank every parameter combination on the first part of the history (in-sample) and report how
the same combination did on the later part (out-of-sample). Two corrections then say whether the best
row is anything more than the luckiest of many (see ``stats.overfit``):

- every setting ever tried on a strategy, universe and data source is counted, across sweeps, and each
  row's Sharpe ratio is deflated by that count;
- the probability of backtest overfitting is measured by re-splitting the days in every balanced way
  and asking how often the in-sample winner lands in the bottom half out of sample.

A row clears the bar only when its deflated Sharpe ratio is at least 0.95 and that probability is low.
Clearing it earns paper trading and nothing more.
"""

from __future__ import annotations

import itertools
import logging
import time
import traceback
from collections import defaultdict
from datetime import date, datetime, timedelta
from typing import Any

from .backtest import Backtester, BacktestResult
from .clock import IST, now_ist
from .config import Settings
from .costs import CostModel
from .data import CSVMarketData, GrowwMarketData, synthetic_history, write_csv
from .models import Candle
from .stats import overfit
from .store import CompositeStore
from .strategy import STRATEGIES, build_strategy, coerce_params

log = logging.getLogger(__name__)

MAX_SWEEP_COMBOS = 60
MAX_TRADES_IN_RESULT = 300
TRIALS_KEY = "backtest_trials"
DSR_NEEDED = 0.95  # a deflated Sharpe ratio below this is not evidence of anything
PBO_MAX = 0.2  # the in-sample winner may land in the bottom half out of sample in at most this share of splits
DATA_SOURCES = ("demo", "yahoo", "csv", "groww")


class JobError(ValueError):
    pass


def _parse_date(value: Any, default: date) -> date:
    if not value:
        return default
    return date.fromisoformat(str(value)[:10])


def _trading_days(start: date, end: date) -> int:
    n, d = 0, start
    while d <= end:
        n += d.weekday() < 5
        d += timedelta(days=1)
    return n


class DataLoader:
    def __init__(self, settings: Settings, groww_client_factory=None, stored_factory=None) -> None:
        self.s = settings
        self.groww_client_factory = groww_client_factory
        # Returns a client factory built from keys saved in the dashboard, or None; asked at load time
        # so a key saved after the worker started is found.
        self.stored_factory = stored_factory

    def load(self, source: str, symbols: list[str], start: date, end: date) -> tuple[dict[str, list[Candle]], str]:
        if source not in DATA_SOURCES:
            raise JobError(f"data source must be one of {DATA_SOURCES}")
        interval = self.s.interval_minutes
        if source == "demo":
            days = max(_trading_days(start, end), 5)
            data = synthetic_history(symbols, start, min(days, 500), interval, seed=7)
            return data, "Synthetic random-walk data: no strategy can have a real edge here. Use it to learn the tools."
        start_dt = datetime.combine(start, datetime.min.time(), tzinfo=IST)
        end_dt = datetime.combine(end + timedelta(days=1), datetime.min.time(), tzinfo=IST)
        if source == "yahoo":
            from .chart import ChartError
            from .yahoo import YahooMarketData

            md = YahooMarketData(exchange=self.s.exchange)
            floor = md.earliest(interval)
            data = {}
            failed = []
            for sym in symbols:
                try:
                    data[sym] = md.candles(sym, interval, start_dt, end_dt)
                except ChartError as e:  # one unknown or refused symbol must not sink the rest
                    data[sym] = []
                    failed.append(f"{sym} ({e})")
                time.sleep(0.2)  # be gentle with a free service
            if failed and not any(data.values()):
                raise JobError("Yahoo returned no candles: " + "; ".join(failed))
            if not any(data.values()):
                raise JobError(f"Yahoo returned no {interval}-minute candles for these dates. Yahoo keeps "
                               f"{interval}-minute bars only since {floor:%d %b %Y}." if floor else
                               "Yahoo returned no candles for these dates and symbols.")
            clipped = f" Yahoo keeps {interval}-minute bars only since {floor:%d %b %Y}." if floor and start_dt < floor else ""
            return data, ("Free Yahoo Finance candles (real NSE prices, unofficial source)." + clipped +
                          " Yahoo shows zero volume for the 09:15 bar on most days and skips a few bars.")
        if source == "csv":
            md = CSVMarketData(self.s.backtest_data_dir)
            try:
                data = {sym: md.candles(sym, interval, start_dt, end_dt) for sym in symbols}
            except FileNotFoundError as e:
                raise JobError(f"{e}. Run `thunderbot fetch-history --out {self.s.backtest_data_dir}` first.") from e
            return data, f"CSV candles from {self.s.backtest_data_dir}"
        factory = self.groww_client_factory or (self.stored_factory() if self.stored_factory else None)
        if factory is None:
            raise JobError("Groww credentials are not configured on the worker")
        md = GrowwMarketData(factory(), exchange=self.s.exchange)
        data = {}
        for sym in symbols:
            data[sym] = md.candles(sym, interval, start_dt, end_dt)
            write_csv(self.s.data_path / "cache" / "groww" / f"{sym}.csv", data[sym])
            time.sleep(0.2)
        return data, "Groww historical candles"


def _summary(m: dict[str, Any]) -> dict[str, Any]:
    keys = ("trades", "net_pnl", "return_pct", "win_rate_pct", "profit_factor", "max_drawdown_pct",
            "sharpe_daily_annualized", "avg_trade", "total_costs")
    return {k: m.get(k) for k in keys}


def _result_payload(res: BacktestResult) -> dict[str, Any]:
    metrics = res.metrics()
    equity, running = [], res.capital
    for d in sorted(res.daily_pnl):
        running += res.daily_pnl[d]
        equity.append({"date": d.isoformat(), "equity": round(running, 2), "pnl": res.daily_pnl[d]})
    per_symbol: dict[str, dict[str, float]] = defaultdict(lambda: {"trades": 0, "net_pnl": 0.0, "wins": 0})
    for t in res.trades:
        ps = per_symbol[t.symbol]
        ps["trades"] += 1
        ps["net_pnl"] = round(ps["net_pnl"] + t.net_pnl, 2)
        ps["wins"] += t.net_pnl > 0
    trades = [
        {"symbol": t.symbol, "side": t.side.value, "qty": t.qty, "entry": t.entry_price, "exit": t.exit_price,
         "opened_at": t.opened_at.isoformat(), "closed_at": t.closed_at.isoformat(), "reason": t.exit_reason,
         "costs": t.costs, "net_pnl": round(t.net_pnl, 2)}
        for t in res.trades[-MAX_TRADES_IN_RESULT:]
    ]
    return {"metrics": metrics, "equity": equity, "per_symbol": dict(per_symbol), "trades": trades}


def _split_days(data: dict[str, list[Candle]], fraction: float) -> tuple[dict, dict, date | None]:
    days = sorted({c.ts.date() for bars in data.values() for c in bars})
    if len(days) < 10:
        raise JobError("need at least 10 trading days for a walk-forward split")
    cut = days[int(len(days) * fraction)]
    ins = {s: [c for c in bars if c.ts.date() < cut] for s, bars in data.items()}
    oos = {s: [c for c in bars if c.ts.date() >= cut] for s, bars in data.items()}
    return ins, oos, cut


def _daily_returns(*results: BacktestResult) -> dict[date, float]:
    """Each day's profit as a share of capital, from one or more runs over separate dates."""
    out: dict[date, float] = {}
    for res in results:
        for d, pnl in res.daily_pnl.items():
            out[d] = out.get(d, 0.0) + pnl / res.capital
    return out


def _sweep_verdict(rows: list[dict[str, Any]], trials: int, overfit: dict[str, Any] | None) -> tuple[str, int]:
    """Whether any setting is more than the luckiest of ``trials``, in plain words."""
    scored = [r["dsr"] for r in rows if r["dsr"] is not None]
    best = max(scored, default=None)
    pbo_ok = overfit is None or overfit["pbo"] <= PBO_MAX
    cleared = sum(1 for d in scored if d >= DSR_NEEDED) if pbo_ok else 0
    counted = f"{trials} trial{'s' if trials != 1 else ''}"
    if overfit is None:
        split = "There are too few days or settings to test for overfitting by re-splitting."
    else:
        split = (f"Picking the in-sample winner landed in the bottom half out of sample in {overfit['pbo'] * 100:.0f}% of "
                 f"{overfit['splits']} ways of splitting the days ({PBO_MAX * 100:.0f}% or less is needed).")
    if best is None:
        return f"Nothing to judge: no setting produced returns. {counted.capitalize()} counted so far.", 0
    if cleared:
        return (f"{cleared} of {len(rows)} settings clear the bar with {counted} counted: a deflated Sharpe ratio of at "
                f"least {DSR_NEEDED:g}. {split} That earns paper trading, nothing more."), cleared
    return (f"No setting clears the bar once {counted} are counted. The best deflated Sharpe ratio is {best:.2f}; "
            f"{DSR_NEEDED:g} is needed. {split}"), 0


class JobRunner:
    def __init__(self, store: CompositeStore, base_settings: Settings, groww_client_factory=None,
                 poll_seconds: float = 2.0) -> None:
        self.store = store
        self.base = base_settings
        self.loader = DataLoader(base_settings, groww_client_factory, self._stored_groww_factory)
        self.poll = poll_seconds

    def _stored_groww_factory(self):
        s = self._current()
        if not s.groww_api_key:
            return None

        def factory():
            from growwapi import GrowwAPI

            from .broker.groww import GrowwSession

            session = GrowwSession(s.groww_api_key or "", s.groww_totp_secret, s.groww_api_secret,
                                   cache_path=s.data_path / "groww_token.json")
            return GrowwAPI(session.token()[0])

        return factory

    def publish_catalog(self) -> None:
        """Let the dashboard's Lab render even when only the job runner is up."""
        from .daily import DAILY_CATALOG
        from .strategy import catalog

        self.store.set_control("strategy_catalog", catalog())
        self.store.set_control("daily_catalog", DAILY_CATALOG)
        control = self.store.get_control()
        try:
            from .harness import gates

            gates.publish(self.store, control)
        except Exception:
            log.exception("could not publish the harness")
        if "effective_settings" not in control:
            new, rejected = self._current().with_overrides(control.get("settings_overrides") or {})
            self.store.set_control("effective_settings", {**new.public_view(), "rejected": rejected})

    def run_forever(self) -> None:
        log.info("job runner started")
        try:
            self.publish_catalog()
        except Exception:
            log.exception("could not publish strategy catalog")
        while True:
            try:
                if not self.run_once():
                    time.sleep(self.poll)
            except Exception:
                log.exception("job loop error")
                time.sleep(self.poll)

    def run_once(self, job_id: str | None = None) -> str | None:
        """Run the oldest queued job (or the one named). Returns its id, or None if there was nothing to run."""
        filters = {"status": "queued", **({"id": job_id} if job_id else {})}
        queued = self.store.select("jobs", filters, order="created_at", desc=False, limit=1)
        if not queued:
            return None
        job = queued[0]
        claim = getattr(self.store, "claim_job", None)
        if claim:
            if not claim(job["id"]):
                return None  # another run took it first
        else:
            self.store.update("jobs", job["id"], {"status": "running", "started_at": now_ist().isoformat(), "progress": 0.0})
        try:
            result = self.execute(job["kind"], job.get("params") or {},
                                  progress=lambda p: self.store.update("jobs", job["id"], {"progress": round(p, 3)}))
            self.store.update("jobs", job["id"], {"status": "done", "progress": 1.0, "result": result,
                                                  "finished_at": now_ist().isoformat()})
        except JobError as e:
            self.store.update("jobs", job["id"], {"status": "error", "error": str(e), "finished_at": now_ist().isoformat()})
        except Exception as e:
            log.exception("job %s failed", job["id"])
            self.store.update("jobs", job["id"], {"status": "error", "error": f"{type(e).__name__}: {e}",
                                                  "trace": traceback.format_exc()[-2000:],
                                                  "finished_at": now_ist().isoformat()})
        return job["id"]

    # Job kinds

    def _settings_for(self, params: dict[str, Any]) -> Settings:
        overrides = dict(params.get("settings") or {})
        overrides["strategy"] = params.get("strategy", self.base.strategy)
        if params.get("symbols"):
            overrides["symbols"] = params["symbols"]
        s, rejected = self.base.with_overrides(overrides)
        if rejected:
            raise JobError(f"invalid settings: {rejected}")
        return s

    def _common(self, params: dict[str, Any]):
        strategy = params.get("strategy", self.base.strategy)
        if strategy not in STRATEGIES:
            raise JobError(f"unknown strategy {strategy!r}")
        s = self._settings_for(params)
        today = now_ist().date()
        end = _parse_date(params.get("end"), today)
        start = _parse_date(params.get("start"), end - timedelta(days=180))
        if start >= end:
            raise JobError("start must be before end")
        data, note = self.loader.load(params.get("data", "demo"), s.symbols, start, end)
        if not any(data.values()):
            raise JobError("no candles in the selected range")
        return strategy, s, data, note

    def execute(self, kind: str, params: dict[str, Any], progress=lambda p: None) -> dict[str, Any]:
        if kind == "backtest":
            return self.backtest(params, progress)
        if kind == "sweep":
            return self.sweep(params, progress)
        if kind == "invest":
            return self.invest(params, progress)
        if kind == "train":
            return self.train(params, progress)
        if kind == "groww_check":
            return self.groww_check(params, progress)
        if kind == "gates":
            return self.gates(params, progress)
        raise JobError(f"unknown job kind {kind!r}")

    def _current(self) -> Settings:
        """Settings with the keys saved in the dashboard applied, read afresh for each job that needs them."""
        from .credentials import apply_credentials

        return apply_credentials(self.base, self.store)

    def groww_check(self, params: dict[str, Any], progress, **overrides: Any) -> dict[str, Any]:
        """Read-only check of the Groww credentials and this machine's IP. Never places an order.

        The result is returned to the job row and also kept in the control row ``groww_check`` for the
        dashboard's setup screen. No credential or token appears in either.
        """
        from .broker.check import login_check

        s = self._current()
        try:
            cache = s.data_path / "groww_token.json"
        except OSError:  # a serverless function has no writable working directory
            cache = None
        result = login_check(s.groww_api_key, s.groww_totp_secret, s.groww_api_secret, cache_path=cache,
                             fresh=bool(params.get("fresh")), expected_ip=s.expected_static_ip, **overrides)
        progress(1.0)
        self.store.set_control("groww_check", result)
        return result

    def gates(self, params: dict[str, Any], progress) -> dict[str, Any]:
        """Score every LLM role's forward decisions now and move stages where the evidence says so.

        The desk does this after each close; this is the same thing on demand.
        """
        from .harness import gates

        gates.publish(self.store)
        result = gates.evaluate(self.store)
        progress(1.0)
        return result

    def _count_trials(self, strategy: str, s: Settings, source: str, sharpes: list[float]) -> tuple[int, float]:
        """Add these runs to the running count for this strategy, universe and data source.

        Returns the total number of settings ever tried on it and the variance of their per-day Sharpe
        ratios: ten sweeps of six rows are sixty trials, not six.
        """
        key = f"{strategy}|{','.join(sorted(s.symbols))}|{source}"
        table = dict(self.store.get_control().get(TRIALS_KEY) or {})
        held = table.get(key) or {"trials": 0, "sum": 0.0, "sum2": 0.0}
        held = {"trials": int(held["trials"]) + len(sharpes), "sum": float(held["sum"]) + sum(sharpes),
                "sum2": float(held["sum2"]) + sum(x * x for x in sharpes), "updated_at": now_ist().isoformat()}
        table[key] = held
        self.store.set_control(TRIALS_KEY, table)
        k = held["trials"]
        mean = held["sum"] / k if k else 0.0
        return k, max(held["sum2"] / k - mean * mean, 0.0) if k else 0.0

    def train(self, params: dict[str, Any], progress) -> dict[str, Any]:
        """Retrain the AI desk's setup model on the last 60 days of 5-minute bars and make it the active one."""
        from .ai.train import DEFAULT_MIN_STOP_PCT, TrainError, run_training

        control = self.store.get_control()
        s, _ = self.base.with_overrides(control.get("settings_overrides") or {})
        from . import harness

        ai_params = {**((harness.current().plans.get("desk") or {}).get("params") or {}), **(control.get("ai_params") or {})}
        symbols = [str(x).upper() for x in (params.get("symbols") or s.ai_symbols)][:120]
        try:
            return run_training(s, self.store, symbols, progress,
                                min_stop_pct=float(ai_params.get("min_stop_pct", DEFAULT_MIN_STOP_PCT)))
        except TrainError as e:
            raise JobError(str(e)) from e

    def invest(self, params: dict[str, Any], progress) -> dict[str, Any]:
        """Daily-bar delivery strategy over many years, after Indian costs and capital-gains tax."""
        from . import daily

        name = params.get("strategy", daily.DAILY_NAMES[0])
        try:
            strat = daily.build_daily(name, params.get("strategy_params"))
            used = daily.daily_params(name, params.get("strategy_params"))
        except ValueError as e:
            raise JobError(str(e)) from e
        years = min(max(int(params.get("years") or 15), 3), 17)
        capital = min(max(float(params.get("capital") or 500_000), 10_000), 1e9)
        slab = min(max(float(params.get("slab_rate_pct", self.base.slab_rate_pct)), 0.0), 45.0)
        end = now_ist().date()
        start = end - timedelta(days=int(years * 365.25))
        progress(0.1)
        twin = daily.no_timing_twin(strat)
        symbols = list(dict.fromkeys([daily.INDEX, daily.BENCHMARK, *strat.universe(), *(twin.universe() if twin else [])]))
        errors: dict[str, str] = {}
        prices = daily.load_prices(symbols, start - timedelta(days=460), end, errors=errors)
        if daily.INDEX not in prices or daily.BENCHMARK not in prices:
            raise JobError("Yahoo Finance returned no prices for the Nifty or NIFTYBEES just now "
                           f"({'; '.join(f'{k}: {v}' for k, v in errors.items()) or 'empty reply'}). Try again in a minute.")
        progress(0.6)
        tax = daily.CapitalGainsTax(slab_rate=slab / 100) if params.get("tax", True) else None
        legacy_cash = float(params.get("cash_yield_pct", 0.0)) if getattr(strat, "cash_asset", None) is None else 0.0
        res = daily.backtest(strat, prices, start, end, capital=capital, tax=tax, cash_yield_pct=legacy_cash)
        comparators = []
        if twin is not None:
            progress(0.8)
            t = daily.backtest(twin, prices, start, end, capital=capital, tax=tax).metrics()
            comparators.append({"label": "Same ETFs, equal parts, no timing",
                                **{k: t[k] for k in ("cagr_pct", "cagr_after_exit_tax_pct", "max_drawdown_pct", "final_value", "trades")}})
        first = min((min(prices[s]) for s in strat.universe() if s in prices and s not in (daily.INDEX, daily.LIQUID)), default=start)
        note = ("Daily Yahoo Finance prices, adjusted, with known bad ticks repaired; decisions fill at the next day's close. "
                "Costs: Groww delivery charges, STT where it applies, stamp duty, GST, DP and 0.05% slippage per side. "
                f"Tax: equity ETFs 20% up to 12 months, 12.5% above Rs 1.25 lakh a year after; gold ETFs your slab rate "
                f"({slab:.0f}%) up to 12 months, 12.5% after; the liquid ETF always at your slab rate; 4% cess. "
                "The liquid ETF is modelled from each year's overnight rate less 0.30% costs. "
                "The Nifty ETF line is NIFTYBEES held throughout. A backtest shows what a rule did, not what it will do.")
        if first > start:
            note += f" The ETFs' price history starts on {first:%d %b %Y}, so earlier years are not tested."
        if errors:
            note += " No data for: " + ", ".join(sorted(errors)) + "."
        if name == "momentum":
            note += (" WARNING: the stock list is today's Nifty 100, so stocks that fell out of the index are missing. "
                     "That survivorship bias inflates the result by several points a year.")
        if name in ("core_mix", "etf_trend", "etf_rank") and "GOLDBEES" in strat.universe():
            note += " Gold rose about 19% a year from 2019 to 2026, far above its long-run rate; results that include it are flattered."
        return {**daily.result_payload(res), "strategy": name, "strategy_params": used, "comparators": comparators,
                "data_note": note, "years": years, "capital": capital, "slab_rate_pct": slab}

    def backtest(self, params: dict[str, Any], progress) -> dict[str, Any]:
        strategy, s, data, note = self._common(params)
        sp = coerce_params(strategy, params.get("strategy_params"))
        progress(0.2)
        res = Backtester(s, build_strategy(strategy, sp, s.allow_short), CostModel()).run(data)
        returns = [r for _, r in sorted(_daily_returns(res).items())]
        trials, variance = self._count_trials(strategy, s, params.get("data", "demo"), [overfit.sharpe(returns)])
        dsr = overfit.deflated_sharpe(returns, trials, variance)
        note += (f" This is trial {trials} on this strategy, these stocks and this data; its Sharpe ratio deflated for "
                 f"that many tries is {dsr:.2f} (0.95 is needed to mean anything)." if dsr is not None else "")
        if strategy == "ai":
            # A model tested on the days it was trained on looks better than it is, so it is left out here.
            note += (" The AI strategy is backtested without its model: every setup is taken. The model's own "
                     "report, judged only on days it had not seen, is on the AI desk.")
        return {**_result_payload(res), "strategy": strategy, "strategy_params": sp, "data_note": note,
                "trials": trials, "dsr": None if dsr is None else round(dsr, 3)}

    def sweep(self, params: dict[str, Any], progress) -> dict[str, Any]:
        strategy, s, data, note = self._common(params)
        base_params = coerce_params(strategy, params.get("strategy_params"))
        grid = params.get("grid") or {}
        specs = {p["name"] for p in STRATEGIES[strategy].param_specs}
        axes = []
        for name, values in grid.items():
            if name not in specs:
                raise JobError(f"{name} is not a parameter of {strategy}")
            vals = sorted({coerce_params(strategy, {name: v})[name] for v in values})
            if vals:
                axes.append((name, vals))
        if not axes:
            raise JobError("pick at least one parameter with values to sweep")
        combos = list(itertools.product(*[vals for _, vals in axes]))
        if len(combos) > MAX_SWEEP_COMBOS:
            raise JobError(f"{len(combos)} combinations; the limit is {MAX_SWEEP_COMBOS}")
        fraction = min(max(float(params.get("in_sample_fraction", 0.7)), 0.5), 0.9)
        ins, oos, cut = _split_days(data, fraction)

        rows = []
        series: list[dict[date, float]] = []
        for i, combo in enumerate(combos):
            sp = {**base_params, **dict(zip([n for n, _ in axes], combo, strict=True))}
            res_in = Backtester(s, build_strategy(strategy, sp, s.allow_short), CostModel()).run(ins)
            res_out = Backtester(s, build_strategy(strategy, sp, s.allow_short), CostModel()).run(oos)
            series.append(_daily_returns(res_in, res_out))
            rows.append({"params": sp, "in_sample": _summary(res_in.metrics()), "out_of_sample": _summary(res_out.metrics())})
            progress((i + 1) / len(combos))

        # Every setting's returns on the same days, then the two corrections for having tried many.
        days = sorted({d for x in series for d in x})
        matrix = [[x.get(d, 0.0) for x in series] for d in days]
        per_row = [[row[j] for row in matrix] for j in range(len(rows))]
        trials, variance = self._count_trials(strategy, s, params.get("data", "demo"), [overfit.sharpe(r) for r in per_row])
        for row, returns in zip(rows, per_row, strict=True):
            dsr = overfit.deflated_sharpe(returns, trials, variance)
            row["sharpe"] = round(overfit.sharpe(returns) * 252 ** 0.5, 2)
            row["dsr"] = None if dsr is None else round(dsr, 3)
        split = overfit.pbo(matrix, int(params.get("blocks", 8)))
        verdict, cleared = _sweep_verdict(rows, trials, split)
        rows.sort(key=lambda r: r["in_sample"]["net_pnl"], reverse=True)
        return {
            "strategy": strategy, "axes": [{"name": n, "values": v} for n, v in axes], "rows": rows,
            "split_date": cut.isoformat() if cut else None, "in_sample_fraction": fraction, "data_note": note,
            "trials": trials, "trials_this_run": len(rows), "days": len(days),
            "pbo": None if split is None else round(float(split["pbo"]), 3),
            "blocks": 0 if split is None else int(split["blocks"]), "splits": 0 if split is None else int(split["splits"]),
            "dsr_needed": DSR_NEEDED, "pbo_max": PBO_MAX, "cleared": cleared, "verdict": verdict,
        }
