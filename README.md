# UK Road Accidents — Interactive Dashboard

Interactive Streamlit dashboard analyzing UK road accident patterns, monthly trends, and geographic hotspots. Originally developed as a final project for the **Data Visualization** course, and later modernized with a responsive layout, dynamic KPI cards, and global filtering.

## Features
- **Global Sidebar Filters:** Filter by number of vehicles involved, year range, and accident severity—updating all KPIs and charts in real time.
- **Dynamic KPI Cards:** Displays filtered incident count, total casualties, average vehicles per incident, and dataset feature count.
- **Interactive Tabs:**
  - **Ringkasan & Data:** Project overview, methodology notes, interactive data table, and filtered CSV download.
  - **Analisis Kategori & Kendaraan:** Bar charts and histograms (Matplotlib & Seaborn) for severity, weather, road surface conditions, and vehicle distribution.
  - **Tren Bulanan:** Interactive chronological line chart built with Bokeh and `streamlit-bokeh`.
  - **Peta Sebaran:** Interactive coordinate scatter map of UK accident locations with hover tooltips and adjustable sample size.

## Tech Stack
- **Framework:** Streamlit
- **Data Processing:** Pandas, PyArrow (`.feather` format)
- **Visualization:** Matplotlib, Seaborn, Bokeh (`streamlit-bokeh`)

## Dataset
- **Source:** [Kaggle – Road Accident United Kingdom (UK) Dataset](https://www.kaggle.com/datasets/devansodariya/road-accident-united-kingdom-uk-dataset)
- The full source dataset covers 2000–2018 (~1.8M records). This repository includes the sample file `road_accidents.feather` used by the dashboard.

## Run Locally
```bash
git clone [https://github.com/mikardyy/uk-road-accidents-dashboard.git](https://github.com/mikardyy/uk-road-accidents-dashboard.git)
cd uk-road-accidents-dashboard
pip install -r requirements.txt
streamlit run infografis-uas.py