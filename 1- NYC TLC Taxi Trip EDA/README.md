# NYC TLC Taxi Trip Data — Large-Scale Data Cleaning & EDA

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458.svg)](https://pandas.pydata.org/)
[![PyArrow](https://img.shields.io/badge/PyArrow-Parquet%20Processing-orange.svg)](https://arrow.apache.org/docs/python/)
[![Seaborn](https://img.shields.io/badge/Seaborn-Visualization-4c72b0.svg)](https://seaborn.pydata.org/)

**Notebook:** [nyc_taxi_data_cleaning_eda.ipynb](https://github.com/chooladevapiyasiri/Data_Analytics_EDA_Portfolio/blob/main/1-%20NYC%20TLC%20Taxi%20Trip%20EDA/nyc_taxi_data_cleaning_eda.ipynb)  
**Dataset:** NYC Taxi & Limousine Commission (TLC) Yellow Taxi Trip Record Data (Jan–Jun 2026)  
**Data Source:** [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

---

## 📌 Business Context & Problem Statement

Urban mobility services depend on high-volume transactional trip data to understand travel patterns, optimize fleet allocation, forecast demand, and support pricing decisions. However, raw taxi trip feeds contain substantial data quality anomalies—including negative fares (refunds/voids), implausible trip distances, zero-second or multi-day durations, and missing passenger counts—that distort analytics and degrade machine learning models.

This project processes **~22.84 million raw Yellow Taxi trip records** across the first six months of 2026 (`yellow_tripdata_2026-01.parquet` through `2026-06.parquet`). It demonstrates a scalable data engineering and Exploratory Data Analysis (EDA) pipeline designed to handle multi-gigabyte columnar data efficiently, enforce auditable domain-driven cleaning rules, and uncover actionable insights into urban demand, tipping behavior, and traffic speeds.

---

## 🎯 Project Objectives

1. **Memory-Efficient Ingestion:** Load multi-file Parquet datasets (~22.8M rows) using `pyarrow` column pruning and explicit numeric downcasting (`float32`/`int32`) to keep memory footprint manageable (~1.4–1.5 GB in RAM).
2. **Auditable Data Cleaning Pipeline:** Enforce strict rules across completeness, logical timeframe consistency, domain-based duration bounds, fare/distance caps, and passenger count validity.
3. **Feature Engineering:** Derive operational metrics including `trip_duration_min`, `avg_speed_mph`, `tip_pct`, and temporal indicators (`pickup_hour`, `pickup_dow`, `pickup_month`, `is_weekend`).
4. **Multi-Stage Exploratory Data Analysis:** Conduct univariate, bivariate, and multivariate analysis across temporal, spatial (TLC Taxi Zones), and financial dimensions.
5. **Downstream Readiness:** Export a clean, analysis-ready dataset (`21,547,276` validated trips) for BI dashboards and predictive modeling.

---

## 🛠️ Tech Stack & Tools

* **Language:** Python 3
* **Data Manipulation & Columnar I/O:** `pandas`, `numpy`, `pyarrow.parquet`
* **Visualization:** `matplotlib`, `seaborn`
* **Environment:** Jupyter Notebook

---

## 📂 Repository Structure

```text
1- NYC TLC Taxi Trip EDA/
├── data/
│   ├── raw/                  # Monthly 2026 TLC Yellow Taxi .parquet files
│   ├── processed/            # Cleaned & feature-engineered output dataset
│   └── taxi_zone_lookup.csv  # NYC TLC LocationID to Borough/Zone mapping
├── images/                   # Exported EDA charts referenced in this README
├── nyc_taxi_data_cleaning_eda.ipynb
└── README.md
```

---

## 🧹 Data Cleaning & Preprocessing Pipeline

Starting from **22,836,530 raw records** across 15 pruned columns, the pipeline systematically eliminated **1,289,254 invalid/anomalous records (5.65%)**, leaving **21,547,276 clean trips**:

| Step | Cleaning Rule / Check | Records Removed | Remaining Rows | Rationale |
| :--- | :--- | :---: | :---: | :--- |
| **0. Raw Ingestion** | Column pruning (15/20 cols) + `float32`/`int32` downcasting | — | 22,836,530 | Reduces RAM footprint to ~1.55 GB |
| **1. Deduplication** | Exact duplicate row check (`drop_duplicates()`) | 0 (0.00%) | 22,836,530 | Confirmed no exact duplicate entries |
| **2. Timestamps** | Drop unparsable timestamps & `dropoff <= pickup` | 286,182 | 22,550,348 | Enforces chronological trip validity |
| **3. Trip Duration** | Keep trips within domain bounds (`1 to 240 min`) | 240,489 | 22,309,859 | Removes meter errors/cancellations (<1 min) & multi-day errors (>4 hrs) |
| **4. Fare & Distance** | Require `fare_amount > 0`, `total_amount > 0`, `trip_distance > 0` | 661,064 | 21,648,795 | Filters refunds, voided trips, and zero-distance records |
| **5. Extreme Caps** | Cap at 99.9th percentile (`fare <= $138.44`, `distance <= 30.2 mi`) | 29,838 | 21,618,957 | Removes extreme right-skew anomalies (e.g., 328,522 mi outliers) |
| **6. Passenger Count** | Retain `1–6` passengers + preserve `NaN` with indicator flag | 71,681 | **21,547,276** | Drops `0` or `>6` pax; avoids imputing ~24.6% missing values to prevent bias |
| **7. Standardization** | Map `payment_type` and `RatecodeID` codes to readable labels | — | **21,547,276** | Converts integer IDs to descriptive categories (`Credit card`, `JFK`, etc.) |

---

## 📊 Key Exploratory Data Analysis & Visualizations

> **Note on Images:** Export the plots generated in **Section 6 (Exploratory Data Analysis)** of `nyc_taxi_data_cleaning_eda.ipynb` into an `images/` folder in your repository so they render automatically below.

### 1. Univariate Distributions (Trip Distance, Duration, Fare & Speed)
* **Source in Notebook:** `Section 6.1 — Univariate Distributions` (Cell 23)
* **Visuals:** 4-panel distribution grid covering Trip Distance (miles), Trip Duration (minutes), Fare Amount ($), and Average Trip Speed (mph).

![Univariate Distributions](Images/1.png)

* **Key Observations:**
  * **Short-Haul Dominance:** Trip distance is heavily right-skewed with a median of **1.90 miles** (IQR: `1.01 – 3.72 mi`), while median trip duration is **14.07 minutes** (mean: `17.80 min`).
  * **Fare Structure:** Base fares cluster around a median of **$15.60** (mean: `$21.31`), with secondary peaks corresponding to flat-rate airport trips (such as JFK).
  * **Urban Congestion:** Average trip speed centers at a median of **9.16 mph** (mean: `10.69 mph`), reflecting dense Manhattan traffic conditions.

---

### 2. Temporal Demand Patterns (Hourly, Day-of-Week & Seasonality)
* **Source in Notebook:** `Section 6.2 — Temporal & Seasonality Analysis` (following Section 6.1)
* **Visuals:** Hourly trip volume curves (Weekday vs. Weekend), Day-of-Week demand bar charts, and Monthly volume trends (Jan–Jun 2026).

![Hourly Trip Volume Curve](Images/2.png)
![Day of Week & Hour Demand](Images/3.png)
![Monthly Volume Trends (Jan–Jun 2026)](Images/4.png)

* **Key Observations:**
  * **Commuter & Evening Peaks:** Weekday demand ramps up sharply during the morning commute (`7:00–9:00 AM`) and peaks during evening rush and nightlife hours (`5:00–9:00 PM`).
  * **Weekend Shift:** Weekend trip volume shifts toward late-night/early-morning hours (`11:00 PM – 3:00 AM`) with a flatter midday curve.

---

### 3. Tipping Behavior & Payment Method Analysis
* **Source in Notebook:** `Section 6.3 — Bivariate Analysis: Payment Type & Tipping Behavior`
* **Visuals:** Tip percentage (`tip_pct`) distribution by `payment_type` and pickup hour.

![Tip Percentage Distribution by Fare Rate Code](Images/5.png)
![Trips by Payment Type](Images/6.png)


* **Key Observations:**
  * **Electronic vs. Cash Recording:** Credit card transactions account for the vast majority of recorded tips (median overall `tip_pct` is **19.63%**), whereas cash tips are recorded **8.7%**.

---

### 4. Spatial Demand & Top Pickup/Dropoff Zones
* **Source in Notebook:** `Section 6.4 — Geospatial Zone Analysis (Joined with taxi_zone_lookup.csv)`
* **Visuals:** Top 10 Pickup & Dropoff Locations and Borough-level trip flow heatmap.

![Top NYC Taxi Zones](Images/top_taxi_zones.png)

* **Key Observations:**
  * **Core Demand Hubs:** Midtown Manhattan, Upper East Side, and major transit hubs (Penn Station, Grand Central, JFK, and LaGuardia Airports) dominate total pickup and dropoff volume.

---

## 💡 Strategic Recommendations

1. **Dynamic Fleet Allocation:** Reallocate idle vehicles toward Midtown commercial corridors between `4:00 PM – 8:00 PM` on weekdays, and shift supply toward entertainment districts and transit hubs on Friday/Saturday nights (`10:00 PM – 2:00 AM`).
2. **Airport Corridor Staging:** Maintain dedicated dispatch queues for JFK/LaGuardia routes where average fares and trip distances sit in the upper deciles (`>$42` base fare).
3. **Data Pipeline Governance:** Retain missing-value indicator flags (`is_passenger_count_missing`) in downstream ML models rather than imputing modes, as ~25% of TPEP vendor feeds omit passenger counts systematically.

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone https://github.com/chooladevapiyasiri/Data_Analytics_EDA_Portfolio.git
   cd "Data_Analytics_EDA_Portfolio/1- NYC TLC Taxi Trip EDA"
   ```
2. **Install required dependencies:**
   ```bash
   pip install pandas numpy pyarrow matplotlib seaborn jupyter
   ```
3. **Download the data:**
   * Download the 2026 Yellow Taxi Parquet files (`yellow_tripdata_2026-01.parquet` to `2026-06.parquet`) and `taxi_zone_lookup.csv` from the [NYC TLC Trip Record Data portal](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) into `data/raw/` and `data/`.
4. **Launch the notebook:**
   ```bash
   jupyter notebook nyc_taxi_data_cleaning_eda.ipynb
   ```
