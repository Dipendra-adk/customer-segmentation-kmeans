# Customer Segmentation — Final Analytics Report

**Tools:** Python · SQL (DuckDB) · Streamlit
**Date:** June 01, 2026
**Project Type:** Data Analytics 

---

## Executive Summary

Analysis of **53,503 insurance customers** across **5 pre-existing segments**
using data cleaning, SQL analysis, and exploratory data analysis.

**Critical finding:** All 5 segments are statistically nearly identical on every
measured feature (income CV=1.3%, premium CV=1.4%, all Cramér's V < 0.04).
Revenue differences are driven by **customer count**, not behaviour or income.

---

## Project Pipeline

| Phase | Description | Output |
|---|---|---|
| 1 | Problem Understanding | 8 analytics questions defined |
| 2 | Data Cleaning | `data/processed/CLEAN.csv` |
| 3 | SQL Analysis | `sql/analysis.sql` + 5 business queries |
| 4 | EDA | 12 charts across demographics, finance, product, preferences |
| 5 | Final Report | Data-verified labels + recommendations |
| 6 | Dashboard | Streamlit app at `dashboard/app.py` |

---

## Dataset Overview

| Property | Value |
|---|---|
| Total customers | 53,503 |
| Segments | 5 (Segment1–Segment5) |
| Features | 20 |
| Date range | 2018-01-01 → 2023-12-28 |
| Avg premium | ₹3,024 |
| Avg income | ₹82,768 |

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

## Business Labels (Data-Verified)

Labels are based on **relative income and premium ranks** — NOT absolute differences.
All segments differ by less than 2% on every feature.

| Segment | Label | Income Rank | Premium Rank |
|---|---|---|---|
| Segment1 | High Earner · Low Spender | 4/5 | 1/5 |
| Segment2 | Mid-Range Customers | 2/5 | 3/5 |
| Segment3 | Highest Income Segment | 5/5 | 2/5 |
| Segment4 | Budget-Conscious | 1/5 | 4/5 |
| Segment5 | Highest Premium Payers | 3/5 | 5/5 |

---

## Key Findings (All Verified Against Source Data)

1. **Revenue is volume-driven:** Segment5 earns 26.4% of revenue
   because it has 13,976 customers — NOT because it pays more.
   Avg premium range across all segments: ₹2,966–₹3,061 (₹95 difference).

2. **Highest income ≠ highest premium:** Segment3 has the highest avg income
   (₹84,583) but does NOT pay the highest premium.
   Income and premium are uncorrelated (Pearson r ≈ 0.002).

3. **No feature differentiates segments:**
   All Cramér's V values < 0.04. All numeric CVs < 2%.
   Segments cannot be targeted by demographics, preferences, or financial profile.

4. **Preferences are uniform:** All 5 segments share the same top communication
   channel (In-Person Meeting), language (German),
   and policy type (Group).

5. **No time trend:** Purchase counts are flat 2018–2023 across all segments.
   No growth or decline detected.

---

## Recommendations Summary

| Segment | Business Label | Priority Action |
|---|---|---|
| Segment1 | High Earner · Low Spender | UPSELL PREMIUM |
| Segment2 | Mid-Range Customers | CROSS-SELL |
| Segment3 | Highest Income Segment | CONVERT TO HIGHER PREMIUM |
| Segment4 | Budget-Conscious | PROTECT — CHURN RISK |
| Segment5 | Highest Premium Payers | MAXIMISE RETENTION |

 **Note:** Do NOT target segments by communication channel, language, or
contact time — these are identical across all 5 segments.

---

## Files Delivered

```
data/raw/                         ← original (untouched)
data/processed/
  customer_segmentation_CLEAN.csv
  customer_segmentation_LABELLED.csv
sql/analysis.sql
dashboard/app.py                  ← Streamlit dashboard
outputs/charts/                   ← 12+ charts
outputs/reports/
  segment_profiles.csv
  Final_Report.md
```
