
# Dino Polska vs. Biedronka — Margin & Labor Cost Analysis (2021–2026)

FP&A portfolio project comparing profitability, store unit economics, and payroll cost sensitivity between Dino Polska and Biedronka (Jeronimo Martins) across FY 2021–2025 and 9M 2026. Data was collected from company financial reports, Polish Central Statistical Office (GUS) macro releases, and the National Bank of Poland (NBP) API.

Tech Stack: Python (pandas, requests) · T-SQL (SQL Server) · Power BI (DAX, What-If Parameters) · NBP API

## Key Findings
- EBITDA Margin Divergence: Both chains lost around 1.5 p.p. of EBITDA margin between 2021 and 2024 due to cost inflation. In FY 2025, Biedronka rebounded to 7.86%, while Dino declined to 7.57%. In 9M 2026 (selectable via the Period filter in the report), this gap widened further as Biedronka edged above 8.1% and Dino slipped below 7.3%.
- Store Scale Advantage: Biedronka generates roughly 2.5x higher annual revenue per store than Dino (~28M vs. ~11M PLN in FY 2025), providing a stronger cushion to absorb fixed store overhead.
- Payroll as the Core Drag (Dino): Dino's gross margin improved to 23.52% in FY 2025, confirming that EBITDA compression was not driven by supplier pricing. The primary pressure came from labor costs, which rose from 10.77% to 12.88% of revenue as employee compensation tracked Polish minimum wage hikes (2,800 to 4,666 PLN).
- Wage Sensitivity (What-If): Based on the FY 2025 sensitivity model, every +10% increase in payroll costs reduces Dino's EBITDA by ~433M PLN (-1.29 p.p., down to ~6.28% margin), ceteris paribus.
- Data Scope Note:** Because Jeronimo Martins does not separately disclose headcount or payroll expenses for Biedronka, the cost structure breakdown and What-If simulator on Page 2 focus exclusively on Dino.

## Project Structure
- `scripts/etl_transform.py` — Cleans raw CSV exports, fetches historical EUR/PLN average exchange rates via the NBP API, and standardizes all monetary figures into mln PLN.
- `sql/analytical_views.sql` — T-SQL view (`dbo.vw_retail_fpa_kpi`) in SQL Server calculating margins, unit economics, real LFL vs. CPI spread, and YoY dynamics (`LAG`).
- `data/` — Raw and processed CSV files feeding the database.
- `dino_vs_biedronka.pbix` — Power BI report with custom DAX measures and an interactive What-If parameter simulating payroll shocks on Dino's FY 2025 EBITDA.
- `assets/` — Dashboard preview screenshots.

## Dashboard Preview
### Page 1: Executive Benchmark (Dino vs. Biedronka)
![Executive Benchmark](assets/dashboard_page1.png)

### Page 2: Cost Structure & Wage Sensitivity (Dino Polska)
![Cost Structure & Sensitivity](assets/dashboard_page2.png)
