"""Technical-indicator calculations used by the stock-analysis graph."""

from __future__ import annotations

import pandas as pd


REQUIRED_HISTORY_ROWS = 20


def calculate_indicators(history: pd.DataFrame) -> pd.DataFrame:
    """Return history with 10/20-day SMAs and a 14-day Wilder-style RSI.

    The input must contain a numeric ``Close`` column and at least 20 rows,
    which is enough to calculate both requested moving averages.  RSI uses
    exponentially weighted average gains/losses with alpha=1/14.
    """
    if "Close" not in history.columns:
        raise ValueError("Historical data must include a 'Close' column.")
    if len(history) < REQUIRED_HISTORY_ROWS:
        raise ValueError(
            f"At least {REQUIRED_HISTORY_ROWS} price rows are required; received {len(history)}."
        )

    frame = history.copy()
    close = pd.to_numeric(frame["Close"], errors="coerce")
    if close.isna().any():
        raise ValueError("Close prices contain missing or non-numeric values.")

    frame["SMA_10"] = close.rolling(window=10, min_periods=10).mean()
    frame["SMA_20"] = close.rolling(window=20, min_periods=20).mean()

    change = close.diff()
    gains = change.clip(lower=0)
    losses = -change.clip(upper=0)
    average_gain = gains.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    average_loss = losses.ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    relative_strength = average_gain / average_loss.replace(0, float("nan"))
    rsi = 100 - (100 / (1 + relative_strength))

    # A sequence with no losses is maximally strong rather than undefined.
    frame["RSI_14"] = rsi.where(average_loss != 0, 100.0)
    return frame


def latest_indicator_values(indicators: pd.DataFrame) -> dict[str, float]:
    """Extract the most recent complete values required for a recommendation."""
    latest = indicators.iloc[-1]
    keys = ("Close", "SMA_10", "SMA_20", "RSI_14")
    values = {key: float(latest[key]) for key in keys}
    missing = [key for key, value in values.items() if pd.isna(value)]
    if missing:
        raise ValueError(f"Latest indicators are incomplete: {', '.join(missing)}.")
    return values
