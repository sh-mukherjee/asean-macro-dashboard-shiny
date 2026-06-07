# ASEAN Macroeconomic Analytics Radar

An interactive dashboard built with Python Shiny for exploring macroeconomic trends across the 11 ASEAN member states. The app pulls live data from the [Global Macro Data](https://pypi.org/project/global-macro-data/) package and renders multi-tab visualisations covering consumption, sovereign risk, FX dynamics, and inflation.

---

## Features

The dashboard is organised into four analytical tabs, all sharing a global country selector and year-range slider:

| Tab | Focus | Key Charts |
|-----|-------|------------|
| **Market Opportunity Radar** | Consumer spending & growth | Animated bubble scatter; private vs. government consumption share |
| **Sovereign Risk & Fiscal Health** | Debt & deficit dynamics | Twin-deficits quadrant map; fiscal scissors with debt overlay |
| **Yield & FX Transmission** | Interest rates & exchange rates | Carry-trade risk/reward model; REER vs. nominal FX divergence |
| **Cost of Capital & Inflation** | Asset prices & monetary policy | HPI/CPI asset bubble tracker; sovereign yield curve cross-section |

---

## Project Structure

```
.
├── app.py           # Main Shiny application (UI + server)
├── requirements.txt # Python dependencies
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- `pip`

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# 2. (Recommended) Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate      # macOS/Linux
.venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

### Running the App

```bash
shiny run app.py
```

Then open your browser at `http://127.0.0.1:8000`.

---

## Data Source

Economic data is sourced via the [`global-macro-data`](https://pypi.org/project/global-macro-data/) Python package, which aggregates World Bank, IMF, and other public datasets. Data coverage begins from 1970; the app defaults to displaying 1995 onwards.

**Countries covered (ASEAN-11):** Brunei, Cambodia, Indonesia, Laos, Malaysia, Myanmar, Philippines, Singapore, Thailand, Timor-Leste, Vietnam.

Key variables used include:

- `rGDP_pc_USD` — Real GDP per capita (USD)
- `hcons_GDP` / `gcons_GDP` — Household & government consumption (% of GDP)
- `govdebt_GDP`, `govdef_GDP`, `govrev_GDP`, `govexp_GDP` — Fiscal indicators
- `CA_GDP` — Current account balance (% of GDP)
- `USDfx`, `REER` — Nominal and real effective exchange rates
- `cbrate`, `strate`, `ltrate` — Policy, short-term, and long-term interest rates
- `infl`, `CPI`, `HPI` — Inflation, consumer, and house price indices

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `shiny` | Web application framework |
| `shinyswatch` | Bootstrap themes for Shiny (Flatly theme) |
| `global-macro-data` | Macroeconomic data retrieval |
| `pandas` | Data wrangling |
| `numpy` | Numerical operations |
| `plotly` | Interactive charts |

---

## License

This project is released under the [MIT License](LICENSE).
