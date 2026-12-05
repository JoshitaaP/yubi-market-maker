import unittest

from src.market_maker import MarketMaker
from src.simulator import run_simulation


class MarketMakerTests(unittest.TestCase):
    def setUp(self):
        self.maker = MarketMaker(max_inventory=5, max_order_size=3)

    def test_quotes_are_two_sided_and_non_crossed_in_normal_state(self):
        q = self.maker.quote(1000, 2, 0)
        self.assertIsNotNone(q.bid)
        self.assertIsNotNone(q.ask)
        self.assertLess(q.bid, q.ask)

    def test_inventory_boundary_disables_risk_increasing_side(self):
        self.assertIsNone(self.maker.quote(1000, 1, 5).bid)
        self.assertIsNone(self.maker.quote(1000, 1, -5).ask)

    def test_toxicity_reduces_size_and_halts_at_threshold(self):
        low = self.maker.quote(1000, 1, 0, 0.1)
        high = self.maker.quote(1000, 1, 0, 0.8)
        self.assertGreater(low.size, high.size)
        self.assertEqual(high.size, 0)

    def test_inventory_skews_reservation_price_against_accumulation(self):
        long = self.maker.quote(1000, 4, 3)
        short = self.maker.quote(1000, 4, -3)
        self.assertLess(long.reservation, 1000)
        self.assertGreater(short.reservation, 1000)

    def test_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            self.maker.quote(0, 1, 0)
        with self.assertRaises(ValueError):
            self.maker.quote(1000, 1, 6)

    def test_simulation_is_reproducible_and_respects_inventory_cap(self):
        a, b = run_simulation(42, 1000), run_simulation(42, 1000)
        self.assertEqual(a, b)
        self.assertLessEqual(a.max_abs_inventory, 20)


if __name__ == "__main__":
    unittest.main()
