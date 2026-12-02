# Paper margin and liquidation model

**Scope:** This document describes the MEXC public-data *paper simulation only*. It does not describe the exchange's actual account margin engine and must not be used as live-trading liquidation guidance.

## Why this safeguard exists

A previous Volume Pricing v2 paper short was opened with approximately 49.75 USDT of modeled initial margin, then closed after a severe adverse price gap. The engine booked the full theoretical price loss and drove the simulated account NAV below zero. That exposed a missing isolated-margin / liquidation constraint in the simulation. The historical event is preserved unchanged in the v2 state ledger and archive.

## Current simulation rule

For each simulated position independently:

- The engine records initial margin from simulated entry notional divided by requested leverage.
- It reserves 5% of that initial margin for maintenance and uncertainty. The recognized adverse price-loss budget is therefore at most 95% of initial margin, less the already-paid entry fee.
- A conservative modeled liquidation trigger is derived from entry price, position quantity and the available loss budget. Stop checks use the tighter of the strategy ATR stop and this modeled liquidation trigger.
- If a paper mark or simulated exit fill jumps through the trigger, the engine recognizes no more than the modeled margin-loss budget. It records the difference between raw theoretical P&L and recognized P&L in `liquidation_shortfall_usdt` and per-position diagnostics. The gap shortfall is not represented as a real cash liability and is never silently discarded.
- Entry fees, exit fees and partial reductions remain separately accounted for. The paper status report exposes the cumulative modeled liquidation shortfall and margin-model identifier.

This is deliberately a **conservative per-leg isolated-margin approximation**. It does not simulate MEXC cross-margin portfolio offsets, maintenance tiers, risk limits, auto-deleveraging, insurance-fund waterfall, mark-price mechanics, order-book execution during a real exchange liquidation, or bankruptcy handling. Exact exchange liquidation behavior is not claimed.

## Validation

The dedicated tests in `tests/test_mexc_portfolio_risk.py` cover:

1. A short position's modeled liquidation trigger engaging before its former unrestricted adverse loss.
2. Mark-to-market NAV remaining positive under an extreme gap while recording the raw/unrecognized shortfall.
3. Full close accounting preserving a positive cash balance and explicitly reporting raw realized P&L, recognized P&L and liquidation shortfall.

The tests must pass together with the existing `ruff check .` and `pytest` CI suite before the change is considered runtime-verified. A GitHub commit by itself is not a test result.

## Operating boundary

The simulation remains public-data-only and paper-only. No API credentials, private exchange endpoints, wallet access, live orders, transfers or withdrawals are involved. A positive modeled NAV after a capped adverse gap does **not** mean the strategy avoided the full economic gap in reality; the shortfall field exists to keep that limitation visible.
