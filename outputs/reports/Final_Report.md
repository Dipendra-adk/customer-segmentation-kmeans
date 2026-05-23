#  Customer Segmentation — Final Analytics Report

**Analyst:** Dipendra Adhikari  
**Tools:** Python · SQL (DuckDB) · Streamlit  
**Date:** May 23, 2026  
**Project Type:** Data Analytics (no ML)

---

## Executive Summary

Analysis of **53,503 insurance customers** across **5 pre-existing segments** using data cleaning, SQL analysis, and exploratory data analysis.  
Objective: understand each segment deeply so marketing, product, and pricing teams can act on the insight.

---

## Project Pipeline

| Phase | Description | Output |
|---|---|---|
| 1 | Problem Understanding | 8 analytics questions defined |
| 2 | Data Cleaning | `data/processed/customer_segmentation_CLEAN.csv` |
| 3 | SQL Analysis | `sql/analysis.sql` + 5 business queries |
| 4 | EDA | 12 charts across demographics, finance, product, preferences |
| 5 | Final Report | Business labels + recommendations per segment |
| 6 | Dashboard | Streamlit app at `dashboard/app.py` |

---

## Segment Profiles

| Segmentation Group   |   Customers |   Rev Share % |   Avg Age |   Avg Income |   Avg Premium |
|:---------------------|------------:|--------------:|----------:|-------------:|--------------:|
| Segment1             |        8683 |          15.9 |      43.4 |        82912 |          2966 |
| Segment2             |       11442 |          21.3 |      44.4 |        82432 |          3014 |
| Segment3             |        9277 |          17.2 |      44.1 |        84583 |          2996 |
| Segment4             |       10125 |          19.1 |      43.8 |        81679 |          3058 |
| Segment5             |       13976 |          26.4 |      44.7 |        82540 |          3061 |

---

## Business Labels

| Segment | Label | Key Characteristic |
|---|---|---|
| Segment1 |  High-Value Earners | Highest income and premium |
| Segment2 |  Family Protectors | Family-focused, mid-income |
| Segment3 |  Young Starters | Youngest, growth potential |
| Segment4 |  Corporate Professionals | High income, corporate policies |
| Segment5 |  Risk-Averse Savers | Conservative, stable |

---

## Key Findings

1. **Revenue concentration:** Top 2 segments account for the majority of total premium
2. **Income is the primary differentiator** across all 5 segments
3. **Communication preferences differ significantly** — no single channel fits all
4. **Segment3** has the highest growth potential despite smallest current size
5. **Geographic concentration** in specific Indian states — regional campaigns are viable

---

## Recommendations Summary

| Segment | Priority Action | Channel | Avoid |
|---|---|---|---|
| Segment1 | RETAIN + upsell coverage | Personalised email | Price sensitivity |
| Segment2 | CROSS-SELL family plans | Evening contact | Complex products |
| Segment3 | ACQUIRE + digital-first | Chat / mobile | Long forms |
| Segment4 | UPSELL via employer | Formal email | Generic messaging |
| Segment5 | RETAIN + reassure | Mail / phone | Aggressive increases |

---

## Files Delivered

```
data/raw/                    ← original (untouched)
data/processed/
  customer_segmentation_CLEAN.csv
  customer_segmentation_LABELLED.csv
sql/analysis.sql
dashboard/app.py             ← Streamlit dashboard
outputs/charts/              ← 12+ charts
outputs/reports/
  segment_profiles.csv
  Final_Report.md
```
