# BILLANG Data Science

A reproducible analysis and API for comparing electricity use across dormitory billing periods. The worked example explains a **PHP 604.44** estimated increase through **PHP 223.53** from daily consumption, **PHP 64.62** from rate change, and **PHP 316.29** from cycle length. The first two effects give a **PHP 288.15** increase when both periods are standardized to 30 days. Dorm inputs are synthetic and the tariff inputs are official Meralco benchmarks.

## Run from a fresh checkout

Tested with Python 3.12. From the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1` or use `.\.venv\Scripts\python.exe` for each Python command. After dependency installation, data processing and tests use local files.

## API

Open [interactive API documentation](http://127.0.0.1:8000/docs) while the server runs. Outputs use fixed-point decimal strings to preserve values in Python and Dart.

| Method | Endpoint | Input or purpose |
|---|---|---|
| GET | `/api/v1/health` | Readiness and snapshot ID |
| GET | `/api/v1/ds/rates` | 11 historical benchmark rates and source PDFs |
| POST | `/api/v1/ds/analyze-consumption` | One or two complete periods and optional 30-day budget |

On a Unix shell:

```bash
curl -fsS http://127.0.0.1:8000/api/v1/health
curl -fsS http://127.0.0.1:8000/api/v1/ds/rates
curl -fsS -H 'Content-Type: application/json' \
  --data-binary @data/fixtures/two_periods.json \
  http://127.0.0.1:8000/api/v1/ds/analyze-consumption
```

On Windows use `curl.exe` for the actual cURL program. The expected response is in [two_periods_expected.json](data/fixtures/two_periods_expected.json). Decimal request fields must be plain, nonnegative decimal strings with up to 24 significant digits. Rates must be positive. Days are calculated from ISO dates. Use the same stable rate basis and reference across two periods to show comparable cost effects.

## Notebook and data

To run the analysis interactively, install JupyterLab in the same environment with `python -m pip install jupyterlab`. Open [billang_analysis.ipynb](billang_analysis.ipynb) and choose **Run All Cells**. The notebook shows all three charts and saves local copies of its tables and figures in `billang_notebook_outputs/`.

The 320 synthetic comparisons show 55 false flags and 21 missed increases when using raw cycle kWh against the daily-use threshold above +15%. See [data provenance](data/sources.md) for the inputs and [the worked request](data/fixtures/two_periods.json) for the API example.

The design supports energy-awareness education under UN SDG Target 12.8. The historical series covers the 200-kWh non-lifeline Meralco benchmark from January through November 2026. The 320 comparisons describe the scenario grid. Actual utility costs depend on billing terms, fixed charges, taxes, and account classification. Actual dorm bill splitting remains in BILLANG.

## Contribution and disclosure

ChatGPT assisted with the notebook, analytics, API, fixture tests, and documentation. Each student should record and verify their own contribution before submission.
