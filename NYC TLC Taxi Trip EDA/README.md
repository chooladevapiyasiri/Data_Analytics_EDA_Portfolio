# NYC TLC Taxi Trip Data — Large-Scale Data Cleaning & EDA

**Dataset:** NYC Taxi & Limousine Commission (TLC) Yellow Taxi Trip Record Data (Jan–Jun 2026)  
**Data Source:** [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

---

## Business Context & Problem Statement

Urban mobility services depend on high-volume transactional trip data to understand travel patterns, optimize fleet allocation, forecast demand, and support pricing decisions. However, raw taxi trip feeds contain substantial data quality anomalies—including negative fares (refunds/voids), implausible trip distances, zero-second or multi-day durations, and missing passenger counts—that distort analytics and degrade machine learning models.

This project processes **~22.84 million raw Yellow Taxi trip records** across the first six months of 2026 (`yellow_tripdata_2026-01.parquet` through `2026-06.parquet`). It demonstrates a scalable data engineering and Exploratory Data Analysis (EDA) pipeline designed to handle multi-gigabyte columnar data efficiently, enforce auditable domain-driven cleaning rules, and uncover actionable insights into urban demand, tipping behavior, and traffic speeds.

---

## Project Objectives

1. **Memory-Efficient Ingestion:** Load multi-file Parquet datasets (~22.8M rows) using `pyarrow` column pruning and explicit numeric downcasting (`float32`/`int32`) to keep memory footprint manageable (~1.4–1.5 GB in RAM).
2. **Auditable Data Cleaning Pipeline:** Enforce strict rules across completeness, logical timeframe consistency, domain-based duration bounds, fare/distance caps, and passenger count validity.
3. **Feature Engineering:** Derive operational metrics including `trip_duration_min`, `avg_speed_mph`, `tip_pct`, and temporal indicators (`pickup_hour`, `pickup_dow`, `pickup_month`, `is_weekend`).
4. **Multi-Stage Exploratory Data Analysis:** Conduct univariate, bivariate, and multivariate analysis across temporal, spatial (TLC Taxi Zones), and financial dimensions.
5. **Downstream Readiness:** Export a clean, analysis-ready dataset (`21,547,276` validated trips) for BI dashboards and predictive modeling.

---

## Tech Stack & Tools

* **Language:** Python 3
* **Data Manipulation & Columnar I/O:** `pandas`, `numpy`, `pyarrow.parquet`
* **Visualization:** `matplotlib`, `seaborn`
* **Environment:** Jupyter Notebook

---

## Data Cleaning & Preprocessing Pipeline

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

### 1. Univariate Trip Distributions & Passenger Counts

<p align="center">
  <img src="images/1.png" alt="NYC Yellow Taxi Trip Distributions Overview" width="750">
  <br>
  <em>NYC Yellow Taxi Trip Distributions Overview (Distance, Duration, Base Fare, and Passenger Count)</em>
</p>

* **Short-Haul Dominance:** Trip distance is heavily right-skewed with the vast majority of rides clustered under 3 miles, while trip duration concentrates around 10–15 minutes.
* **Fare Structure & Airport Spike:** Base fare amounts peak between $10 and $15, accompanied by a distinct secondary spike at **$70** corresponding to the flat-rate JFK Airport fare.
* **Solo Riders:** Single-passenger trips dominate demand at **13,456,180 trips (62.4%)**, followed by 2-passenger rides at **1,999,337 (9.3%)**[cite: 5].

---

### 2. Payment Method Breakdown

<p align="center">
  <img src="images/2.png" alt="NYC Yellow Taxi Trips by Payment Type" width="750">
  <br>
  <em>NYC Yellow Taxi Trips by Payment Type</em>
</p>

* **Digital Payment Dominance:** Credit card transactions account for **14,221,216 trips (66.0%)** of all validated rides, whereas Cash represents **1,882,703 trips (8.7%)**.
* **Unmapped Vendor Codes:** **5,311,610 trips (24.7%)** carry an `Unknown` payment code (`0`), reflecting TPEP vendor feeds that omit payment type metadata alongside passenger counts, while `Dispute` (**0.4%**) and `No charge` (**0.2%**) are negligible[cite: 6].

---

### 3. Correlation Matrix of Core Trip Metrics

<p align="center">
  <img src="Images/3.png" alt="Correlation Matrix of NYC Yellow Taxi Trip Metrics" width="750">
  <br>
  <em>Pearson Correlation Matrix of NYC Yellow Taxi Trip Metrics</em>
</p>

* **Strongest Cost Drivers:** Base Fare correlates strongly with **Trip Distance ($r = 0.88$)** and **Trip Duration ($r = 0.78$)**, while Total Amount is almost linearly governed by Base Fare ($r = 0.96$).
* **Speed & Distance Relationship:** Average speed shows a positive correlation with Trip Distance ($r = 0.68$) but a weak relationship with Duration ($r = 0.18$), confirming that longer trips typically utilize faster highway or airport corridors rather than congested local streets[cite: 7].

---

### 4. Base Fare vs. Trip Distance by Rate Type

<p align="center">
  <img src="Images/4.png" alt="NYC Yellow Taxi Base Fare vs. Trip Distance (n = 20,000 Sample)" width="750">
  <br>
  <em>NYC Yellow Taxi Base Fare vs. Trip Distance across Rate Codes (n = 20,000 Sample)</em>
</p>

* **Metered vs. Flat-Rate Pricing:** Standard metered trips follow a clear linear distance-fare slope, whereas **JFK Airport** trips form a distinct horizontal band at the **$70.00** flat rate across distances ranging from ~15 to 23 miles.
* **Suburban & Negotiated Fares:** **Newark** and **Nassau/Westchester** trips sit above the standard trendline due to out-of-city surcharges and negotiated rates[cite: 8].

---

### 5. Tip Percentage Distribution by Fare Rate Code

<p align="center">
  <img src="Images/5.png" alt="Tip Percentage Distribution by Fare Rate Code" width="750">
  <br>
  <em>Tip Percentage Distribution by Fare Rate Category (Overall Median: 19.6%)</em>
</p>

* **Consistent Tipping Across Rate Codes:** Across all 21.55 million trips, the overall median tip is **19.6%** of the base fare.
* **Standard vs. Airport Tipping:** **Standard** rate trips exhibit the highest median tip percentage (~25.8% among tipped/recorded rides), followed by **JFK** (~22.5%) and **Newark** (~20.4%), while **Nassau/Westchester** sits lower (~15.3%)[cite: 9].

---

### 6. Hourly Trip Demand Curve

<p align="center">
  <img src="Images/6.png" alt="NYC Yellow Taxi Trip Volume by Hour of Day" width="750">
  <br>
  <em>NYC Yellow Taxi Trip Volume by Hour of Day (24-Hour Clock)</em>
</p>

* **Overnight Trough & Morning Ramp:** Demand hits its lowest point at **04:00 (~175k trips)** before climbing sharply between **06:00 and 08:00** as morning commuters enter the city.
* **Evening Rush Peak:** Trip volume builds steadily through the afternoon and peaks at **18:00 (~1.41 million trips)**, with a secondary evening surge around **21:00 (~1.32 million trips)**[cite: 10].

---

### 7. Day-of-Week & Hourly Demand Heatmap

<p align="center">
  <img src="Images/7.png" alt="NYC Yellow Taxi Trip Demand by Day of Week & Hour" width="750">
  <br>
  <em>NYC Yellow Taxi Trip Demand Heatmap by Day of Week & Pickup Hour</em>
</p>

* **Midweek Evening Peaks:** Tuesday through Thursday experience heavy late-afternoon and evening demand, peaking on **Thursday at 21:00 (232k trips)** and **18:00 (225k trips)**.
* **Weekend Nightlife Shift:** Saturday evenings peak between **18:00 and 23:00 (214k–231k trips/hr)**, spilling directly into high late-night demand on **Saturday (00:00–01:00: 177k & 138k)** and **Sunday (00:00–01:00: 190k & 148k)**, followed by quiet weekend mornings[cite: 11].

---

### 8. Monthly Trip Volume Trends (Jan – Jun 2026)

<p align="center">
  <img src="Images/8.png" alt="NYC Yellow Taxi Monthly Trip Volume (Jan – Jun 2026)" width="750">
  <br>
  <em>NYC Yellow Taxi Monthly Trip Volume (Jan – Jun 2026)</em>
</p>

* **Steady Spring Demand:** Monthly ridership averages **3,591,212 trips/month** across H1 2026.
* **Seasonal Low & Peak:** **February 2026** records the lowest volume at **3,183,768 trips (14.8%)** due to fewer calendar days and winter weather, whereas **May 2026** reaches the 6-month high of **3,881,531 trips (18.0%)**[cite: 2].

---

### 9. Top 15 NYC Pickup Zones

<p align="center">
  <img src="Images/9.png" alt="Top 15 NYC Yellow Taxi Pickup Zones (Jan – Jun 2026)" width="750">
  <br>
  <em>Top 15 NYC Yellow Taxi Pickup Zones (Jan – Jun 2026)</em>
</p>

* **Upper East Side & Midtown Dominance:** **Upper East Side South** leads all zones with **989,748 pickups (4.6%)**, followed closely by **Upper East Side North (894,592; 4.2%)** and **Midtown Center (889,140; 4.1%)**.
* **Major Transit & Airport Hubs:** **JFK Airport** ranks 4th overall (**808,060 pickups; 3.8%**), alongside **Penn Station/Madison Sq West (639,242; 3.0%)** and **LaGuardia Airport (538,046; 2.5%)**[cite: 3].

---

### 10. Trip Share by Pickup Borough

<p align="center">
  <img src="Images/10.png" alt="NYC Yellow Taxi Trip Share by Pickup Borough (Jan – Jun 2026)" width="750">
  <br>
  <em>NYC Yellow Taxi Trip Share by Pickup Borough (Total: 21,547,276 Trips)</em>
</p>

* **Manhattan Concentration:** Out of **21,547,276 total trips**, **Manhattan** accounts for **18,658,976 pickups (86.6%)**.
* **Outer Borough & Airport Share:** **Queens** generates **1,850,974 trips (8.6%)**—driven primarily by JFK and LaGuardia airports—followed by **Brooklyn** with **820,962 trips (3.8%)** and **Other** zones at **216,364 trips (1.0%)**[cite: 4].
---

## Strategic Recommendations

1. **Dynamic Fleet Allocation:** Reallocate idle vehicles toward Midtown commercial corridors between `4:00 PM – 8:00 PM` on weekdays, and shift supply toward entertainment districts and transit hubs on Friday/Saturday nights (`10:00 PM – 2:00 AM`).
2. **Airport Corridor Staging:** Maintain dedicated dispatch queues for JFK/LaGuardia routes where average fares and trip distances sit in the upper deciles (`>$42` base fare).
3. **Data Pipeline Governance:** Retain missing-value indicator flags (`is_passenger_count_missing`) in downstream ML models rather than imputing modes, as ~25% of TPEP vendor feeds omit passenger counts systematically.
