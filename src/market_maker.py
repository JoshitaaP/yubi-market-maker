"""Risk-aware two-sided market maker with deterministic integer-tick arithmetic."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    bid: int | None
    ask: int | None
    size: int
    reservation: float


class MarketMaker:
    """Avellaneda-Stoikov-inspired quoting with inventory and toxicity controls.

    Prices are integer ticks. Mid/volatility are in tick units. The strategy is
    deliberately stateless between calls except for observed inventory supplied
    by the venue, making recovery and replay deterministic.
    """

    def __init__(self, *, risk_aversion: float = 0.08, base_spread: int = 2,
                 max_inventory: int = 20, max_order_size: int = 3,
                 toxicity_threshold: float = 0.72):
        if risk_aversion <= 0 or base_spread < 1 or max_inventory < 1 or max_order_size < 1:
            raise ValueError("risk_aversion, spread, inventory and size must be positive")
        self.gamma = risk_aversion
        self.base_spread = base_spread
        self.max_inventory = max_inventory
        self.max_order_size = max_order_size
        self.toxicity_threshold = toxicity_threshold

    def quote(self, mid: float, volatility: float, inventory: int,
              toxicity: float = 0.0) -> Quote:
        if mid <= 0 or volatility < 0 or not 0 <= toxicity <= 1:
            raise ValueError("invalid market state")
        if abs(inventory) > self.max_inventory:
            raise ValueError("inventory outside configured risk boundary")
        reservation = mid - self.gamma * volatility * inventory
        spread = self.base_spread + self.gamma * volatility
        bid = int(reservation - spread / 2)
        ask = int(reservation + spread / 2)
        # Preserve a valid, non-crossed quote around the observed reference.
        bid = min(bid, int(mid) - 1)
        ask = max(ask, int(mid) + 1)
        size = max(1, int(self.max_order_size * (1.0 - 0.7 * toxicity)))
        if toxicity >= self.toxicity_threshold:
            size = 0
        if inventory >= self.max_inventory:
            bid = None
        if inventory <= -self.max_inventory:
            ask = None
        return Quote(bid=bid, ask=ask, size=size, reservation=reservation)
