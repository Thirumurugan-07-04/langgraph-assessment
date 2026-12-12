from __future__ import annotations

import pandas as pd
import pytest

from assignment_2.stock_agent.indicators import calculate_indicators, latest_indicator_values


def test_calculates_requested_indicators() -> None:
    history = pd.DataFrame({"Close": range(100, 130)})
    indicators = calculate_indicators(history)

    assert indicators["SMA_10"].iloc[-1] == pytest.approx(124.5)
    assert indicators["SMA_20"].iloc[-1] == pytest.approx(119.5)
    assert indicators["RSI_14"].iloc[-1] == pytest.approx(100.0)
    assert latest_indicator_values(indicators)["Close"] == 129.0


def test_rejects_insufficient_history() -> None:
    with pytest.raises(ValueError, match="At least 20"):
        calculate_indicators(pd.DataFrame({"Close": range(19)}))
