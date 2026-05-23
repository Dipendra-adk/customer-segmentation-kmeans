#  Customer Segmentation Analysis
### Insurance Customer Analytics · Python · SQL · Streamlit

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![SQL](https://img.shields.io/badge/SQL-DuckDB-orange?logo=duckdb)
![Dashboard](https://img.shields.io/badge/Dashboard-Streamlit-red?logo=streamlit)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

---

##  Problem Statement

An insurance company has pre-segmented **53,503 customers** into 5 groups.  
The business needs to understand **who is in each segment** so that marketing, product, and pricing teams can take targeted action — rather than treating all customers the same.

> **Project type:** Pure data analytics (no machine learning).  
> The segments already exist — our job is to understand and explain them.

---

##  Business Questions Answered

| # | Question | Phase |
|---|---|---|
| Q1 | Which segment generates the most revenue? | SQL |
| Q2 | What income bracket dominates each segment? | SQL |
| Q3 | Which Indian states have the most customers? | SQL |
| Q4 | How have purchases grown year-over-year? | SQL |
| Q5 | What is the premium spread per segment? | SQL |
| Q6 | What are the demographic profiles per segment? | EDA |
| Q7 | What communication channel does each segment prefer? | EDA |
| Q8 | What specific action should the business take per segment? | Report |

---

##  Project Structure

```
Customer-Segmentation-Analysis/
│
├── data/
│   ├── raw/                                  ← original CSV (never modified)
│   │   └── customer_segmentation_data.csv
│   └── processed/
│       ├── customer_segmentation_CLEAN.csv   ← output of Phase 2
│       └── customer_segmentation_LABELLED.csv← output of Phase 5
│
├── notebooks/
│   ├── Problem_Understanding.ipynb           ← Phase 1
│   ├── Data_Cleaning.ipynb                   ← Phase 2
│   ├── SQL_Analysis.ipynb                    ← Phase 3
│   ├── EDA.ipynb                             ← Phase 4
│   └── Final_report.ipynb                    ← Phase 5
│
├── sql/
│   └── analysis.sql                          ← 5 business queries
│
├── dashboard/
│   └── app.py                                ← Streamlit dashboard
│
├── outputs/
│   ├── charts/                               ← all saved charts
│   └── reports/
│       ├── segment_profiles.csv
│       └── Final_Report.md
│
├── requirements.txt
└── README.md
```

---

##  Analytics Pipeline

```
Phase 1  →  Phase 2  →  Phase 3  →  Phase 4  →  Phase 5  →  Dashboard
Problem     Cleaning     SQL          EDA          Report      Streamlit
Setup       & QC         Analysis     Charts       + Labels    App
```

| Phase | Notebook | Key Output |
|---|---|---|
| 1 — Problem Understanding | `Problem_Understanding.ipynb` | 8 business questions, data dictionary |
| 2 — Data Cleaning | `Data_Cleaning.ipynb` | `data/processed/CLEAN.csv` |
| 3 — SQL Analysis | `SQL_Analysis.ipynb` | `sql/analysis.sql` + 5 result tables |
| 4 — EDA | `EDA.ipynb` | 12 charts in `outputs/charts/` |
| 5 — Final Report | `Final_report.ipynb` | Business labels + `Final_Report.md` |
| 6 — Dashboard | `dashboard/app.py` | Interactive Streamlit app |

---

##  Dataset

| Property | Value |
|---|---|
| Source | Insurance customer database |
| Rows | 53,503 customers |
| Columns | 20 features |
| Date Range | January 2018 – December 2023 |
| Target Column | `Segmentation Group` (Segment1–Segment5) |

**Key columns:** Age · Gender · Marital Status · Education Level · Geographic Information · Occupation · Income Level · Purchase History · Coverage Amount · Premium Amount · Policy Type · Preferred Communication Channel · Preferred Language

---

##  Segment Summary

| Segment | Business Label | Customers | Revenue Share | Priority Action |
|---|---|---|---|---|
| Segment1 |  High-Value Earners | 8,683 | ~20% | RETAIN |
| Segment2 |  Family Protectors | 11,442 | ~21% | CROSS-SELL |
| Segment3 |  Young Starters | 9,277 | ~17% | ACQUIRE & GROW |
| Segment4 |  Corporate Professionals | 10,125 | ~19% | UPSELL |
| Segment5 |  Risk-Averse Savers | 13,976 | ~26% | RETAIN & REASSURE |

---

##  How to Run

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/Customer-Segmentation-Analysis-using-SQL-python.git
cd Customer-Segmentation-Analysis-using-SQL-python
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run notebooks in order
Open Jupyter and run in this sequence:
```
1. Problem_Understanding.ipynb
2. Data_Cleaning.ipynb
3. SQL_Analysis.ipynb
4. EDA.ipynb
5. Final_report.ipynb
```

>  **Important:** Each notebook starts with `os.chdir(PROJECT_ROOT)`.  
> Update `PROJECT_ROOT` in Cell 0 to match your local machine path before running.

### 5. Launch the dashboard
```bash
# Always run from the project root folder
streamlit run dashboard/app.py
```
Opens at: `http://localhost:8501`

---

##  Requirements

```
pandas>=2.0
numpy>=1.24
matplotlib>=3.7
seaborn>=0.12
scikit-learn>=1.3
duckdb>=0.9
streamlit>=1.30
scipy>=1.11
```

Install all at once:
```bash
pip install -r requirements.txt
```

---

##  SQL Queries (`sql/analysis.sql`)

| Query | Business Question | SQL Technique |
|---|---|---|
| Q1 | Revenue & size per segment | `GROUP BY` + `SUM` + window `OVER()` |
| Q2 | Income bracket breakdown | `CASE WHEN` + `PARTITION BY` |
| Q3 | Top 15 regions | `GROUP BY` + `LIMIT` |
| Q4 | YoY purchase trend | `EXTRACT(YEAR)` + `GROUP BY` |
| Q5 | Premium spread | `PERCENTILE_CONT` + `MIN/MAX` |

---

##  Key Findings

1. **Income is the primary differentiator** — it varies significantly across all 5 segments
2. **No single communication channel fits all** — preferences differ per segment
3. **Segment5 is the largest** (13,976 customers) but most price-sensitive
4. **Segment3 has highest growth potential** despite being 3rd smallest
5. **Geographic concentration** in specific Indian states enables regional campaigns

---

##  Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.12 | Core analysis language |
| Pandas | Data manipulation |
| Matplotlib / Seaborn | Static charts |
| DuckDB | In-memory SQL on DataFrames |
| Streamlit | Interactive dashboard |
| Scikit-learn | MinMaxScaler for normalisation |
| Scipy | Kruskal-Wallis statistical tests |

---
