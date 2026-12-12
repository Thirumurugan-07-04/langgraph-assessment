# Assignment 1 — Weather Agent Debugging

## Completed debugging work

The supplied source is repaired in `weather_agent/`. The agent now follows this
LangGraph flow:

```text
START → fetch_location_data → fetch_weather_data → generate_weather_info → END
```

The following defects were found and fixed:

- Corrected the misspelled `__main__` guard.
- Added the missing weather-fetch graph edge and compiled the graph.
- Preserved the location API response instead of replacing it with an empty dictionary.
- Aligned location validation with the `country_name` field used by the formatter.
- Restored the Open-Meteo endpoint that had been overwritten by an empty value.
- Corrected temperature threshold logic and wind-unit rendering.
- Replaced the UTF-16 requirements file with a valid UTF-8 dependency list.

## Run locally

```bash
pip install -r assignment_1/weather_agent/requirements.txt
python assignment_1/weather_agent/main.py
```

## Verification

`weather_agent_debug.ipynb` has saved output for:

- A deterministic location-to-weather workflow test.
- Malformed location data, with a clear validation error.
- A live IP-location and Open-Meteo run.

The report uses public APIs and therefore live location/weather values will vary.
