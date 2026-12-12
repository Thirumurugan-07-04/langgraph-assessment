from __future__ import annotations

import pandas as pd

from assignment_2.stock_agent.agent import build_stock_graph, run_stock_analysis


def test_graph_reports_invalid_ticker_without_fetching() -> None:
    result = run_stock_analysis("bad ticker!")

    assert result["error"].startswith("Ticker must")
    assert "Unable to complete analysis" in result["report"]


def test_graph_can_analyse_injected_history() -> None:
    # A steady rise creates a positive trend; this keeps the test offline.
    history = pd.DataFrame({"Close": [100 + day * 0.4 for day in range(60)]})
    result = build_stock_graph().invoke({"ticker": "DEMO", "history": history})

    assert result["recommendation"] in {"BUY", "HOLD", "SELL"}
    assert "STOCK ANALYSIS REPORT" in result["report"]
    assert "SMA (10-day)" in result["report"]
