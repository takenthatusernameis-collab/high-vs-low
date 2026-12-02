from __future__ import annotations

import importlib.util
from pathlib import Path


def load_cycle():
    path = Path(__file__).resolve().parents[1] / "scripts" / "high_low_paper_cycle.py"
    spec = importlib.util.spec_from_file_location("high_low_cycle_status_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_execution_impact_rejection_is_a_valid_no_trade_outcome():
    cycle = load_cycle()
    status = (
        "DAILY_REFRESH_BLOCKED:ExecutionImpactExceeded: "
        "Modeled shortfall 15.21 bps exceeds limit 10 bps"
    )
    assert cycle._cycle_status_requires_attention(status) is False


def test_missing_market_data_and_unexpected_failures_remain_attention_required():
    cycle = load_cycle()
    assert cycle._cycle_status_requires_attention("BLOCKED_MISSING_POSITION_MARK") is True
    assert cycle._cycle_status_requires_attention("DAILY_REFRESH_BLOCKED:ValueError: bad input") is True
