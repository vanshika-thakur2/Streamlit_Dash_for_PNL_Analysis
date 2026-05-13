# Kittchen PNL Dashboard

## Setup

### Python Version
Python 3.11+

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run the dashboard
```bash
streamlit run app.py
```

---

## Package Versions
| Package | Version |
|---------|---------|
| streamlit | 1.35.0 |
| plotly | 5.22.0 |
| pandas | 2.2.2 |
| openpyxl | 3.1.2 |
| numpy | 1.26.4 |

---

## Dashboard Structure

### Dashboard 1 – Kitchen Level PNL
Filters: Month, City, Zone, Status, Revenue Cohort, CM Cohort, EBITDA Category, EBITDA Cohort, and range sliders for Revenue / CM / EBITDA

Visuals:
- KPI summary row (Revenue, GM, EBITDA, Stores, Orders)
- Monthly revenue & margin trend (grouped bar)
- Revenue by City (horizontal bar)
- GM% Heatmap: City × Month
- Margin % by Revenue Cohort
- EBITDA category & cohort donut charts
- Top 10 stores by revenue
- Detailed filterable data table

### Dashboard 2 – Variance PNL
Top-level filter: Variance bucket checkboxes (0–0.25%, 0.25–0.5%, 0.5–0.75%, 0.75–1%, >1%)

Sub-dashboard 1 – Avg Variance %:
- Bar chart: avg variance % per revenue cohort
- Pie: record share by cohort
- Line: monthly variance trend by cohort
- Heatmap: City × Revenue Cohort

Sub-dashboard 2 – Store Count:
- Pivot table: Revenue Range × Month with store counts
- Stacked bar: store count by revenue range over time
- Grouped bar: store count by variance bucket per month

---

## Data Notes
- GROSS MARGIN is used as Contribution Margin (CM)
- KITCHEN EBITDA is the EBITDA column
- VARIANCE = food material wastage (absolute ₹)
- VARIANCE % = VARIANCE / NET REVENUE × 100
