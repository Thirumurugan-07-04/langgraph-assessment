"""Command-line entry point for the stock analysis agent."""

from __future__ import annotations

import argparse

from assignment_2.stock_agent.agent import run_stock_analysis


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyse a stock using LangGraph.")
    parser.add_argument("ticker", help="Stock ticker, for example MSFT or AAPL")
    args = parser.parse_args()

    result = run_stock_analysis(args.ticker)
    print(result["report"])
    return 0 if not result.get("error") else 1


if __name__ == "__main__":
    raise SystemExit(main())
