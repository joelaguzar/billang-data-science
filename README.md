# ⚡ BILLANG Data Science

**Untangling Dormitory Electricity Bills: Separating Behavior, Utility Tariffs, and Calendar Artifacts**

> *When a dormitory’s electricity bill jumps by **PHP 604.44** in a single cycle, who—or what—is actually responsible?*

Most dorm residents look at a higher bill and immediately assume they left the air conditioner on too long, or blame a utility rate hike. **BILLANG Data Science** is the analytical engine and reproducible research module behind **BILLANG** (where actual dorm bill splitting lives) that answers that question quantitatively.

Using synthetic dormitory consumption records paired with **official Meralco non-lifeline tariff benchmarks (January–November 2026)**, this project decomposes period-over-period electricity cost changes into transparent, actionable drivers—supporting energy-awareness education under **UN SDG Target 12.8** (*ensuring people everywhere have the relevant information and awareness for sustainable development and lifestyles in harmony with nature*).

---

## 📖 Table of Contents

1. [The Data Science Story](#-the-data-science-story)
2. [Key Results (Worked Example)](#-key-results-worked-example)
3. [Methodology & Algorithm](#-methodology--algorithm)
4. [Repository Structure & File Reference](#-repository-structure--file-reference)
5. [API Implementation & Data Contract](#-api-implementation--data-contract)
6. [Interactive Analysis & Visualizations](#-interactive-analysis--visualizations)
7. [Quickstart: Reproducing Everything Locally](#-quickstart-reproducing-everything-locally)
8. [Data Provenance, References & Caveats](#-data-provenance-references--caveats)
9. [Project Team & AI Disclosure](#-project-team--ai-disclosure)

---

## 🔍 The Data Science Story

### 1. The Problem: Raw Bill Comparisons Mislead Residents
Comparing two electricity bills at face value is mathematically noisy because total bill cost is driven by three moving parts simultaneously:
- **Daily consumption intensity** ($\text{kWh/day}$): Did residents actually use more power per day?
- **Tariff rate changes** ($\text{PHP/kWh}$): Did the distribution utility’s rate rise or fall?
- **Billing cycle length** ($\text{days}$): Did the meter-reading window simply cover more days than the previous cycle?

Without isolating these effects, a longer cycle compared against a shorter cycle looks like a behavioral spike even if daily habits barely changed.

### 2. The Insight: Standardize the Calendar, Decompose the Delta
To make electricity feedback fair and educational for dormitory tenants, BILLANG Data Science:
1. Computes exact cycle lengths directly from ISO-8601 billing dates.
2. Decomposes the total cost delta between two periods into **Daily Consumption**, **Rate Change**, and **Cycle Length** effects.
3. Normalizes both periods to a **30-day standardized window**, isolating the true behavioral and tariff signal from calendar noise.
4. Evaluates consumption against an optional **30-day target budget**.

---

## 📊 Key Results (Worked Example)

Using the reference payload in [`data/fixtures/two_periods.json`](data/fixtures/two_periods.json) (validated against [`data/fixtures/two_periods_expected.json`](data/fixtures/two_periods_expected.json)), the model explains a **PHP 604.44** estimated bill increase as follows:

| Cost Driver | Impact (PHP) | Share of Total Increase | Interpretation |
| :--- | :---: | :---: | :--- |
| **Cycle Length Effect** | **+316.29** | 52.3% | **Largest driver:** Over half of the raw jump came purely from a longer billing window rather than resident habits. |
| **Daily Consumption Effect** | **+223.53** | 37.0% | Residents genuinely consumed more kWh per day compared to the previous cycle. |
| **Rate Change Effect** | **+64.62** | 10.7% | Tariff movement contributed the smallest portion of the cost increase. |
| **Total Estimated Increase** | **+604.44** | **100.0%** | $\text{PHP } 223.53 + 64.62 + 316.29 = \text{PHP } 604.44$ |

### Apples-to-Apples View (30-Day Standardized Comparison)
When both periods are normalized to an equal **30-day** cycle—removing the PHP 316.29 calendar distortion—the underlying cost change drops from **PHP 604.44** to **PHP 288.15** ($\text{PHP } 223.53 + \text{PHP } 64.62$).

> **Takeaway for BILLANG users:** Reporting both the raw bill difference (**+PHP 604.44**) and the 30-day standardized difference (**+PHP 288.15**) prevents misplaced blame among roommates and directs attention toward controllable daily electricity habits.

---

## 🧮 Methodology & Algorithm

### Pipeline Flow

```text
ISO Dates + kWh + Rate Inputs  (Fixed-Point Decimal Strings, <= 24 sig. digits)
            │
            ▼
  Schema Validation & Exact ISO Day-Count Calculation  (src/models.py)
            │
            ├──► Single-Period Analysis (src/analytics.py)
            │      • Daily average kWh, total estimated cost, 30-day projection & budget check
            │
            └──► Two-Period Decomposition (src/analytics.py)
                   ├── Daily Consumption Effect   (Δ kWh/day)
                   ├── Rate Change Effect         (Δ PHP/kWh)
                   ├── Cycle Length Effect        (Δ Billing Days)
                   └── 30-Day Standardized Delta  (Consumption + Rate Effects)
            │
            ▼
  Deterministic Decimal-String JSON Response  (Python ↔ Dart Precision Safe)
```

### Key Engineering & Analytical Choices
- **Three-Way Cost Decomposition (`src/analytics.py`):** Partitions the total period-over-period cost difference ($\Delta C$) into mutually exclusive components ($\Delta C = \Delta C_{\text{consumption}} + \Delta C_{\text{rate}} + \Delta C_{\text{days}}$) alongside a 30-day standardized delta ($\Delta C_{\text{consumption}} + \Delta C_{\text{rate}}$).
- **Cross-Platform Fixed-Point Precision (`src/models.py`, `src/analytics.py`):** All numeric inputs and outputs are validated and serialized as **plain, nonnegative fixed-point decimal strings** (up to **24 significant digits**) rather than binary floating-point numbers, preserving exact numerical parity between the **Python** analytics service and the **Dart** frontend in BILLANG.
- **Comparable Rate Basis Enforcement:** For two-period comparisons, callers must provide the same stable rate basis and reference across both periods so cost drivers remain apples-to-apples.

---

## 🗂️ Repository Structure & File Reference

```text
billang-data-science/
├── .gitignore                          # Git ignore rules (virtual environments, caches, generated outputs)
├── README.md                           # Project documentation, methodology, API reference & worked results
├── requirements.txt                    # Pinned Python dependencies (tested with Python 3.12)
├── billang_analysis.ipynb              # Jupyter notebook: tariff & consumption analysis + 4 PNG exports
├── meralco_published_bills.csv         # Official Meralco non-lifeline bills across listed kWh tiers (Jan–Nov 2026)
│
├── data/                               # Reference tariff data, provenance logs & deterministic fixtures
│   ├── meralco_200kwh_2026.csv         # 11-month 200-kWh non-lifeline Meralco benchmark dataset (Jan–Nov 2026)
│   ├── sources.md                      # Source PDF references, data provenance & synthetic input notes
│   └── fixtures/
│       ├── two_periods.json            # Reference two-period input payload
│       └── two_periods_expected.json   # Expected deterministic API response (PHP 604.44 breakdown)
│
├── src/                                # Production FastAPI service & decimal analytics engine
│   ├── __init__.py                     # Package marker for `src`
│   ├── main.py                         # FastAPI app (`src.main:app`) and HTTP route handlers
│   ├── models.py                       # Request/response schemas and decimal/date validation rules
│   ├── analytics.py                    # Electricity consumption calculations, decomposition & 30-day normalization
│   └── rates.py                        # Loader for `data/meralco_200kwh_2026.csv` and snapshot metadata
│
├── tests/                              # Automated offline test suite (`pytest -q`)
│   ├── test_analytics.py               # Unit tests covering electricity calculations and tariff data
│   └── test_api.py                     # Integration tests verifying API responses and fixture parity
│
└── report_figures/                     # Generated at runtime by `billang_analysis.ipynb` (4 PNG figures)
```

### File-by-File Inventory

| Path | Component | Responsibility |
| :--- | :--- | :--- |
| `src/main.py` | API Entrypoint | Defines the FastAPI application (`src.main:app`) and exposes `/api/v1/health`, `/api/v1/ds/rates`, and `/api/v1/ds/analyze-consumption`. |
| `src/models.py` | Validation & Schemas | Enforces ISO-8601 dates, positive rates, and plain nonnegative decimal strings (up to 24 significant digits). |
| `src/analytics.py` | Analytics Engine | Computes daily consumption metrics, three-way bill change decomposition, 30-day standardization, and budget comparisons. |
| `src/rates.py` | Tariff Loader | Loads the 11 historical 200-kWh non-lifeline Meralco benchmark rates (`data/meralco_200kwh_2026.csv`) and snapshot metadata. |
| `src/__init__.py` | Package Marker | Enables module imports via `src.*`. |
| `tests/test_analytics.py` | Unit Tests | Verifies electricity calculation accuracy, edge cases, and tariff dataset integrity. |
| `tests/test_api.py` | API Tests | Verifies endpoint status codes, schema validation, and deterministic parity with `data/fixtures/two_periods_expected.json`. |
| `data/meralco_200kwh_2026.csv` | API Tariff Dataset | 200-kWh non-lifeline Meralco benchmark rates from January through November 2026. |
| `meralco_published_bills.csv` | Notebook Dataset | Official Meralco non-lifeline published bills across all listed consumption levels (Jan–Nov 2026). |
| `data/sources.md` | Provenance Log | Documents official Meralco source PDFs and synthetic dormitory input assumptions. |
| `data/fixtures/two_periods.json` | Test Fixture (Input) | Sample two-period payload for offline API testing and demonstration. |
| `data/fixtures/two_periods_expected.json` | Test Fixture (Expected) | Ground-truth output validating the `PHP 604.44` (`223.53 + 64.62 + 316.29`) decomposition. |
| `billang_analysis.ipynb` | Research Notebook | Explores `meralco_published_bills.csv` across consumption tiers and generates 4 PNG visualizations. |
| `report_figures/` | Generated Output | Stores the 4 PNG charts saved when running all cells of `billang_analysis.ipynb`. |
| `requirements.txt` | Dependencies | Pinned Python package requirements (tested on Python 3.12). |

---

## 🔌 API Implementation & Data Contract

The service runs via **FastAPI / Uvicorn** with interactive OpenAPI/Swagger documentation available at `http://127.0.0.1:8000/docs` while running.

### Endpoints

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Service readiness check and active dataset snapshot ID |
| `GET` | `/api/v1/ds/rates` | Returns the 11 historical 200-kWh non-lifeline Meralco benchmark rates (Jan–Nov 2026) and source PDF references |
| `POST` | `/api/v1/ds/analyze-consumption` | Analyzes one or two complete billing periods with an optional 30-day budget |

### Request Validation Rules
- **Numeric Format:** Decimal inputs must be **plain, nonnegative decimal strings** with up to **24 significant digits** (no scientific notation).
- **Rates:** Must be strictly positive (`> 0`).
- **Cycle Lengths:** Billing period day counts are derived directly from **ISO-8601 dates**.
- **Rate Consistency:** Use the same stable rate basis and reference across both periods in two-period comparisons.

### Sample API Calls

**Unix / macOS (`bash` / `zsh`):**
```bash
curl -fsS http://127.0.0.1:8000/api/v1/health
curl -fsS http://127.0.0.1:8000/api/v1/ds/rates
curl -fsS -H 'Content-Type: application/json' \
  --data-binary @data/fixtures/two_periods.json \
  http://127.0.0.1:8000/api/v1/ds/analyze-consumption
```

**Windows (PowerShell):**  
Use `curl.exe` explicitly (rather than PowerShell's `curl` alias for `Invoke-WebRequest`):
```powershell
curl.exe -fsS http://127.0.0.1:8000/api/v1/health
curl.exe -fsS http://127.0.0.1:8000/api/v1/ds/rates
curl.exe -fsS -H "Content-Type: application/json" `
  --data-binary "@data/fixtures/two_periods.json" `
  http://127.0.0.1:8000/api/v1/ds/analyze-consumption
```

Compare your response with [`data/fixtures/two_periods_expected.json`](data/fixtures/two_periods_expected.json).

---

## 📈 Interactive Analysis & Visualizations

[`billang_analysis.ipynb`](billang_analysis.ipynb) complements the API’s 200-kWh benchmark by analyzing **published Meralco non-lifeline bills at every listed consumption level from January through November 2026** in [`meralco_published_bills.csv`](meralco_published_bills.csv).

Executing all cells in the notebook:
1. Processes the full multi-tier tariff and bill dataset alongside synthetic dormitory consumption scenarios.
2. Displays **four analytical figures** inline.
3. Exports all **four PNG charts** into `report_figures/`.

---

## 🚀 Quickstart: Reproducing Everything Locally

Tested with **Python 3.12**. Once dependencies are installed, all tests, API calls, and notebook analyses run completely offline using local data files.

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
*(Or invoke `.\.venv\Scripts\python.exe` directly for each command.)*

### 2. Start the Analytics API
```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```
Open `http://127.0.0.1:8000/docs` in your browser to explore and test endpoints interactively.

### 3. Run the Jupyter Notebook
```bash
python -m pip install jupyterlab
jupyter lab billang_analysis.ipynb
```
In JupyterLab, choose **Run All Cells** to regenerate the 4 PNG charts in `report_figures/`.

---

## 📚 Data Provenance, References & Caveats

- **Tariff Provenance:** Full source citations and official Meralco benchmark PDF links (January–November 2026) are documented in [`data/sources.md`](data/sources.md).
- **API vs. Notebook Data Scope:**
  - `data/meralco_200kwh_2026.csv` (served via `/api/v1/ds/rates`) tracks the **200-kWh non-lifeline Meralco benchmark** across 11 months (Jan–Nov 2026).
  - `meralco_published_bills.csv` (explored in `billang_analysis.ipynb`) captures published non-lifeline bills across **every listed consumption tier** for the same 11-month period.
- **Synthetic Dorm Inputs & Billing Caveat:** Dormitory consumption examples are synthetic for educational demonstration. Actual utility invoices can vary by billing terms, customer classifications, taxes, fixed charges, and subsidies. Actual dormitory bill splitting remains implemented in **BILLANG**.
- **SDG Alignment:** Supports **UN Sustainable Development Goal Target 12.8** on public awareness and information for sustainable consumption and lifestyles.

---

## 👥 Project Team & AI Disclosure

### Group Members
- **Aguzar, Joel Lazernie**
- **Dimayuga, Kristal Clarisse**
- **Perez, Brian Kristofer**
- **Saludo, Noel Zyrence**

### AI Assistance Disclosure
ChatGPT assisted with the notebook, analytics, API, fixture tests, and documentation.
