# Data Contract Summary

## Alpaca Daily Bars
Source is Alpaca Basic free plan. Feed is IEX. Adjustment is split. Classification is licensed market data. Owner is Suranjana Aryal. Steward is governed_portfolio_pipeline.

## Quality Rules
Expected symbols must be complete. Latest bar must be fresh. Prices must be positive. High must be greater than or equal to low. Volume must be non-negative. Duplicate symbol and trading date keys are not allowed. Invalid records go to quarantine.

## Reconciliation
Raw row count, staging row count, and quarantine count must reconcile. Account cash plus positions value must equal equity within tolerance.

## Limitations
IEX volume is not full-market volume. Split-adjusted close is not dividend-adjusted. Free-plan historical data has feed and delay limitations that must be disclosed.