"""LangGraph workflow for stock data, indicators, recommendation, and report."""

from __future__ import annotations

from typing import Literal, TypedDict

import pandas as pd
from langgraph.graph import END, START, StateGraph

from .data_source import fetch_history
from .indicators import calculate_indicators, latest_indicator_values


class StockState(TypedDict, total=False):
    ticker: str
    valid: bool
    history: pd.DataFrame
    indicators: pd.DataFrame
    values: dict[str, float]
    recommendation: Literal["BUY", "HOLD", "SELL"]
    rationale: str
    report: str
    error: str


def validate_ticker(state: StockState) -> StockState:
    """Normalise a ticker and reject unsafe/malformed input before a request."""
    ticker = str(state.get("ticker", "")).strip().upper()
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.-")
    if not ticker or len(ticker) > 15 or any(character not in allowed for character in ticker):
        return {
            "ticker": ticker,
            "valid": False,
            "error": "Ticker must contain 1–15 letters, digits, dots, or hyphens.",
        }
    return {"ticker": ticker, "valid": True}


def select_after_validation(state: StockState) -> Literal["fetch_data", "format_report"]:
    return "fetch_data" if state.get("valid") else "format_report"


def fetch_data(state: StockState) -> StockState:
    """Fetch data unless deterministic history was supplied for a demo/test."""
    if isinstance(state.get("history"), pd.DataFrame) and not state["history"].empty:
        return {"history": state["history"].copy()}
    try:
        return {"history": fetch_history(state["ticker"])}
    except (RuntimeError, ValueError) as exc:
        return {"error": str(exc)}


def select_after_fetch(state: StockState) -> Literal["calculate_indicators", "format_report"]:
    return "format_report" if state.get("error") else "calculate_indicators"


def calculate_technical_indicators(state: StockState) -> StockState:
    try:
        indicators = calculate_indicators(state["history"])
        return {"indicators": indicators, "values": latest_indicator_values(indicators)}
    except (KeyError, ValueError) as exc:
        return {"error": str(exc)}


def select_after_indicators(state: StockState) -> Literal["make_recommendation", "format_report"]:
    return "format_report" if state.get("error") else "make_recommendation"


def make_recommendation(state: StockState) -> StockState:
    """Apply the documented trend/momentum rules to the latest indicators."""
    value = state["values"]
    bullish_trend = value["Close"] > value["SMA_10"] > value["SMA_20"]
    bearish_trend = value["Close"] < value["SMA_10"] < value["SMA_20"]
    rsi = value["RSI_14"]

    if bullish_trend and 50 <= rsi <= 70:
        return {
            "recommendation": "BUY",
            "rationale": "Price is above both moving averages and RSI shows positive, not overbought momentum.",
        }
    if bearish_trend:
        return {
            "recommendation": "SELL",
            "rationale": "Price is below both moving averages, indicating a bearish trend.",
        }
    if rsi > 70:
        return {
            "recommendation": "SELL",
            "rationale": "RSI is above 70, indicating potentially overbought momentum.",
        }
    return {
        "recommendation": "HOLD",
        "rationale": "Trend and momentum do not meet the explicit BUY or SELL conditions.",
    }


def format_report(state: StockState) -> StockState:
    """Create a readable report for both successful and failed analyses."""
    ticker = state.get("ticker", "(missing ticker)")
    if state.get("error"):
        return {
            "report": (
                "STOCK ANALYSIS REPORT\n"
                + ("=" * 44)
                + f"\nTicker: {ticker}\nStatus: Unable to complete analysis\n"
                + f"Reason: {state['error']}\n"
                + "\nTry a valid ticker (for example, MSFT) and check the network connection."
            )
        }

    values = state["values"]
    return {
        "report": (
            "STOCK ANALYSIS REPORT\n"
            + ("=" * 44)
            + f"\nTicker: {ticker}\n"
            + f"Latest Close: ${values['Close']:.2f}\n"
            + f"SMA (10-day): ${values['SMA_10']:.2f}\n"
            + f"SMA (20-day): ${values['SMA_20']:.2f}\n"
            + f"RSI (14-day): {values['RSI_14']:.2f}\n"
            + ("-" * 44)
            + f"\nRECOMMENDATION: {state['recommendation']}\n"
            + f"Reasoning: {state['rationale']}\n"
            + "\nFor educational use only — not financial advice."
        )
    }


def build_stock_graph():
    """Build and compile the explicit LangGraph state machine."""
    workflow = StateGraph(StockState)
    workflow.add_node("validate_ticker", validate_ticker)
    workflow.add_node("fetch_data", fetch_data)
    workflow.add_node("calculate_indicators", calculate_technical_indicators)
    workflow.add_node("make_recommendation", make_recommendation)
    workflow.add_node("format_report", format_report)
    workflow.add_edge(START, "validate_ticker")
    workflow.add_conditional_edges("validate_ticker", select_after_validation)
    workflow.add_conditional_edges("fetch_data", select_after_fetch)
    workflow.add_conditional_edges("calculate_indicators", select_after_indicators)
    workflow.add_edge("make_recommendation", "format_report")
    workflow.add_edge("format_report", END)
    return workflow.compile()


def run_stock_analysis(ticker: str) -> StockState:
    """Run a live analysis for a user-provided ticker."""
    return build_stock_graph().invoke({"ticker": ticker})
