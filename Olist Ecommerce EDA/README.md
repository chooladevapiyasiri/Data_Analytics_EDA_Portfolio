# Olist Brazilian E-Commerce — Multi-Table Data Cleaning & EDA

**Dataset:** Brazilian E-Commerce Public Dataset by Olist (~100k orders, 2016–2018)  
**Data Source:** [Olist Brazilian E-Commerce Dataset on Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)  
**License:** CC BY-NC-SA 4.0 (attribution, non-commercial, share-alike)

---

**Live Dashboard:** [View the interactive Tableau dashboard](https://public.tableau.com/views/SriLankaAnalyticsDashboard_17677487310780/Overview?:language=en-US&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)

## Business Context & Problem Statement

Olist connects small businesses across Brazil with major online marketplaces, allowing merchants to sell products through the Olist Store and deliver orders using its logistics partners. From an operations perspective, the central business question is: *where are customers experiencing problems, and what is the business impact?* Answering it requires combining orders, items, payments, reviews, customers, sellers, products, and geolocation data—tables that sit at very different levels of detail (grains), such as one row per order, order item, payment, review, or ZIP-code point. Joining them carelessly inflates order counts and silently distorts revenue, delivery, and satisfaction metrics.

This project processes **nine relational CSV files (~1.55 million raw rows)** covering **99,441 orders** placed between 2016 and 2018. It demonstrates an auditable, multi-table data cleaning and Exploratory Data Analysis (EDA) workflow: documenting the grain and keys of every table, validating referential integrity, building grain-safe order-level and item-level analysis tables, and uncovering actionable insights into sales growth, delivery performance, customer satisfaction, freight costs, seller concentration, and repeat-purchase behaviour.

---

## Project Objectives

1. **Multi-Table Ingestion & Schema Mapping:** Load all 9 CSV files with explicit handling for ZIP-code prefixes (read as strings to preserve leading zeros), `utf-8-sig` encoding, and column-name cleanup, and document the grain, primary keys, and foreign keys of every table.
2. **Auditable Data Cleaning Pipeline:** Run **37 logged checks** covering timestamp validity, order-status consistency, key uniqueness, price/freight/payment validity, review de-duplication, product category translation, and geolocation consolidation—flagging anomalies rather than silently deleting them.
3. **Grain-Safe Joins & Master Tables:** Build an order-level `master` table (99,441 rows) and an item-level `items_clean` table (112,650 rows) using validated `many_to_one` left joins with row-count assertions so no join can inflate the data.
4. **Feature Engineering:** Derive delivery and commercial metrics including `delivery_days`, `estimated_days`, `delay_days`, `is_late`, `gmv`, `freight_ratio`, `avg_seller_distance_km` (haversine), and temporal indicators (`purchase_month`, `purchase_dow`, `purchase_hour`).
5. **Multi-Stage Exploratory Data Analysis:** Analyse sales trends, order status, basket size, state-level delivery performance, late-delivery impact on reviews, freight cost drivers, category and seller revenue concentration, payment behaviour, repeat purchases, and review text length.
6. **Statistical Validation:** Quantify the late-delivery effect on review scores using non-parametric tests (Mann-Whitney U with rank-biserial effect size, Spearman correlation) suited to skewed, ordinal rating data.
7. **Downstream Readiness:** Export clean, analysis-ready datasets (`olist_orders_master.csv`, `olist_order_items_clean.csv`) and a full cleaning audit log (`olist_cleaning_log.csv`) for BI dashboards and predictive modeling.

---

## Tech Stack & Tools

* **Language:** Python 3
* **Data Manipulation & Statistics:** `pandas`, `numpy`, `scipy.stats`
* **Visualization:** `matplotlib`, `seaborn`
* **Environment:** Jupyter Notebook

---

## Data Cleaning & Preprocessing Pipeline

Starting from **~1.55 million raw rows across 9 tables**, the pipeline runs **37 auditable checks** and favours flagging over deleting. Only true redundancy is removed (**261,831 duplicate GPS rows, 27 out-of-Brazil coordinates, and 551 superseded reviews**), so all **99,441 orders** are preserved in the final master table:

| Step | Cleaning Rule / Check | Records Affected | Action / Result | Rationale |
| :--- | :--- | :---: | :--- | :--- |
| **0. Raw Ingestion** | Load 9 CSVs via `read_olist()`; ZIP prefixes read as `str`, `utf-8-sig` encoding, stripped headers | — | 1,550,922 rows across 9 tables | Preserves leading zeros in ZIP codes and avoids BOM artifacts that break joins |
| **1. Customers & Sellers** | Zero-pad ZIP prefixes, normalize city names (lowercase, no accents), uppercase state codes, check `customer_id` uniqueness | 0 short ZIPs; 5 seller city spellings merged (611 → 606) | Standardized; 99,441 customer rows map to **96,096 unique people** | `customer_id` is order-level; `customer_unique_id` identifies the real customer (3,345 rows belong to returning customers) |
| **2. Order Timestamps & Status** | Parse 5 timestamp columns, trim/lowercase `order_status`, check duplicate `order_id` | 0 unparsable; 0 duplicates | 99,441 orders (97.02% delivered) | Confirms the one-row-per-order grain |
| **3. Logical Consistency** | Flag delivered orders with no delivery date, delivery dates on non-delivered orders, and out-of-order timelines | 8 / 6 / **189** | Flagged; excluded from delivery metrics | Prevents negative or meaningless delivery durations |
| **4. Order Items** | Validate composite key (`order_id`, `order_item_id`), item sequence, and price/freight values | 0 invalid; 4,124 (3.66%) with freight > price | Kept | Freight can legitimately exceed price for cheap, heavy items |
| **5. Payments** | Validate payment type, value, and installments; check key uniqueness; aggregate to one row per order | 9 values ≤ 0; 2 installments < 1; 3 `not_defined`; 2,961 multi-payment orders (3.0%) | Flagged; 103,886 rows → **99,440 order-level rows** | Aggregation before joining prevents order-count inflation |
| **6. Reviews** | Drop exact duplicates, keep the latest review per order, convert blank comments to `NaN` | 0 exact duplicates; 814 repeated `review_id`; 547 orders with multiple reviews | 99,224 → **98,673 reviews** (551 older rows dropped; 41.3% have a written comment) | `review_id` is not a reliable key; reviews are linked through `order_id` |
| **7. Products & Categories** | Fix `lenght` typos, merge English category names, label missing categories, set zero dimensions to `NaN` | 610 missing categories (1.85%); 13 products in 2 untranslated categories; 4 zero dimensions | Labelled `unknown`; Portuguese fallback; `NaN` for invalid sizes | Imputing physical size would invent data |
| **8. Geolocation** | Drop exact duplicate GPS rows, remove points outside Brazil's bounding box, aggregate to median lat/lng per ZIP prefix | 261,831 duplicates (26.18%) + 27 outside Brazil | 1,000,163 → **19,011 ZIP prefixes** | Median resists outliers; one row per ZIP prevents join fan-out |
| **9. Referential Integrity** | Orphan checks on every foreign key plus childless-order checks | 0 orphans; 775 orders without items (603 `unavailable`, 164 `canceled`); 1 without payment; 768 without review | All foreign keys valid | Childless orders are legitimately unfulfilled, not data errors |
| **10. Outlier Review** | IQR fences on `price`, `freight_value`, `product_weight_g`, `product_volume_cm3` | 7.48% / 10.77% / 14.04% / 8.88% flagged | Kept (right-skewed, business-valid values) | High-priced or heavy items are real transactions, not errors |
| **11. Master Tables** | `safe_left_join()` with `validate="many_to_one"` and row-count assertions | 0 rows inflated | `master`: **99,441 × 45**; `items_clean`: **112,650 × 23** | Guarantees exact grain control across all joins |
| **12. Feature Engineering** | Delivery metrics only for delivered orders with valid, consistent timelines | 96,282 valid deliveries | `delivery_days`, `delay_days`, `is_late`, `gmv`, `freight_ratio`, seller distance | Avoids contaminating delivery KPIs with inconsistent records |
| **13. Payment Reconciliation** | Compare total payments vs. items + freight | 249 orders (0.25%) differ by > R$1 | **99.7%** match within R$1 (R$15.85M vs. R$15.84M) | Confirms GMV defined as items + freight is reliable |
| **14. Review Text Cleaning** | Lowercase, strip URLs/accents/punctuation, Portuguese stopwords, anonymization tokens | Game of Thrones house names in reviews (e.g., Lannister: 1,202) | `review_text_clean` and `review_n_words` features | Normalizes free text and removes dataset anonymization artifacts |

---

## Key Exploratory Data Analysis & Visualizations

### 1. Monthly Order Volume & GMV Trends

<p align="center">
  <img src="figures/Monthly Order Volume and GMV Trends.png" alt="Olist Monthly Sales & GMV Trends" width="750">
  <br>
  <em>Olist Monthly Orders and GMV (Items + Freight), January 2017 – August 2018</em>
</p>

* **Rapid 2017 Growth:** Monthly orders climb from under **1,000** in January 2017 to a peak of **7,421 orders in November 2017** (Black Friday), before dipping to ~5,600 in December and stabilizing between **~6,200 and ~7,200** through August 2018.
* **Volume-Driven Revenue:** GMV rises from roughly **R$0.14M** in January 2017 to an all-time peak of **R$1.17M** in November 2017, then holds between **R$0.98M and R$1.16M** per month in 2018. Orders and GMV move almost identically, showing growth is driven by transaction volume rather than higher average order value.

---

### 2. Order Status Distribution

<p align="center">
  <img src="figures/Order Status Distribution.png" alt="Olist Share of Orders by Status" width="750">
  <br>
  <em>Share of Orders by Status (%)</em>
</p>

* **Reliable Fulfillment:** `delivered` orders account for **97.02%** of the dataset, leaving less than 3% across all other lifecycle statuses combined.
* **Minor Lost Sales:** `canceled` (**0.63%**) and `unavailable` (**0.61%**) together make up just **1.24%** of orders, while `shipped` (**1.11%**), `invoiced` (**0.32%**), and `processing` (**0.30%**) mostly reflect orders still in the pipeline at the time of the snapshot.

---

### 3. Basket Size & Multi-Seller Orders

<p align="center">
  <img src="figures/Basket Size Distribution & Multi-Seller Orders.png" alt="Olist Orders by Number of Items" width="750">
  <br>
  <em>Orders by Number of Items (%)</em>
</p>

* **Single-Item Dominance:** **1-item** orders represent **90.1% (88,863 orders)** of all transactions, followed by **2 items (7.6%; 7,516)**, **3 items (1.3%; 1,322)**, and **4+ items (1.0%; 965)**.
* **Limited Cross-Selling:** Only **1,278 orders (1.3%)** contain items from more than one seller, so multi-shipment complexity is rare.

---

### 4. State-Level Order Volume & Delivery Performance

<p align="center">
  <img src="figures/State-Level Order Volume & Delivery Performance.png" alt="Olist State-Level Order Volume and Delivery Performance" width="750">
  <br>
  <em>Top 10 States by Orders, Average Delivery Days, and Late Delivery Rate (States with 100+ Orders)</em>
</p>

* **Southeastern Demand Concentration:** **São Paulo (SP)** leads with **41,746 orders**, followed by **Rio de Janeiro (RJ; 12,852)** and **Minas Gerais (MG; 11,635)**.
* **Geographic Delivery Gap:** SP delivers fastest (**8.8 days**), followed by **PR** and **MG** (**12.0 days** each), while remote states wait more than double: **AM (26.4 days)**, **AL (24.5)**, **PA (23.8)**, **MA (21.6)**, and **SE (21.6)**.
* **Late-Rate Hotspots vs. Realistic Estimates:** **AL (21.4%)**, **MA (17.5%)**, **SE (15.3%)**, **PI (13.9%)**, and **CE (13.8%)** record the highest late rates. Notably, **AM** has the longest delivery time yet the *lowest* late rate (**2.8%**), indicating that realistic delivery estimates prevent missed promises.

---

### 5. Delivery Time Distribution & Delay vs. Promise

<p align="center">
  <img src="figures/Delivery Time Distribution, Delay vs. Promise & Actual vs. Promised Comparison.png" alt="Olist Delivery Time Distribution and Delay vs. Promised Date" width="750">
  <br>
  <em>Delivery Time Distribution, Delay vs. Promised Date, and Actual vs. Promised Days</em>
</p>

* **Fast but Right-Skewed Delivery:** Across **96,282 delivered orders**, median delivery takes **10.2 days** (mean **12.6**; 95th percentile **29.3**), with a thin tail extending beyond 40 days.
* **Wide Safety Buffer:** The median promised window is **23.2 days**, giving a median buffer of **11.9 days** and keeping the overall late rate to only **6.8%**.

---

### 6. Review Scores & the Impact of Delivery Delay

<p align="center">
  <img src="figures/Review Score Distribution & Impact of Delivery Delay on Customer Ratings.png" alt="Olist Review Score Distribution and Impact of Delivery Delay" width="750">
  <br>
  <em>Review Score Distribution, Average Rating and 1–2 Star Share by Delivery vs. Promise</em>
</p>

* **Polarized Ratings:** **5 stars** account for **57.8% (57,008 orders)** and **4 stars** for **19.3%**, but **1-star** reviews (**11.5%; 11,363**) outnumber 3-star (**8.2%**) and 2-star (**3.2%**) ratings.
* **Lateness Collapses Satisfaction:** Orders arriving 8+ days early average **4.32 stars** and on-promised-day orders **4.03**, but ratings fall to **3.29** (1–3 days late), **2.10** (4–7 days late), and **1.70** (8+ days late). The share of 1–2 star reviews jumps from **12.4%** on-time to **32.1%**, **67.7%**, and **79.3%** across those late buckets.
* **Survey Timing Effect:** **4,973 orders (5.2%)** received the review survey *before* delivery day; **95.5%** of them were late and averaged just **1.93 stars**, versus **4.28 stars** for the 94.8% surveyed on or after delivery.

---

### 7. Freight Cost Drivers

<p align="center">
  <img src="figures/Freight Cost Drivers (Distance & Product Weight).png" alt="Olist Freight Cost Drivers" width="750">
  <br>
  <em>Freight Value vs. Seller-to-Customer Distance and Product Weight (n = 30,000 Sample)</em>
</p>

* **Distance Effect:** Most items ship **0–1,000 km** at roughly **R$8–R$20**, while shipments beyond **1,000–2,500 km** shift into the **R$20–R$40+** range.
* **Weight Effect:** Most products weigh **100 g–3,000 g** with freight clustered around **R$10–R$25**; beyond 1,000 g toward 10,000+ g, freight disperses widely and climbs sharply.
* **Shipping Burden by Category:** **Electronics** has the heaviest median freight-to-value ratio (**0.63**), followed by **telephony (0.44)** and **food_drink (0.41)**.

---

### 8. Top Revenue Categories & Lowest-Rated Categories

<p align="center">
  <img src="figures/Category Revenue & Review Performance.png" alt="Olist Top Categories by Revenue and Lowest-Rated Categories" width="750">
  <br>
  <em>Top 10 Categories by Item Revenue and Lowest-Rated Categories (200+ Orders)</em>
</p>

* **Revenue Leaders:** `health_beauty` leads with **R$1.26M**, followed by `watches_gifts` (**R$1.20M**), `bed_bath_table` (**R$1.04M**), `sports_leisure` (**R$0.98M**), and `computers_accessories` (**R$0.90M**).
* **Quality Gaps:** `office_furniture` has the lowest average rating (**3.49**), followed by `fixed_telephony` (**3.71**), `home_confort` (**3.83**), and `audio` (**3.84**). High-revenue `bed_bath_table` (**3.90**) and `furniture_decor` (**3.92**) also appear among the bottom 10.
* **Listing Quality Has Little Effect:** Spearman correlations between review score and photo count (**0.020**), title length (**−0.015**), and description length (**0.015**) are near zero.

---

### 9. Seller Revenue Concentration (Pareto Analysis)

<p align="center">
  <img src="figures/Seller Revenue Concentration (Pareto Analysis).png" alt="Olist Seller Revenue Concentration Pareto Curve" width="750">
  <br>
  <em>Seller Revenue Concentration (Pareto Curve)</em>
</p>

* **Classic 80/20 Pattern:** Of **3,053 sellers with sales**, just **540 (17.7%)** generate **80%** of item revenue.
* **Top-Decile Dominance:** The top **10%** of sellers generate **67.4%** of revenue, leaving a long tail of small sellers contributing only 20% of platform revenue.

---

### 10. Payment Methods & Credit-Card Instalments

<p align="center">
  <img src="figures/Payment Methods & Credit-Card Installments.png" alt="Olist Payment Methods and Credit-Card Instalments" width="750">
  <br>
  <em>Share of Payment Value by Type and Credit-Card Orders by Number of Instalments</em>
</p>

* **Credit-Card Dominance:** `credit_card` accounts for **78.3%** of payment value, followed by `boleto` (**17.9%**), `voucher` (**2.4%**), and `debit_card` (**1.4%**).
* **Instalment Behaviour:** Single-payment orders lead (**24,004**), followed by **2 (12,262)** and **3 (10,387)** instalments, with notable preference spikes at **8 (4,247)** and **10 (5,312)** instalments.

---

### 11. Customer Repeat Purchase Behaviour

<p align="center">
  <img src="figures/Customer Repeat Purchase Rate & Order Frequency.png" alt="Olist Customers by Number of Orders" width="750">
  <br>
  <em>Customers by Number of Orders (5 = 5 or More)</em>
</p>

* **One-Time Buyer Marketplace:** Of **94,983 unique customers**, **92,096 (97.0%)** placed only one order.
* **Minimal Loyalty:** Only **2,651 customers (2.8%)** ordered twice and **188 (0.2%)** three times; in total, repeat customers represent **3.0%** of buyers and **5.7%** of GMV.

---

### 12. Day-of-Week & Hourly Order Heatmap

<p align="center">
  <img src="figures/Order Volume Heatmap (Day of Week & Hour).png" alt="Olist Customer Order Volume by Day of the Week and Hour" width="750">
  <br>
  <em>Olist Order Volume Heatmap by Day of Week & Order Hour</em>
</p>

* **Weekday Daytime Peaks:** Order volume climbs from **09:00** and stays at roughly **900–1,000+ orders per hour** between **10:00 and 16:00** on weekdays, with Monday and Tuesday also holding near 1,000 orders per hour through **20:00–21:00**.
* **Weekend Pattern:** **Saturday** is the quietest day (~**650–750 orders/hour** from 10:00 to 21:00), while **Sunday** rebounds in the evening to roughly **870–970 orders/hour** between **18:00 and 22:00**.
* **Overnight Lull:** Activity bottoms out at roughly **21–40 orders/hour** around **04:00–05:00** on every day of the week.

---

### 13. Review Comment Length by Star Rating

<p align="center">
  <img src="figures/Review Comment Length by Star Rating.png" alt="Olist Review Length by Star Rating" width="750">
  <br>
  <em>Review Length by Star Rating (Words, Clipped at 80)</em>
</p>

* **Unhappy Customers Write More:** **1-star** and **2-star** reviews share the highest median length (**15 words**), compared with **12 words** for 3-star, **8 words** for 4-star, and just **7 words** for 5-star reviews.
* **Actionable Text Signal:** Detailed negative feedback makes low-rated reviews the richest source for diagnosing delivery and product complaints.

---

### 14. Spearman Correlation Matrix (Order Level)

<p align="center">
  <img src="figures/Spearman Correlation Matrix (Order Level).png" alt="Olist Spearman Correlation Matrix Order Level" width="750">
  <br>
  <em>Spearman Correlation Matrix of Order-Level Metrics</em>
</p>

* **Review Score Drivers:** `review_score` correlates most negatively with `delivery_days` (**−0.24**) and `delay_days` (**−0.18**), while `n_items` (**−0.10**) and `freight_value` (**−0.09**) show much weaker ties.
* **Distance & Logistics:** `avg_seller_distance_km` correlates with `estimated_days` (**0.62**), `freight_value` (**0.59**), and `delivery_days` (**0.54**), while `estimated_days` and `delay_days` are inversely related (**−0.57**), confirming that longer promised windows leave more buffer.
* **Pricing & Payments:** `items_value` and `freight_ratio` have a strong inverse relationship (**−0.79**), and higher `items_value` moderately correlates with `freight_value` (**0.47**) and `max_installments` (**0.38**).

---

### 15. Statistical Validation: Late Delivery vs. Review Scores

* **Large, Practical Effect:** Late orders (**n = 6,379**) average **2.27 stars** (median 1) versus **4.29 stars** (median 5) for on-time orders (**n = 89,258**). The Mann-Whitney U test returns a rank-biserial effect size of **−0.64**, a large negative effect.
* **Threshold Behaviour:** Across all delivered orders the Spearman correlation between delay days and score is modest (**ρ = −0.18**) because early deliveries dilute the pattern, but among **late orders only** it strengthens to **ρ = −0.40**: each additional day of delay further drags down the rating.

---

## Strategic Recommendations

Based on the exploratory analysis of **99,441 orders** across 2016–2018, Olist's operations, logistics, and marketplace teams should prioritize the following data-driven actions:

1. **Recalibrate Delivery Promises in High-Late-Rate States:**
   * Review carrier performance and estimated delivery windows in **AL (21.4% late)**, **MA (17.5%)**, **SE (15.3%)**, **PI (13.9%)**, and **CE (13.8%)**. The **AM** example (**26.4-day** delivery but only **2.8% late**) shows that realistic, distance-aware estimates protect customer trust even when transit is slow.
   * Monitor high-volume **RJ (12,852 orders; 12.1% late)** closely, since late deliveries in a top-3 market affect far more customers than in small states.

2. **Prevent Delays Beyond the Promise Date and Fix Survey Timing:**
   * Treat the promise date as a hard threshold: average ratings fall from **4.03** on the promised day to **3.29** (1–3 days late), **2.10** (4–7 days late), and **1.70** (8+ days late). Proactive delay notifications and prioritizing recovery for orders at risk of exceeding **4+ days late** (**67.7%–79.3%** negative reviews) offer the largest satisfaction gains.
   * Trigger review surveys after delivery confirmation, or report delay-adjusted satisfaction KPIs, because **5.2% of surveys** are sent before delivery and average only **1.93 stars**.

3. **Reduce Freight Burden Through Regional Fulfillment:**
   * Freight rises with seller-to-customer distance (**r = 0.59**) and product weight. Encourage seller onboarding and inventory placement closer to demand regions outside São Paulo to shorten the **median 431.7 km** seller-to-customer distance.
   * Review shipping-heavy categories such as **electronics (0.63 freight-to-value ratio)** and **telephony (0.44)** for freight subsidies, bundling, or free-shipping thresholds, noting that **4,124 items (3.66%)** already ship with freight exceeding their price.

4. **Manage Seller Concentration & Category Quality:**
   * With **540 sellers (17.7%)** generating **80%** of revenue and the top 10% generating **67.4%**, prioritize account management and retention for core sellers while building growth programs for the long tail.
   * Launch quality-control reviews in the lowest-rated categories (**office_furniture 3.49**, **fixed_telephony 3.71**, **home_confort 3.83**, **audio 3.84**) and in high-revenue lines that rate below average (**bed_bath_table 3.90**, **furniture_decor 3.92**).

5. **Build Retention, Basket Size & Campaign Timing:**
   * Only **3.0% of customers** return, and they contribute just **5.7%** of GMV. Introduce post-delivery loyalty campaigns, especially after on-time deliveries, and use cross-sell bundles to lift the **90.1%** share of single-item baskets.
   * Schedule promotions and customer-service staffing around the **weekday 10:00–16:00** peaks, **Sunday 18:00–22:00** rebound, and seasonal events like **Black Friday (7,421 orders in November 2017)**, while promoting **instalment plans** (especially **8 and 10 instalments**) for high-ticket items given that **credit cards carry 78.3%** of payment value.

---

## Repository Structure

```text
Olist Brazilian E-Commerce EDA/
├── data/
│   ├── raw/                                 # Original 9 Olist CSV files from Kaggle
│   └── processed/                           # Clean master, items, and cleaning-log CSV exports
├── figures/                                 # Exported EDA charts referenced in this README
├── notebooks/
│   ├── 01_data_loading_and_overview.ipynb   # Multi-table ingestion, schema/grain mapping & initial audit
│   ├── 02_data_cleaning.ipynb               # Auditable cleaning, integrity checks, master tables & feature engineering
│   └── 03_eda.ipynb                         # Sales, delivery, review, freight, seller, payment & customer analysis
├── src/
│   └── data_loader.py                       # Reusable loader for all 9 Olist tables
├── .gitignore                               # Excludes large data files & Jupyter checkpoints
├── README.md                                # Project documentation & key insights
└── requirements.txt                         # Python dependencies for reproducibility
```
