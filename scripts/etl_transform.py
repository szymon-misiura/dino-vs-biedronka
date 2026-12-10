from pathlib import Path
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Data" / "Surowe" / "przetworzone"

FINANCIALS_IN = DATA_DIR / "financials_raw.csv"
MACRO_IN = DATA_DIR / "macro_raw.csv"

FINANCIALS_OUT = DATA_DIR / "fact_financials_pln.csv"
MACRO_OUT = DATA_DIR / "fact_macro_clean.csv"
FX_OUT = DATA_DIR / "dim_fx_rates.csv"


def read_polish_csv(path: Path) -> pd.DataFrame:
    """Read CSV exported from Polish Excel (handles ';' or ',' and comma decimals)."""
    with open(path, "r", encoding="utf-8-sig") as f:
        header = f.readline()
    sep = ";" if ";" in header else ","

    df = pd.read_csv(path, sep=sep, decimal=",", encoding="utf-8-sig")
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"_k$", "", regex=True)
    )
    return df.dropna(axis=1, how="all")


def fetch_nbp_eur_avg(year: int, period: str) -> float:
    """Fetch average EUR/PLN rate (NBP Table A) for FY or 9M."""
    start_date = f"{year}-01-01"
    end_date = f"{year}-12-31" if period == "FY" else f"{year}-09-30"

    url = f"https://api.nbp.pl/api/exchangerates/rates/a/eur/{start_date}/{end_date}/?format=json"
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    rates = [item["mid"] for item in response.json()["rates"]]
    return round(sum(rates) / len(rates), 4)


def main():
    fin = read_polish_csv(FINANCIALS_IN)
    macro = read_polish_csv(MACRO_IN)

    fin["company"] = fin["company"].astype(str).str.strip()
    fin["period"] = fin["period"].astype(str).str.strip().str.upper()
    fin["currency"] = fin["currency"].astype(str).str.strip().str.upper()
    fin["unit"] = fin["unit"].astype(str).str.strip().str.lower()
    fin["year"] = fin["year"].astype(int)

    macro["period"] = macro["period"].astype(str).str.strip().str.upper()
    macro["year"] = macro["year"].astype(int)

    # Fetch NBP EUR/PLN averages for each unique year/period
    periods = fin[["year", "period"]].drop_duplicates().sort_values(["year", "period"])
    fx_rows = []
    for _, row in periods.iterrows():
        y, p = int(row["year"]), row["period"]
        avg_rate = fetch_nbp_eur_avg(y, p)
        fx_rows.append({"year": y, "period": p, "eur_pln_avg": avg_rate})
        print(f"{y} {p}: 1 EUR = {avg_rate:.4f} PLN")

    fx_df = pd.DataFrame(fx_rows)
    fin = fin.merge(fx_df, on=["year", "period"], how="left")

    # Convert all monetary figures to mln PLN
    unit_factor = fin["unit"].map({"thousands": 0.001, "millions": 1.0})
    fx_factor = fin.apply(
        lambda r: r["eur_pln_avg"] if r["currency"] == "EUR" else 1.0, axis=1
    )

    for col in ["revenue", "cogs", "ebitda", "labor_cost"]:
        fin[col] = pd.to_numeric(fin[col], errors="coerce")
        fin[f"{col}_mln_pln"] = (fin[col] * unit_factor * fx_factor).round(2)

    fin["ebitda_margin_pct"] = ((fin["ebitda_mln_pln"] / fin["revenue_mln_pln"]) * 100).round(2)

    output_cols = [
        "company", "year", "period",
        "revenue_mln_pln", "cogs_mln_pln", "ebitda_mln_pln", "labor_cost_mln_pln",
        "headcount", "store_count", "lfl_pct",
        "currency", "eur_pln_avg",
    ]
    fin[output_cols].to_csv(FINANCIALS_OUT, index=False, encoding="utf-8")
    macro.to_csv(MACRO_OUT, index=False, encoding="utf-8")
    fx_df.to_csv(FX_OUT, index=False, encoding="utf-8")

    preview_cols = ["company", "year", "period", "revenue_mln_pln", "ebitda_mln_pln", "ebitda_margin_pct"]
    print("\n" + fin[preview_cols].to_string(index=False))


if __name__ == "__main__":
    main()