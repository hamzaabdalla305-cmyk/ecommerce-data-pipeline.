# Olist E-Commerce ETL Pipeline and Data Warehouse

**Design and Implementation of an ETL Pipeline for Integrating E-Commerce Data into a Data Warehouse**

Graduation project, University of Gadarif, Faculty of Computer Science and Information Technology, Department of Information Technology.

## Overview

This project extracts the Olist Brazilian E-Commerce public dataset (nine related tables), profiles and cleans it, and loads it into a PostgreSQL data warehouse designed as a Kimball star schema. Five business KPIs are calculated with SQL, checked against the business rules, and presented in a Power BI dashboard.

## Technology Stack

| Layer | Tools |
|---|---|
| Extraction and transformation | Python, Pandas |
| Loading | SQLAlchemy, psycopg2 |
| Data warehouse | PostgreSQL (database `olist_db`) |
| Analysis | SQL |
| Visualization | Power BI |

## Architecture

CSV files → source profiling → Python ETL (extract, clean, transform) → PostgreSQL star schema → SQL KPIs → Power BI

- **Fact table:** `fact_order_items` (one row per order item)
- **Dimensions:** `dim_customer`, `dim_product`, `dim_seller`, `dim_date`, and `dim_reviews`
- **`dim_reviews`:** an order-level dimension with one row per order (the latest review is kept). It is related to the fact table by `order_id` in Power BI. Because `order_id` is unique, no review is repeated and the fact measures do not change.

## Results

| Table | Rows loaded |
|---|---|
| dim_date | 799 |
| dim_customer | 96,096 |
| dim_product | 32,951 |
| dim_seller | 3,095 |
| fact_order_items | 112,650 |
| dim_reviews | 98,673 |

| KPI | Result |
|---|---|
| Total Revenue (excluding canceled orders) | 13,496,408.43 |
| Average Order Value | 137.43 |
| Top category by revenue | health_beauty (1,255,695.13) |
| Average delivery time | 12.4 days |
| Late deliveries | 7.91% |
| Average review score | 4.09 / 5 |

## Dashboard

The Power BI dashboard has three pages: Overview, Sales Analysis, and Delivery & Customer Satisfaction. Its figures match the SQL results above. The `.pbix` file is not included; the model and measures are described in `docs/07-power-bi-dashboard.md`.



![Overview](docs/images/dashboard-overview.jpg)




![Sales Analysis](docs/images/dashboard-sales.jpg)




![Delivery and Satisfaction](docs/images/dashboard-delivery.jpg)



## Project Roadmap

- [x] Phase 1: Business Requirements
- [x] Phase 2: Initial Data Warehouse Analysis
- [x] Phase 3: Source Data Profiling and Validation
- [x] Phase 4: Data Warehouse Schema Design
- [x] Phase 5: ETL Pipeline Implementation
- [x] Phase 6: Data Validation and KPI Analysis
- [x] Phase 7: Analytical Reports (Power BI)

## Repository Structure

| Path | Description |
|---|---|
| `profiler.py` | Data profiling for the nine source tables and their relationships |
| `etl_pipeline.py` | ETL script that loads the star schema and the reviews dimension |
| `sql/` | Schema creation script and KPI queries |
| `docs/` | Documentation for each phase |
| `docs/images/` | Dashboard screenshots |

## How to Run

1. Install Python 3 and PostgreSQL, then run `pip install pandas sqlalchemy psycopg2-binary`.
2. Download the Olist dataset from Kaggle and place the nine CSV files in a `data/` folder next to the scripts. The data is not stored in this repository.
3. Create a database named `olist_db` and run `sql/01_create_schema.sql`.
4. Set your PostgreSQL password in `DB_CONFIG` inside `etl_pipeline.py`. Never commit a real password.
5. Run `python profiler.py` for the profiling report, then `python etl_pipeline.py` to load the warehouse.
6. Run the queries in `sql/02_kpi_queries.sql` to reproduce the KPI results.

## Team

- Abdullah Hamza Haroun Abdalla
- Al-Fatih Bashir Abdalla Mohammed
- Ali Ahmed Babiker Al-Khazina
- Mohammed Khalid Al-Tayeb Othman
- Musab Babiker Abdalla Idris

Supervisor:Reem Nabulsi