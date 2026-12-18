import argparse
import subprocess
import sys
from collections.abc import Callable

DAILY_STEPS = [
    "governed_portfolio.ingestion",
    "governed_portfolio.account_snapshot",
    "governed_portfolio.quality",
    "governed_portfolio.governance",
    "governed_portfolio.retrieval_registry",
    "governed_portfolio.ai_governance",
]


def run_daily(execute: bool = False, runner: Callable[[list[str]], int] | None = None) -> list[str]:
    completed = []
    for module in DAILY_STEPS:
        command = [sys.executable, "-m", module]
        print(" ".join(command))
        if execute:
            return_code = runner(command) if runner else subprocess.run(command, check=False).returncode
            if return_code != 0:
                raise RuntimeError(f"Daily step failed: {module} returned {return_code}")
        completed.append(module)
    return completed


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="Run steps; default is dry-run plan only")
    args = parser.parse_args()
    completed = run_daily(execute=args.execute)
    print(f"Daily run {'executed' if args.execute else 'planned'}: {len(completed)} steps")
    print("No paper order is placed by the daily runner.")


if __name__ == "__main__":
    main()