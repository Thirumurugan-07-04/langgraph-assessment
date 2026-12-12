# LangGraph Assessment

This repository contains both parts of the final assessment.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
pytest assignment_2/tests -q
python -m assignment_2.main MSFT
```

Run the demonstrations in:

- `assignment_1/weather_agent_debug.ipynb`
- `assignment_2/stock_analysis_demo.ipynb`

## Repository layout

```text
.
├── assignment_1/             # Weather-agent debugging notes and notebook
└── assignment_2/             # Stock-analysis LangGraph agent and tests
```

## Assignment 1 status

The supplied weather-agent source has been debugged and repaired. The notebook documents the concrete bugs, fixes, controlled tests, malformed-response handling, and a live weather-API result. See `assignment_1/README.md` for the repaired flow and local run command.

## Assignment 2 recommendation rules

The assessment asks for recommendation logic but does not prescribe thresholds. This implementation makes the rules explicit:

| Recommendation | Rule |
| --- | --- |
| BUY | Close > SMA-10 > SMA-20 and RSI is 50–70 |
| SELL | Close < SMA-10 < SMA-20, or RSI > 70 |
| HOLD | Any other valid combination |

This is a technical exercise, not financial advice. Market data can be delayed, incomplete, or unavailable.
