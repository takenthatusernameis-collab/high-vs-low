from __future__ import annotations

from decimal import Decimal

from high_vs_low.execution import SimulatedFill
from high_vs_low.mexc_portfolio import (
    close_paper_position,
    initial_portfolio_state,
    open_paper_position,
    portfolio_nav,
    stop_is_triggered,
)


def fill(
    side: str,
    quantity: str,
    price: str,
    fee: str = "0",
) -> SimulatedFill:
    qty = Decimal(quantity)
    px = Decimal(price)
    return SimulatedFill(
        side=side,
        requested_quantity=qty,
        filled_quantity=qty,
        average_price=px,
        reference_price=px,
        notional=qty * px,
        fee=Decimal(fee),
        shortfall=Decimal("0"),
        shortfall_bps=Decimal("0"),
        complete=True,
        levels_consumed=1,
    )


def opened_short():
    state = initial_portfolio_state(Decimal("100"))
    instrument = {
        "instrument_id": 1281,
        "symbol": "BULLA_USDT",
        "category": "crypto",
        "max_leverage": "2",
    }
    ticker = {"mark_price": "0.03262"}
    position = open_paper_position(
        state,
        instrument,
        ticker,
        "short",
        Decimal("0.0107"),
        fill("sell", "3050", "0.03262", "0.0198982"),
        1_795_723_756_954,
        leverage=Decimal("2"),
    )
    return state, position


def test_short_liquidation_threshold_triggers_before_unbounded_loss():
    _, position = opened_short()
    assert Decimal(position["stop_price"]) > Decimal(position["liquidation_price"])
    assert stop_is_triggered(position, Decimal("0.05"))
    assert not stop_is_triggered(position, Decimal("0.04"))


def test_short_mark_to_market_is_capped_at_allocated_margin():
    state, _ = opened_short()
    nav = portfolio_nav(state, {1281: {"mark_price": "0.08196"}})

    margin = Decimal("99.491") / Decimal("2")
    reserve_floor = Decimal("100") - margin * Decimal("0.95") - Decimal("0.0198982")
    assert nav >= reserve_floor
    assert nav > Decimal("0")
    assert Decimal(state["positions"][0]["last_raw_unrealized_pnl_usdt"]) < Decimal("-100")
    assert Decimal(state["positions"][0]["last_liquidation_shortfall_usdt"]) > Decimal("100")


def test_close_reports_gap_shortfall_without_driving_paper_nav_negative():
    state, position = opened_short()
    exit_fill = fill("buy", "3050", "0.08196", "0.0499956")

    result = close_paper_position(state, position, exit_fill, 1_795_747_967_772)

    assert Decimal(result["raw_realized_gross_pnl"]) < Decimal("-100")
    assert Decimal(result["recognized_realized_gross_pnl"]) > Decimal("-50")
    assert Decimal(result["liquidation_shortfall_usdt"]) > Decimal("100")
    assert Decimal(state["cash"]) > Decimal("0")
    assert Decimal(state["liquidation_shortfall_usdt"]) == Decimal(result["liquidation_shortfall_usdt"])
    assert state["positions"] == []
