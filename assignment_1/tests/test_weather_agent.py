from __future__ import annotations

import sys
from pathlib import Path
from unittest.mock import patch

import pytest


WEATHER_AGENT_DIR = Path(__file__).resolve().parents[1] / "weather_agent"
sys.path.insert(0, str(WEATHER_AGENT_DIR))

from components.helper_functions import classify_temperature
from graph import weather_agent


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self.payload


LOCATION = {
    "city": "Pune",
    "region": "Maharashtra",
    "country_name": "India",
    "latitude": 18.5204,
    "longitude": 73.8567,
    "utc_offset": "+05:30",
    "timezone": "Asia/Kolkata",
}

WEATHER = {
    "current_weather_units": {"temperature": "°C", "windspeed": "km/h"},
    "current_weather": {
        "time": "2026-12-12T08:30",
        "temperature": 24.5,
        "windspeed": 11.0,
        "winddirection": 90,
        "is_day": 1,
        "weathercode": 2,
    },
}


def initial_state() -> dict:
    return {
        "name": "Asha",
        "location_data": None,
        "weather_data": None,
        "weather_info": None,
    }


def test_full_graph_fetches_location_then_weather_and_formats_report() -> None:
    with patch(
        "components.nodes.requests.get",
        side_effect=[FakeResponse(LOCATION), FakeResponse(WEATHER)],
    ) as get:
        result = weather_agent.invoke(initial_state())

    assert get.call_count == 2
    assert result["location_data"]["city"] == "Pune"
    assert "Good morning, Asha!" in result["weather_info"]
    assert "Pune, Maharashtra, India" in result["weather_info"]
    assert "Temperature: 24.5°C (comfortable)" in result["weather_info"]
    assert "Wind: 11.0 km/h" in result["weather_info"]


@pytest.mark.parametrize(
    ("temperature", "expected"),
    [(5, "cold"), (15, "cool"), (24, "comfortable"), (29, "warm"), (35, "hot")],
)
def test_temperature_classification(temperature: float, expected: str) -> None:
    assert classify_temperature(temperature) == expected


def test_invalid_location_response_returns_a_clear_error() -> None:
    invalid_location = {"city": "Pune"}
    with patch("components.nodes.requests.get", return_value=FakeResponse(invalid_location)):
        with pytest.raises(Exception, match="Missing required field: region"):
            weather_agent.invoke(initial_state())
