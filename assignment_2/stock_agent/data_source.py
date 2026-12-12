"""Market-data retrieval isolated from graph and indicator code."""

from __future__ import annotations

import pandas as pd


def fetch_history(ticker: str, period: str = "3mo") -> pd.DataFrame:
    """Fetch daily market data and return the most recent 60 rows.

    Three months provides at least 60 calendar trading observations in normal
    market conditions. A clear error is raised for an invalid ticker, a market
    holiday edge case, or a network/provider issue.
    """
    try:
        import yfinance as yf
    except ImportError as exc:  # pragma: no cover - depends on environment
        raise RuntimeError("yfinance is not installed. Run pip install -r requirements.txt.") from exc

    try:
        history = yf.download(
            ticker,
            period=period,
            interval="1d",
            auto_adjust=True,
            progress=False,
            threads=False,
        )
    except Exception as exc:  # yfinance exposes several provider exceptions
        raise RuntimeError(f"Could not fetch market data for {ticker}: {exc}") from exc

    if history.empty:
        raise ValueError(
            f"No price data was returned for '{ticker}'. Check the ticker and network connection."
        )

    # yfinance may return a MultiIndex even for a single ticker.
    if isinstance(history.columns, pd.MultiIndex):
        history.columns = history.columns.get_level_values(0)
    history = history.loc[:, ~history.columns.duplicated()].copy()
    if "Close" not in history.columns:
        raise ValueError(f"Market data for '{ticker}' has no Close column.")

    history = history.tail(60)
    if len(history) < 60:
        raise ValueError(
            f"Only {len(history)} rows were returned for '{ticker}'; 60 are required for this analysis."
        )
    return history
