# Assignment 2 — Stock Market Analysis Agent

## Run it

From the repository root:

```bash
python -m assignment_2.main MSFT
pytest assignment_2/tests -q
```

For the documented demonstration with saved output, run `stock_analysis_demo.ipynb`.

## Graph architecture

```text
START → validate_ticker → fetch_data → calculate_indicators → make_recommendation → format_report → END
             │                 │                 │
             └── invalid ──────┴── data/error ───┴──────────────→ format_report
```

- `validate_ticker` normalizes the input and rejects malformed symbols before a network call.
- `fetch_data` uses `yfinance` to download daily history, retains the latest 60 rows, and normalizes yfinance's possible multi-level columns.
- `calculate_indicators` computes SMA-10, SMA-20, and Wilder-style RSI-14.
- `make_recommendation` applies the documented trend and momentum rules.
- `format_report` produces a useful report for either a successful analysis or an expected failure.

## Recommendation rules

- **BUY**: Close > SMA-10 > SMA-20 and RSI is between 50 and 70, inclusive.
- **SELL**: Close < SMA-10 < SMA-20, or RSI is above 70.
- **HOLD**: Any other valid signal combination.

## Error handling

The agent returns a formatted error report for malformed tickers, unavailable or invalid market data, fewer than 60 available rows, missing columns, incomplete indicator values, dependency issues, and yfinance/network failures. It does not expose an unhandled provider exception to the caller.

This project is for educational use and does not provide investment advice.
