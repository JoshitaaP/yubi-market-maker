"""Seeded single-asset exchange simulation with informed-flow stress periods."""
from __future__ import annotations

import random
import statistics
from dataclasses import dataclass

from .market_maker import MarketMaker


@dataclass
class Metrics:
    steps: int
    fills: int
    pnl: float
    realized_volatility: float
    max_abs_inventory: int
    toxic_fills: int
    sharpe_per_step: float


def run_simulation(seed: int = 2026, steps: int = 20_000) -> Metrics:
    if steps < 1:
        raise ValueError("steps must be positive")
    rng = random.Random(seed)
    maker = MarketMaker()
    mid, inventory, cash = 10_000, 0, 0.0
    returns, equity_changes = [], []
    fills = toxic_fills = max_inventory = 0
    for t in range(steps):
        # Periodic informed bursts plus ordinary symmetric customer flow.
        toxic = 0.88 if (t % 997) < 24 else 0.12
        shock = rng.gauss(0, 1.0 + 2.2 * toxic)
        previous_mid = mid
        mid = max(100, mid + int(round(shock)))
        returns.append(float(previous_mid - mid))
        vol = statistics.pstdev(returns[-min(100, len(returns)):]) if len(returns) > 1 else 1.0
        q = maker.quote(mid, max(0.5, vol), inventory, toxic)
        if q.size == 0:
            max_inventory = max(max_inventory, abs(inventory))
            continue
        # A marketable customer order can hit one side; toxic bursts tilt flow
        # toward the side most likely to lose to the next price move.
        direction = 0
        if toxic > 0.7:
            direction = 1 if shock > 0 else -1  # customers buy before up moves
        elif rng.random() < 0.46:
            direction = rng.choice((-1, 1))
        if direction == 1 and q.ask is not None and q.ask <= mid + 1:
            qty = min(q.size, maker.max_inventory - inventory)
            if qty > 0:
                cash += q.ask * qty
                inventory -= qty
                fills += 1
                toxic_fills += int(toxic > 0.7)
        elif direction == -1 and q.bid is not None and q.bid >= mid - 1:
            qty = min(q.size, maker.max_inventory + inventory)
            if qty > 0:
                cash -= q.bid * qty
                inventory += qty
                fills += 1
                toxic_fills += int(toxic > 0.7)
        equity_changes.append(cash + inventory * mid)
        max_inventory = max(max_inventory, abs(inventory))
    # Mark-to-market P&L includes the opening inventory (zero) and trading cash.
    pnl = cash + inventory * mid
    step_pnl = [equity_changes[0]] + [equity_changes[i] - equity_changes[i-1]
                                      for i in range(1, len(equity_changes))]
    mean = statistics.fmean(step_pnl)
    sd = statistics.pstdev(step_pnl)
    sharpe = (mean / sd * (252 ** 0.5)) if sd else 0.0
    return Metrics(steps, fills, pnl, statistics.pstdev(returns), max_inventory,
                   toxic_fills, sharpe)
