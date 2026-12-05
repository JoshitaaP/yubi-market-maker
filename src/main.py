"""One-command entry point; emits machine-readable results and assumptions."""
import argparse
import json
import time
from dataclasses import asdict

from .simulator import run_simulation


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--steps", type=int, default=20_000)
    args = parser.parse_args()
    started = time.perf_counter()
    result = run_simulation(args.seed, args.steps)
    elapsed = time.perf_counter() - started
    print(json.dumps({"metrics": asdict(result), "runtime": {
        "elapsed_seconds": round(elapsed, 6),
        "events_per_second": round(args.steps / elapsed, 1) if elapsed else None,
        "python": __import__("platform").python_version()
    }, "assumptions": {
        "instrument": "single synthetic asset", "price_unit": "integer ticks",
        "fees": 0, "latency": "zero-delay discrete event", "initial_inventory": 0,
        "flow": "seeded Gaussian price shocks with periodic informed flow",
        "annualization": "252 trading days; per-step Sharpe is illustrative only"
    }}, indent=2))


if __name__ == "__main__":
    main()
