from __future__ import annotations

from high_vs_low.cli import main  # noqa: F401
from scripts.high_low_paper_cycle import _history_coverage_scope


def test_default_history_coverage_scope_remains_full_universe() -> None:
    instruments = [{"instrument_id": 1}, {"instrument_id": 2}]
    assert _history_coverage_scope(instruments, {}) is instruments
