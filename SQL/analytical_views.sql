CREATE OR ALTER VIEW dbo.vw_retail_fpa_kpi AS
WITH base_joined AS (
    SELECT
        f.company,
        f.[year],
        f.[period],
        CAST(f.revenue_mln_pln AS FLOAT) AS revenue_mln_pln,
        CAST(f.cogs_mln_pln AS FLOAT) AS cogs_mln_pln,
        CAST(f.ebitda_mln_pln AS FLOAT) AS ebitda_mln_pln,
        CAST(f.labor_cost_mln_pln AS FLOAT) AS labor_cost_mln_pln,
        CAST(f.headcount AS FLOAT) AS headcount,
        CAST(f.store_count AS FLOAT) AS store_count,
        CAST(f.lfl_pct AS FLOAT) AS lfl_pct,
        CAST(f.eur_pln_avg AS FLOAT) AS eur_pln_avg,
        CAST(m.cpi_inflation_pct AS FLOAT) AS cpi_inflation_pct,
        CAST(m.min_wage_pln AS FLOAT) AS min_wage_pln
    FROM dbo.fact_financials_pln f
    LEFT JOIN dbo.fact_macro_clean m
        ON f.[year] = m.[year]
        AND f.[period] = m.[period]
)
SELECT
    company,
    [year],
    [period],
    ROUND(revenue_mln_pln, 2) AS revenue_mln_pln,
    ROUND(ebitda_mln_pln, 2) AS ebitda_mln_pln,

    -- Margins & cost ratios (%)
    ROUND((ebitda_mln_pln / NULLIF(revenue_mln_pln, 0)) * 100.0, 2) AS ebitda_margin_pct,
    ROUND(((revenue_mln_pln - cogs_mln_pln) / NULLIF(revenue_mln_pln, 0)) * 100.0, 2) AS gross_margin_pct,
    ROUND((labor_cost_mln_pln / NULLIF(revenue_mln_pln, 0)) * 100.0, 2) AS labor_to_revenue_pct,

    -- Unit economics
    CAST(store_count AS INT) AS store_count,
    ROUND(revenue_mln_pln / NULLIF(store_count, 0), 2) AS revenue_per_store_mln_pln,
    ROUND(ebitda_mln_pln / NULLIF(store_count, 0), 3) AS ebitda_per_store_mln_pln,
    CAST(headcount AS INT) AS headcount,
    ROUND((labor_cost_mln_pln * 1000000.0) / NULLIF(headcount, 0), 0) AS annual_labor_cost_per_emp_pln,

    -- Macro context
    ROUND(lfl_pct, 2) AS nominal_lfl_pct,
    ROUND(cpi_inflation_pct, 2) AS cpi_inflation_pct,
    ROUND(lfl_pct - cpi_inflation_pct, 2) AS real_lfl_vs_cpi_pp,
    CAST(min_wage_pln AS INT) AS min_wage_pln,

    -- YoY dynamics (same period comparison)
    ROUND(
        ((revenue_mln_pln - LAG(revenue_mln_pln) OVER (PARTITION BY company, [period] ORDER BY [year]))
        / NULLIF(LAG(revenue_mln_pln) OVER (PARTITION BY company, [period] ORDER BY [year]), 0)) * 100.0,
        2
    ) AS revenue_yoy_pct,
    ROUND(
        ((ebitda_mln_pln - LAG(ebitda_mln_pln) OVER (PARTITION BY company, [period] ORDER BY [year]))
        / NULLIF(LAG(ebitda_mln_pln) OVER (PARTITION BY company, [period] ORDER BY [year]), 0)) * 100.0,
        2
    ) AS ebitda_yoy_pct
FROM base_joined;
GO