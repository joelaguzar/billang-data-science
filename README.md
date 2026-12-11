# ⚡ BILLANG Data Science (`billang-data-science`)

**Explaining Dormitory Electricity Cost Changes Using Daily Consumption and Philippine Tariff Data**

> *When a dormitory’s electricity bill jumps by **+18.46%** (**+PHP 604.44**), did residents actually use 18% more electricity per day—or did a utility rate hike and three extra days in the billing cycle distort the picture?*

**BILLANG Data Science** is the descriptive analytics engine and reproducible research module for the **BILLANG** dormitory utility app, supporting energy-use awareness under **UN SDG Target 12.8** (*ensuring people everywhere have the relevant information and awareness for sustainable development and lifestyles in harmony with nature*).

Rather than relying on black-box forecasting models that synthetic dorm data cannot validate, this repository implements a transparent, exact **Decimal** analytics pipeline and **FastAPI** service that separates electricity cost changes into **Daily Usage**, **Tariff Rate**, and **Billing-Cycle Length** effects—and optionally computes the daily reduction target consumed by the sibling **[BILLANG Tipid-Kuryente AI Planner (`billang-ai-search`)](https://github.com/joelaguzar/billang-ai-search)**.

---

## 📖 Table of Contents

1. [The Data Science Story & Research Questions](#-the-data-science-story--research-questions)
2. [Key Results & Quantitative Findings](#-key-results--quantitative-findings)
3. [Methodology, Exact Formulas & Cost Decomposition](#-methodology-exact-formulas--cost-decomposition)
4. [Repository Structure & File Reference](#-repository-structure--file-reference)
5. [API Contract, Cross-Platform Precision & AI Handoff](#-api-contract-cross-platform-precision--ai-handoff)
6. [Interactive Notebook & Visualizations](#-interactive-notebook--visualizations)
7. [Quickstart: Reproducing Everything Locally](#-quickstart-reproducing-everything-locally)
8. [Data Provenance, Literature Context & Caveats](#-data-provenance-literature-context--caveats)
9. [References & Citations](#-references--citations)
10. [Project Team & AI Disclosure](#-project-team--ai-disclosure)

---

## 🔍 The Data Science Story & Research Questions

### Why Raw Electricity Comparisons Mislead Dorm Residents
A student dormitory can record a noticeably higher kWh total or bill even when residents’ daily habits barely change. Comparing a 33-day meter window against a 30-day window introduces **three extra days** of baseline consumption, while month-to-month utility rate shifts move costs independently of behavior.

To untangle these signals at the room level, this project answers three core questions:

1. **Tariff Trend & Sensitivity:** How did Meralco’s published 200-kWh non-lifeline residential benchmark change from **January through November 2026**, and how much would that shift affect a fixed-usage cost scenario?
2. **Cycle-Length Distortion:** Across controlled billing durations and daily-use changes, how often does comparing **raw kWh** classify an increase differently from comparing **kWh/day**?
3. **Cost Attribution:** For two comparable dormitory periods, how much of the modeled cost difference comes from **daily usage**, the **applied per-kWh rate**, and **unequal cycle lengths**?

---

## 📊 Key Results & Quantitative Findings

### 1. Meralco 200-kWh Benchmark Trend (Jan–Nov 2026, 11 Monthly Observations)
Verified against all 11 official Meralco *Residential Bills at Typical Consumption Levels* PDFs (200-kWh non-lifeline row):
- **January 2026 Rate:** `PHP 12.9508 / kWh`
- **November 2026 Rate:** `PHP 15.5510 / kWh`
- **Net 11-Month Increase:** **`+PHP 2.6002 / kWh` (`+20.08%`)**
- **Median Across 11 Months:** `PHP 14.4833 / kWh` (range: `PHP 12.9508 – 15.5510 / kWh`)
- **Fixed-Usage Cost Sensitivity:** For an unchanged **120 kWh over 30 days**, applying January vs. November rates raises modeled cost from **`PHP 1,554.10`** to **`PHP 1,866.12`**—a **`+PHP 312.02`** bill increase with zero change in resident electricity consumption.

---

### 2. Billing-Cycle Distortion Experiment (320 Controlled Scenarios)
Crossing all **64 ordered pairs** of previous and current cycle lengths (`27` to `34` days) with **5 prescribed daily-use changes** (`−20%`, `0%`, `+10%`, `+15%`, `+20%`) from a `4 kWh/day` baseline produces **320 deterministic scenarios** tested against a strict **`> +15%`** increase threshold (verified with exact rational arithmetic):

| Prescribed Daily Change | Scenarios | Raw kWh Falsely Flags `> +15%` | Raw kWh Misses Daily `> +15%` |
| :--- | :---: | :---: | :---: |
| `−20%` | 64 | 0 | 0 |
| `0%` *(no daily change)* | 64 | **6** | 0 |
| `+10%` | 64 | **21** | 0 |
| `+15%` *(at threshold)* | 64 | **28** | 0 |
| `+20%` *(true increase)* | 64 | 0 | **21** |
| **Total** | **320** | **55** | **21** |

- **Finding:** **76 of 320 scenarios (23.75%)** are misclassified when comparing raw cycle kWh instead of `kWh/day`—including **6 false alarms** when daily habits did not change at all (`0%`) and **21 missed warnings** when daily usage actually jumped `+20%`.

---

### 3. Worked Two-Period Dormitory Decomposition (`data/fixtures/two_periods.json`)
Comparing a **30-day** baseline period (`195.00 kWh`, `6.5000 kWh/day`, Sep 2026 benchmark `PHP 14.7424/kWh`) against a **33-day** current period (`231.00 kWh`, `7.0000 kWh/day`, Oct 2026 benchmark `PHP 15.0615/kWh`):

- **Raw kWh Change:** `+36.00 kWh` (**`+18.46%`**)
- **Daily Usage Change (`kWh/day`):** `+0.5000 kWh/day` (**`+7.69%`** — less than half the raw percentage jump)
- **Modeled Cost Breakdown (Validated Against `data/fixtures/two_periods_expected.json`):**

| Cost Component | Impact (PHP) | Share of Total Spike | Plain-Language Explanation |
| :--- | :---: | :---: | :--- |
| **Daily Usage Effect (30-Day)** | **`+223.53`** | 37.0% | True behavioral increase (`+0.50 kWh/day` at the midpoint rate). |
| **Rate Effect (30-Day)** | **`+64.62`** | 10.7% | Tariff change (`PHP 14.7424 → 15.0615/kWh`) on midpoint 30-day usage. |
| **30-Day Normalized Subtotal** | **`+288.15`** | **47.7%** | Apples-to-apples 30-day cost increase (`PHP 2,874.77 → 3,162.92`). |
| **Cycle-Length Adjustment (+3 days)** | **`+316.29`** | 52.3% | Calendar artifact from comparing a 33-day cycle against a 30-day cycle. |
| **Total Cycle Cost Change** | **`+604.44`** | **100.0%** | Modeled cost jump across actual cycle lengths (`PHP 2,874.77 → 3,479.21`). |

*(Unrounded identity checks: `223.52925 + 64.61775 = 288.1470` PHP; `288.1470 + 316.2915 = 604.4385` PHP.)*

- **Downstream Budget Target (`budget_30d_php = "2500.00"`):** Since the latest 30-day run rate (`PHP 3,162.92`) exceeds the `PHP 2,500.00` target (`over_budget: true`), the engine outputs **`target_kwh_reduction_per_day: "1.467130"`**, ready for the AI appliance planner.

---

## 🧮 Methodology, Exact Formulas & Cost Decomposition

### 1. Per-Period Normalization & Cost Metrics
For each validated period with elapsed days `d = end_date − start_date` (start-inclusive, end-exclusive), meter difference `U = end_reading_kwh − start_reading_kwh`, and rate `r` (`PHP/kWh`):

| Metric | Formula |
| :--- | :--- |
| **Daily Usage (`kWh/day`)** | `q = U ÷ d` |
| **30-Day Normalized Usage (`kWh`)** | `E = 30 × q` |
| **Modeled Cycle Cost (`PHP`)** | `C_cycle = U × r` |
| **Modeled 30-Day Cost (`PHP`)** | `C_30 = E × r` |
| **Percentage Change** | `100 × (current − previous) ÷ previous` (returns `null` if previous is `0`) |

### 2. Midpoint Cost Decomposition (Periods `0` → `1`)
Using the symmetric **midpoint method** (splitting the interaction term equally between usage and rate changes) with identical rate basis and reference across both periods:

| Cost Effect | Exact Formula (`PHP`) |
| :--- | :--- |
| **Daily Usage Effect (30-Day)** | `(E₁ − E₀) × (r₀ + r₁) ÷ 2` |
| **Rate Effect (30-Day)** | `(r₁ − r₀) × (E₀ + E₁) ÷ 2` |
| **Total 30-Day Cost Change** | `C_30,1 − C_30,0` *(equals usage effect + rate effect before rounding)* |
| **Cycle-Length Adjustment** | `(d₁ − 30) × q₁ × r₁ − (d₀ − 30) × q₀ × r₀` |
| **Total Cycle Cost Change** | `C_cycle,1 − C_cycle,0` *(equals 30-day change + cycle-length adjustment before rounding)* |

### 3. Optional 30-Day Budget Target (AI Handoff)
When a 30-day budget `B` (`budget_30d_php`) and positive latest rate `r₁` are supplied:

```text
over_budget = (30 × q₁ × r₁) > B        # evaluated before rounding
target_kwh_reduction_per_day = max(0, q₁ − B ÷ (30 × r₁))
```

The reduction target is rounded **up** to 6 decimal places as a string so downstream optimization never understates a positive target.

### 4. Exact Decimal Arithmetic
All core calculations (`src/analytics.py`) use Python’s `Decimal` rather than binary IEEE-754 floating-point, rounding monetary outputs half-up to centavos at the API boundary and accepting/returning plain nonnegative decimal strings (up to **24 significant digits**) for exact **Python ↔ Dart** interoperability.

---

## 🗂️ Repository Structure & File Reference

```text
billang-data-science/
├── .gitignore                          # Git ignore rules (virtual environments, caches, generated artifacts)
├── README.md                           # Project documentation, methodology, findings & API usage
├── requirements.txt                    # Pinned Python dependencies (tested with Python 3.12)
├── billang_analysis.ipynb              # Reproducible Jupyter notebook: tariff, grid & cost analysis + 4 PNGs
├── meralco_published_bills.csv         # Official Meralco non-lifeline bills across listed kWh tiers (Jan–Nov 2026)
│
├── data/                               # Reference tariff data, provenance logs & deterministic fixtures
│   ├── meralco_200kwh_2026.csv         # 11-month 200-kWh non-lifeline Meralco benchmark dataset (Jan–Nov 2026)
│   ├── sources.md                      # Source PDF URLs, retrieval provenance & synthetic input notes
│   └── fixtures/
│       ├── two_periods.json            # Reference two-period dorm payload (Sep/Oct 2026 benchmark rates)
│       └── two_periods_expected.json   # Ground-truth API output validating the PHP 604.44 breakdown
│
├── src/                                # Production FastAPI service & Decimal analytics module
│   ├── __init__.py                     # Package marker for `src`
│   ├── main.py                         # FastAPI app (`src.main:app`) & HTTP endpoints
│   ├── models.py                       # Pydantic schemas, ISO date checks & 24-digit decimal string validation
│   ├── analytics.py                    # Normalization, midpoint decomposition, 320-grid & budget math
│   └── rates.py                        # Loader for `data/meralco_200kwh_2026.csv` & snapshot metadata
│
├── tests/                              # Automated offline verification suite (`pytest -q`)
│   ├── test_analytics.py               # Unit tests for identities, edge cases, scenario grid & tariff CSV
│   └── test_api.py                     # Integration tests for HTTP 200/422 contracts & fixture parity
│
└── report_figures/                     # Generated at runtime by `billang_analysis.ipynb` (4 PNG charts)
```

### File-by-File Inventory

| Path | Component | Responsibility |
| :--- | :--- | :--- |
| `src/main.py` | API Entrypoint | Exposes `/api/v1/health`, `/api/v1/ds/rates`, and `/api/v1/ds/analyze-consumption` (`src.main:app`). |
| `src/models.py` | Validation & Schemas | Enforces ISO-8601 dates, continuous non-decreasing meter intervals, positive rates, and decimal-string precision. |
| `src/analytics.py` | Analytics Engine | Implements exact `Decimal` period normalization, midpoint cost decomposition, cycle-length adjustment, and budget targets. |
| `src/rates.py` | Tariff Loader | Loads the 11 historical 200-kWh non-lifeline Meralco rows (`data/meralco_200kwh_2026.csv`) and snapshot ID. |
| `tests/test_analytics.py` | Unit Tests | Verifies unrounded cost identities, zero-consumption/missing-rate edge cases, and tariff data integrity. |
| `tests/test_api.py` | API Tests | Verifies `/health`, `/ds/rates`, HTTP `422` validation errors, and deterministic parity with `two_periods_expected.json`. |
| `data/meralco_200kwh_2026.csv` | API Tariff Dataset | 11 monthly Meralco 200-kWh non-lifeline benchmark rates (`2026-01` to `2026-11`). |
| `meralco_published_bills.csv` | Notebook Dataset | Official Meralco non-lifeline published bills at every listed consumption level (`2026-01` to `2026-11`). |
| `data/sources.md` | Provenance Log | Documents official Meralco source PDF URLs, extraction rules, and synthetic dorm assumptions. |
| `data/fixtures/two_periods.json` | Fixture (Request) | Reproducible two-period input payload (`30` vs. `33` days, `PHP 2,500.00` budget). |
| `data/fixtures/two_periods_expected.json` | Fixture (Expected) | Expected JSON response verifying `PHP 288.15` (30-day) and `PHP 604.44` (cycle) outputs. |
| `billang_analysis.ipynb` | Research Notebook | Runs the full descriptive analysis across published Meralco tiers and saves 4 PNG charts to `report_figures/`. |
| `report_figures/` | Generated Output | Stores the 4 PNG charts exported when running all cells of `billang_analysis.ipynb`. |

---

## 🔌 API Contract, Cross-Platform Precision & AI Handoff

Live OpenAPI/Swagger documentation is available at `http://127.0.0.1:8000/docs` while running.

### Endpoints

| Method | Endpoint | Behavior |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service readiness check and active dataset snapshot ID |
| `GET` | `/api/v1/ds/rates` | Returns all 11 historical 200-kWh non-lifeline Meralco rows (Jan–Nov 2026) with source PDF links |
| `POST` | `/api/v1/ds/analyze-consumption` | Analyzes 1 or 2 completed periods + optional `budget_30d_php`. Returns `HTTP 200` for valid payloads (including `comparison: null` for 1 period or `cost_comparison_status: missing_rate / incompatible_rate_basis`) and `HTTP 422` for invalid dates, decreasing readings, overlaps, or malformed decimals. |

### Input & Provenance Rules
- **Numeric Precision:** Decimal fields must be **plain, nonnegative decimal strings** (up to **24 significant digits**, no scientific notation). Rates must be strictly positive (`> 0`).
- **Continuous Meter Intervals:** `end_date > start_date`, `end_reading_kwh ≥ start_reading_kwh`, no duplicate or overlapping periods, and adjacent shared boundary dates must have matching readings. Gaps are reported as `gap_days`.
- **Rate Basis Compatibility:** Comparative cost effects require both periods to share the same `rate_basis` (`landlord_flat_rate`, `bill_stated_per_kwh_rate`, or `published_benchmark`) and `rate_reference`. Otherwise, daily usage comparison still runs while cost effects return `null` with `incompatible_rate_basis`.

### Sample Requests

**Unix / macOS (`bash` / `zsh`):**
```bash
curl -fsS http://127.0.0.1:8000/api/v1/health
curl -fsS http://127.0.0.1:8000/api/v1/ds/rates
curl -fsS -H 'Content-Type: application/json' \
  --data-binary @data/fixtures/two_periods.json \
  http://127.0.0.1:8000/api/v1/ds/analyze-consumption
```

**Windows (PowerShell):**
```powershell
curl.exe -fsS http://127.0.0.1:8000/api/v1/health
curl.exe -fsS http://127.0.0.1:8000/api/v1/ds/rates
curl.exe -fsS -H "Content-Type: application/json" `
  --data-binary "@data/fixtures/two_periods.json" `
  http://127.0.0.1:8000/api/v1/ds/analyze-consumption
```

### Downstream Handoff to `billang-ai-search`
When `budget` is non-null and `budget.over_budget` is `true`, the BILLANG client passes `budget.target_kwh_reduction_per_day` (`"1.467130"` in the fixture), `latest_period.rate_php_per_kwh`, `rate_basis`, `rate_reference`, and `data_origin` directly to `POST /api/v1/ai/plan-savings` in [`billang-ai-search`](https://github.com/joelaguzar/billang-ai-search).

---

## 📈 Interactive Notebook & Visualizations

[`billang_analysis.ipynb`](billang_analysis.ipynb) extends the analysis beyond the API’s 200-kWh benchmark by examining **published Meralco non-lifeline bills at every listed consumption level from January through November 2026** in [`meralco_published_bills.csv`](meralco_published_bills.csv), alongside the 320-scenario distortion experiment and the worked dorm waterfall decomposition.

Running all cells displays **four analytical figures** inline and exports PNG files to `report_figures/`.

---

## 🚀 Quickstart: Reproducing Everything Locally

Tested with **Python 3.12**. After installing dependencies, all tests, API calls, and notebook runs execute completely offline against local files.

### 1. Clone, Set Up Environment & Run Tests
**Linux / macOS:**
```bash
git clone https://github.com/joelaguzar/billang-data-science.git
cd billang-data-science
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/joelaguzar/billang-data-science.git
cd billang-data-science
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pytest -q
```

### 2. Start the Analytics API
```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000/docs` in your browser to test endpoints interactively.

### 3. Run the Jupyter Notebook
```bash
python -m pip install jupyterlab
jupyter lab billang_analysis.ipynb
```
Inside JupyterLab, select **Run All Cells** to regenerate all 4 figures in `report_figures/`.

---

## 📚 Data Provenance, Literature Context & Caveats

- **Tariff Data Provenance:** All 11 benchmark rates (`PHP 12.9508` to `15.5510/kWh`) were transcribed and cross-checked against Meralco’s official monthly *Residential Bills at Typical Consumption Levels* and *Summary of Schedule of Rates* PDFs (`2026-01` through `2026-11`). Full source URLs and extraction notes live in [`data/sources.md`](data/sources.md).
- **National Household Literature Context:**
  - **Philippine Statistics Authority (PSA, Nov 2026):** National headline CPI inflation stood at **7.8%** in October 2026, while *Housing, Water, Electricity, Gas, and Other Fuels* rose **9.3%** year-on-year (up from 8.4% in September 2026 and 2.7% in October 2025).
  - **Philippines Department of Energy (DOE HECS, 2025):** Across roughly 45,000 surveyed household units, average monthly electricity consumption among distributor-supplied households rose from **108.17 kWh (2011)** to **266.88 kWh (2023)**, with **71.0%** citing high electricity costs in 2023.
- **Scope & Billing Caveats:**
  - Dormitory meter readings and budgets in fixtures are **synthetic**; no student identifiers, account numbers, or payment receipts are stored.
  - Modeled costs assume a constant per-kWh rate per period. Real utility bills and landlord sub-metering arrangements may include fixed metering/customer charges, tiered rates, taxes, subsidies, and billing adjustments.
  - Actual dorm bill splitting, payments, and user screens remain in **BILLANG**.

---

## 📖 References & Citations

1. **Meralco.** *Rates Archive (January–November 2026 Residential Bills at Typical Consumption Levels & Summary of Schedule of Rates)*. [https://www.meralco.com.ph/governance/regulatory/rates-archive](https://www.meralco.com.ph/governance/regulatory/rates-archive) · [Website Terms of Use](https://www.meralco.com.ph/terms-conditions)
2. **Philippine Statistics Authority (PSA).** *Summary Inflation Report Consumer Price Index (2018=100), October 2026* (5 Nov 2026). [October 2026 Release](https://psa.gov.ph/price-indices/cpi-ir/node/1684084413) · [October 2025 Release](https://psa.gov.ph/content/summary-inflation-report-consumer-price-index-2018100-october-2025) · [OpenSTAT Price Indices Metadata](https://openstat.psa.gov.ph/Metadata/Prices/Price-Indices)
3. **Vivar, D. V. (Philippines Department of Energy).** *Survey Implementation of the 2023 Household Energy Consumption Survey (HECS)*. IEA Workshop Presentation (11 June 2025). [PDF](https://iea.blob.core.windows.net/assets/f0dca78d-a348-49e2-af4a-8213a41eef13/20250610_Philippines_IEAPresentationHECS_IEAWorkshop_final.pdf)
4. **United Nations.** *Sustainable Development Goal 12, Target 12.8*. [https://sdgs.un.org/goals/goal12](https://sdgs.un.org/goals/goal12)
5. **FastAPI Documentation.** *Request Body*, *Handling Errors*, and *Testing*. [Request Body](https://fastapi.tiangolo.com/tutorial/body/) · [Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) · [Testing](https://fastapi.tiangolo.com/tutorial/testing/)
6. **ASEAN Foundation & SAP.** *ASEAN Data Science Explorers — Storyboard Methodology*. [Competition Overview](https://aseandse.org/thecompetition/) · [Storyboard Requirement](https://aseandse.org/data-analytics-storyboard-requirement/)
7. **Meralco.** *Manage Your Monthly Consumption (Appliance Calculator Guide)*. [https://www.meralco.com.ph/residential/bright-ideas/manage-your-monthly-consumption](https://www.meralco.com.ph/residential/bright-ideas/manage-your-monthly-consumption)
8. **BILLANG Tipid-Kuryente AI Search.** Downstream classical AI optimization module: [joelaguzar/billang-ai-search](https://github.com/joelaguzar/billang-ai-search).

---

## 👥 Project Team & AI Disclosure

### Group Members
- **Aguzar, Joel Lazernie**
- **Dimayuga, Kristal Clarisse**
- **Perez, Brian Kristofer**
- **Saludo, Noel Zyrence**

### AI Assistance Disclosure
ChatGPT assisted with the notebook, analytics, API, fixture tests, and documentation. Each student should record and verify their own contribution before submission.
