# Ops Analytics Dashboard

An interactive analytics dashboard for detecting anomalies in transactional or event-style data.  
Designed to showcase data analysis, software engineering, and product thinking.

---

## Overview

This project simulates a real-world analytics workflow:
1. Generate or load transactional data
2. Run anomaly detection rules
3. Explore results in an interactive dashboard
4. Export findings for reporting or further analysis

The goal is to demonstrate how data, logic, and UI come together in a practical tool.

---

## Features

### Anomaly Detection
- Duplicate records (key-based detection)
- Extreme values (configurable threshold)
- Off-hours activity detection
- Entity concentration risk (one entity dominates volume)

### Dashboard
- Key metrics (transaction count, anomaly rate, severity levels)
- Filterable and searchable table of anomalies
- Interactive charts for distribution and concentration
- CSV export of filtered results

### Engineering
- Modular Python codebase
- In-memory SQL analytics using DuckDB
- Unit tests with `pytest`
- Continuous Integration via GitHub Actions

---

## Tech Stack

- **Python 3.11**
- **Streamlit** – interactive web UI
- **pandas** – data manipulation
- **DuckDB** – in-memory SQL analytics
- **matplotlib** – visualizations
- **pytest** – testing
- **GitHub Actions** – CI

---

## Project Structure

```text
ops-analytics-dashboard/
├── app.py                  # Streamlit application
├── requirements.txt        # Python dependencies
├── README.md
├── .gitignore
├── src/
│   ├── data.py             # Data generation & injection
│   ├── detectors.py        # Anomaly detection rules
│   └── metrics.py          # KPI calculations
├── tests/
│   └── test_detectors.py   # Unit tests
└── .github/
    └── workflows/
        └── ci.yml          # GitHub Actions CI
```

---

## Run Locally (Windows)

### 1) Create and activate a virtual environment
```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 2) Install dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3) Run the application
```powershell
python -m streamlit run app.py
```

### 4) Open in your browser
```text
http://localhost:8501
```

---

## Run Tests

```powershell
pytest
```

---

## Roadmap
- Add CSV file upload
- Implement Benford’s Law analysis
- Add role-based filters
- Generate a PDF summary report
- Deploy public demo

---

## License
MIT
