"""How an LLM role earns authority and loses it (thunderbot/harness/gates.py)."""

from __future__ import annotations

import random
from types import SimpleNamespace

import pytest

from thunderbot import harness
from thunderbot.harness import gates
from thunderbot.store import CompositeStore, SQLiteStore

GATE = {"r_bounds": [-2.0, 4.0], "max_call_cost_r": 0.5}
PER_DAY = 16  # setups a day in these tests, so 160 setups span 10 days


@pytest.fixture
def store(tmp_path):
    return CompositeStore(SQLiteStore(tmp_path / "j.sqlite3"))


def outcome(i: int, w: float, net_r: float, *, role="trader", hid=None, cost=0.0, mode="paper", risk=1000.0) -> dict:
    day = 1 + i // PER_DAY
    return {"id": f"o{i:05d}", "created_at": f"2026-11-{day:02d}T10:{(i // 60) % 60:02d}:{i % 60:02d}.{i:06d}+05:30",
            "signal_ts": f"2026-11-{day:02d}T10:00:00+05:30",
            "signal_id": f"s{i}", "symbol": "AAA", "llm_role": role, "harness_id": hid or harness.current_id(), "llm_w": w,
            "net_r": net_r, "llm_cost_inr": cost, "risk_inr": risk, "mode": mode, "llm_decision": "approve" if w else "reject"}


def trader(state: dict) -> dict:
    return next(r for r in state["roles"] if r["role"] == "trader" and r["harness_id"] == harness.current_id())


class TestDelta:
    """delta = (w - w_day) * R - c: what the role's choice was worth against its own average answer that day."""

    @pytest.mark.parametrize("w, w_day, r, cost, expected", [
        (0.0, 0.5, -1.0, 0.0, 0.5),    # vetoed a loser on a day it took half: +0.5R
        (1.0, 0.5, 2.0, 0.0, 1.0),     # took a winner on that day: +1R
        (0.0, 0.5, 2.0, 0.0, -1.0),    # vetoed a winner: -1R
        (0.0, 0.0, -1.0, 0.01, -0.01), # vetoed everything that day: only the call's cost, whatever R was
        (1.0, 1.0, -1.0, 0.0, 0.0),    # took everything: nothing either
        (1.0, 0.0, 9.0, 0.0, 4.0),     # R is clipped to the range in gates.toml
        (1.0, 1.0, 1.0, 3.0, -0.5),    # and a call's cost is capped
    ])
    def test_examples(self, w, w_day, r, cost, expected):
        assert gates.delta(w, r, cost, GATE, w_day=w_day) == pytest.approx(expected)

    def test_against_taking_everything_is_still_available(self):
        assert gates.delta(0.0, -1.0, 0.0, GATE) == pytest.approx(1.0)  # the old yardstick, kept for demotion
        assert gates.delta(0.5, 2.0, 0.02, GATE) == pytest.approx(-1.02)

    def test_a_blanket_veto_earns_nothing_on_a_losing_day(self):
        # Every setup loses, the role skips them all: against "take everything" that looked like +1R a setup.
        day = [-1.0, -0.4, -1.0, -0.2]
        assert sum(gates.delta(0.0, r, 0.0, GATE) for r in day) / 4 == pytest.approx(0.65)
        assert sum(gates.delta(0.0, r, 0.0, GATE, w_day=0.0) for r in day) == 0.0

    def test_bounds_and_the_weight_the_engine_would_apply(self):
        assert gates.delta_bounds(GATE) == (-4.5, 4.0)
        d = SimpleNamespace(approve=True, confidence=0.9, size_multiplier=0.4)
        assert gates.asked_weight(d, 0.5) == 0.4
        assert gates.asked_weight(SimpleNamespace(approve=True, confidence=0.3, size_multiplier=1.0), 0.5) == 0.0  # too unsure
        assert gates.asked_weight(SimpleNamespace(approve=False, confidence=0.9, size_multiplier=1.0), 0.5) == 0.0


class TestStages:
    def test_defaults_come_from_the_harness_and_do_not_survive_an_edit(self):
        hid = harness.current_id()
        assert gates.stage_of({}, "trader") == "shadow" and gates.stage_of({}, "rebalance_reviewer") == "active"
        assert gates.stage_of({}, None) == "active"  # the rule-based baseline is not a harness role
        held = {gates.STAGES_KEY: {"trader": {"stage": "active", "harness_id": hid}}}
        assert gates.stage_of(held, "trader") == "active"
        held[gates.STAGES_KEY]["trader"]["harness_id"] = "some-other-harness"
        assert gates.stage_of(held, "trader") == "shadow"

    def test_a_role_that_avoids_losers_is_promoted_once_there_is_enough_evidence(self, store):
        rng = random.Random(1)
        rows = []
        for i in range(160):  # it vetoes most losers and leaves winners alone
            loser = rng.random() < 0.6
            rows.append(outcome(i, 0.0 if loser and rng.random() < 0.9 else 1.0, -1.1 if loser else 1.6))
        for row in rows[:64]:  # four whole days
            store.insert("signal_outcomes", row)
        first = trader(gates.evaluate(store))
        assert first["n"] == 64 and first["stage"] == "shadow" and first["verdict"] == "too_few" and first["needs"] == 36
        assert first["mean"] > 0.3  # promising, and still not enough: n_min is 100

        for row in rows[64:]:
            store.insert("signal_outcomes", row)
        second = trader(gates.evaluate(store))
        assert second["n"] == 160 and second["lower"] > 0 and second["verdict"] == "proven" and second["stage"] == "active"
        assert second["last_change"]["from"] == "shadow" and second["last_change"]["to"] == "active"
        assert gates.stage_of(store.get_control(), "trader") == "active"
        event = next(e for e in store.select("events") if e["kind"] == "role_stage")
        assert "shadow to active" in event["message"] and event["data"]["n"] == 160
        assert second["vetoes"] > 60 and second["takes"] >= 30 and second["take_days"] == 10
        assert second["series"][-1]["n"] == 160 and len(second["series"]) <= gates.MAX_POINTS + 1

        again = trader(gates.evaluate(store))  # nothing new: each outcome is counted once
        assert again["n"] == 160 and again["cum"] == second["cum"]

    def test_a_role_that_picks_the_losers_is_demoted(self, store):
        store.set_control(gates.STAGES_KEY, {"trader": {"stage": "active", "harness_id": harness.current_id()}})
        for i in range(160):  # each day it takes the losers and vetoes the winners
            winner = i % 2 == 0
            store.insert("signal_outcomes", outcome(i, 0.0 if winner else 1.0, 1.2 if winner else -1.0, cost=5.0))
        got = trader(gates.evaluate(store))
        assert got["stage"] == "shadow" and got["upper"] < 0 and got["verdict"] == "drag"
        assert got["cum"] == pytest.approx(80 * (-0.5 * 1.2) + 80 * (0.5 * -1.0) - 160 * 0.005) and got["cost_r"] == pytest.approx(0.8)
        assert "below zero" in got["last_change"]["why"]

    def test_vetoing_winners_wholesale_demotes_on_the_running_cost(self, store):
        store.set_control(gates.STAGES_KEY, {"trader": {"stage": "active", "harness_id": harness.current_id()}})
        for i in range(3):
            store.insert("signal_outcomes", outcome(i, 0.0, 2.0))  # three vetoed winners: no selection, but -6R against taking them
        got = trader(gates.evaluate(store))
        assert got["n"] == 3 and got["cum"] == 0.0 and got["cum_vs_all"] == -6.0
        assert got["stage"] == "shadow" and "-6.00R in total against taking everything" in got["last_change"]["why"]

    def test_skipping_everything_on_losing_days_is_never_promoted(self, store):
        # The pattern the live desk produced: every setup loses on average, and the role says skip to all of them.
        rng = random.Random(3)
        for i in range(400):
            store.insert("signal_outcomes", outcome(i, 0.0, rng.choice([-1.0, -1.0, -0.4, 0.3, 1.5])))
        got = trader(gates.evaluate(store))
        assert got["n"] == 400 and got["cum"] == 0.0 and got["cum_vs_all"] > 20  # against taking everything it would have looked like +0.06R a setup
        assert got["stage"] == "shadow" and got["verdict"] == "too_few_takes" and got["takes"] == 0

    def test_only_forward_scored_rows_count_and_harnesses_are_kept_apart(self, store):
        rows = [
            outcome(1, 0.0, -1.0),
            outcome(2, 0.0, -1.0, mode="replay"),                 # history a model may have read: never counted
            outcome(3, 0.0, -1.0, role="rebalance_reviewer"),     # not scored in R
            {**outcome(4, 0.0, -1.0), "llm_role": None},          # nobody was asked
            {**outcome(5, 0.0, -1.0), "net_r": None},             # could not have been filled
            outcome(6, 0.0, 2.0, hid="older-harness"),
            outcome(7, 1.0, 2.0, hid="older-harness"),
            outcome(8, 1.0, 1.0, role="signal_reviewer", cost=50.0, risk=500.0),
        ]
        for r in rows:
            store.insert("signal_outcomes", r)
        state = gates.evaluate(store)
        # One veto alone on its day is a constant answer: no selection, so 0; against taking it, +1R.
        assert trader(state)["n"] == 1 and trader(state)["cum"] == 0.0 and trader(state)["cum_vs_all"] == pytest.approx(1.0)
        reviewer = next(r for r in state["roles"] if r["role"] == "signal_reviewer")
        assert reviewer["n"] == 1 and reviewer["cum"] == pytest.approx(-0.1)  # left alone: -c, and c = 50/500 R
        older = next(r for r in state["roles"] if r["harness_id"] == "older-harness")
        # It vetoed one +2R winner and took another the same day: a coin toss between equals, worth 0.
        assert older["role"] == "trader" and older["n"] == 2 and older["cum"] == 0.0 and older["stage"] == "shadow"
        assert "replays and backtests never are" in state["note"]
        assert store.get_control()[gates.GATES_KEY]["roles"] == state["roles"]

    def test_too_few_setups_never_promote_however_good(self, store):
        for i in range(99):  # 99 perfect picks: it takes the winners and vetoes the losers
            store.insert("signal_outcomes", outcome(i, 1.0 if i % 2 else 0.0, 2.0 if i % 2 else -2.0))
        got = trader(gates.evaluate(store))
        assert got["lower"] > 0 and got["stage"] == "shadow" and got["verdict"] == "too_few" and got["needs"] == 1


class TestPublish:
    def test_the_dashboard_gets_the_harness_and_the_plan_is_seeded_once(self, store):
        gates.publish(store)
        control = store.get_control()
        view = control[gates.HARNESS_KEY]
        h = harness.current()
        assert view["id"] == h.id and view["source"] == "built-in" and view["valid"] and view["memory_mode"] == "journal_only"
        assert [r["name"] for r in view["roles"]] == ["trader", "signal_reviewer", "rebalance_reviewer"]
        assert {r["name"]: r["stage"] for r in view["roles"]} == {"trader": "shadow", "signal_reviewer": "shadow", "rebalance_reviewer": "active"}
        assert {r["may"] for r in view["roles"]} <= {"veto", "shrink", "postpone"}
        assert view["ceilings"]["risk_per_trade_pct"] == 2.0 and view["ceilings"]["max_daily_loss_pct"] == 10.0
        assert any(f["path"] == "roles/day_reviewer.md" and f["kind"] == "prompt" for f in view["files"])
        assert view["previous_ids"] == []
        assert control["invest_settings"] == {"strategy": "core_mix", "params": {}}

        store.set_control("invest_settings", {"strategy": "etf_trend", "params": {}})
        gates.publish(store)
        assert store.get_control()["invest_settings"]["strategy"] == "etf_trend"  # the owner's choice is left alone

    def test_an_earlier_harness_is_remembered(self, store, tmp_path, monkeypatch):
        import shutil

        gates.publish(store)
        first = harness.current_id()
        copy = tmp_path / "h"
        shutil.copytree(harness.DEFAULT_DIR, copy)
        (copy / "roles" / "trader.md").write_text((copy / "roles" / "trader.md").read_text() + "\nBe stricter after 14:00.\n")
        monkeypatch.setenv("TB_HARNESS_DIR", str(copy))
        try:
            harness.reload()
            gates.publish(store)
            view = store.get_control()[gates.HARNESS_KEY]
            assert view["id"] != first and view["source"] == "directory" and [p["id"] for p in view["previous_ids"]] == [first]
            assert any(e["kind"] == "harness" and first in e["message"] for e in store.select("events"))
        finally:
            monkeypatch.delenv("TB_HARNESS_DIR")
            harness.reload()
