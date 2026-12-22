# SaaS Subscription & Cohort Retention Analysis

An end-to-end analytics project evaluating subscription revenue, customer lifetime value (LTV), monthly cohort retention, and churn drivers for a simulated B2B SaaS startup across 24 months (Jan 2025 – Dec 2026).

## Business Problem
A subscription software company wants to reduce monthly churn and identify which acquisition channels deliver the highest-LTV customers.

## Tech Stack
* **Database & SQL:** MySQL 8.0 (4-table relational schema + 6 analytics views)
* **Data Generation & Automation:** Python (`pandas`, `numpy`, `sqlalchemy`, `mysql-connector-python`, `openpyxl`)
* **BI Dashboard:** Power BI Desktop (3-page interactive report with DAX measures)
* **Executive Reporting:** Microsoft Excel (formatted summary workbook + conditional heatmap)

## Dataset & Schema
Simulated dataset loaded into MySQL: **3,000 users**, **3,340 subscriptions**, **21,677 payments**, and **73,477 product events**.

![ER Diagram](screenshots/er_diagram.png)

## Key Insights & Recommendations
* **Acquisition Channel LTV:** `Referral` generates the highest customer LTV (**$723.75**), which is **3.1×** higher than `Paid Social` (**$235.16**). Shifting spend toward referral and organic acquisition improves long-term revenue efficiency.
* **Onboarding Activation:** Users with low early engagement (**0–2 events** in the first 14 days; 1,196 users, 834 churned) churn at **69.73%**, compared to **33.87%** for high-engagement users (**3+ events**; 1,804 users, 611 churned). Guiding new signups to 3+ core actions in their first two weeks is the strongest retention lever.
* **Rolling Churn Baseline:** Average rolling 30-day churn across the period is **10.16%**. *(Note: December 2026 is a partial month ending Dec 15, 2026.)*

## Dashboard Preview
### Executive Overview
![Executive Overview](screenshots/page1_executive.png)

### Cohort Retention Heatmap
![Cohort Retention Heatmap](screenshots/page2_cohort_heatmap.png)

### Churn & Activation Drivers
![Churn & Activation Drivers](screenshots/page3_churn_drivers.png)

### Excel Cohort Summary
![Excel Cohort Heatmap](screenshots/excel_cohort_heatmap.png)

## How to Run Locally
1. Execute `sql/01_schema.sql` in MySQL Workbench to create the `saas_analytics` database and 4 tables.
2. Update `MYSQL_PASSWORD` in `scripts/generate_data.py` and run `python scripts/generate_data.py`.
3. Execute `sql/02_analytics_views.sql` in MySQL Workbench to build the 6 analytics views.
4. Run `python scripts/export_excel.py` to generate `excel/SaaS_Executive_Summary.xlsx`.
5. Open `dashboard/saas_retention.pbix` in Power BI Desktop and click **Refresh**.
