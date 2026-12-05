# Yubi Market Maker

**Problem 3 - Adversarial Market-Making Agent**

A deterministic, risk-aware market maker and seeded exchange simulator. It demonstrates inventory-skewed reservation prices, volatility-aware spreads, toxicity-based size reduction, hard inventory limits, and repeatable evaluation. All prices are integer ticks; state and events are reproducible from a seed.

## Run

Requires Python 3.12. The project uses only the standard library. The Docker image pins Python to the 3.12.8 patch release.

```sh
python -m src.main --seed 2026 --steps 20000
```

Or use `make run`. Run the invariant suite with `make test`.

To run in the pinned container: `docker build -t yubi-market-maker . && docker run --rm yubi-market-maker`.

## Execution flow

1. The simulator generates seeded price shocks and periodic informed-flow bursts.
2. The agent observes mid, rolling volatility, inventory, and a bounded toxicity score.
3. It computes an inventory-adjusted reservation price and volatility-aware spread.
4. The risk layer reduces size as toxicity rises and disables the risk-increasing quote at the inventory boundary.
5. The venue matches simulated customer flow, marks inventory to market, and emits JSON metrics.

## Architecture

`src/market_maker.py` contains the pure quoting policy. `src/simulator.py` provides the exchange and metrics. `src/main.py` is the CLI. `tests/` asserts quote, risk, toxicity, input, and determinism invariants.

## Model and limits

This is a single-instrument, zero-fee, zero-latency discrete-event research harness. It is not calibrated to live Yubi order flow, exchange queue priority, hidden liquidity, funding, or market impact. Its Sharpe figure is a descriptive simulation statistic, not a forecast. A production system would require event-time feed handling, queue-aware execution, explicit fee/rebate schedules, online toxicity calibration, portfolio limits, and kill-switch monitoring.
