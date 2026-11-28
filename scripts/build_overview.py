"""Build the one-page overview (docs/overview.pdf, docs/overview.png).

The Snowflake run's results live in the warehouse, not in this repo, so the figures below are
quoted from the README's record of the live run on 2026-10-01 (screenshots in docs/img/).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.image as mpimg
from _page import BAD, BLUE, GOOD, INK2, M, W, WARN, Page

ROOT = Path(__file__).resolve().parents[1]
REPO_URL = "github.com/narasimhamungi/snowflake-warehouse"
# README, "Results (live Snowflake run, 2026-10-01)"
TABLES = {"dim_date": 2807, "dim_security": 503, "fact_price_daily": 1124133, "fact_price_daily_consensus": 935956,
          "fact_corporate_action": 11681, "fact_macro_rate": 4024}
DQ = {"pass": 30, "warn": 3, "fail": 0}
RECON = {"compared": 188177, "flagged": 8506, "tickers": 99, "flag_tickers": 9}
COVERAGE = {"yfinance only, ticker not sampled": 743809, "genuine date gaps": 110, "Tiingo only": 3860}
WARNINGS = [
    "null_price_fields (1,930 rows): MSFT's Tiingo series has no adjusted open/high/low; NaN in the lakehouse, NULL here.",
    "ohlc_low_le_open (1 row): HUBB on 2021-05-05, the vendor bad print the lakehouse's bronze gate also caught.",
    "security_without_prices (8 tickers): no yfinance rows for them in this partition.",
]


def main() -> None:
    p = Page("Snowflake warehouse over the lakehouse gold layer",
             "The marketdata-lakehouse Postgres gold layer exported, loaded into Snowflake, modelled and quality-checked in "
             "SQL, and verified rather than just loaded: row counts and fingerprints must match the source, and the "
             "cross-vendor reconciliation is recomputed inside the warehouse. A Power BI report is specified, not built.")
    y = p.flow(["Postgres gold\nlayer (lakehouse)", "Export to\nParquet", "Load into\nSnowflake RAW",
                "MODEL views and\nMART tables", "30+ data-quality\nchecks in SQL", "Reconciliation\nrecomputed in\nthe warehouse"],
               p.y0)
    y = p.tiles([(f"{len(TABLES)} of {len(TABLES)}", "tables with exact row counts\nand fingerprints vs Postgres"),
                 (f"{sum(TABLES.values()):,}", "rows loaded in one run"),
                 (f"{DQ['pass']} / {DQ['warn']} / {DQ['fail']}", "data-quality checks:\npass / warn / fail"),
                 (f"{RECON['flagged'] / RECON['compared']:.2%}", f"of {RECON['compared']:,} vendor pairs flagged,\n"
                  f"in {RECON['flag_tickers']} of {RECON['tickers']} tickers")], y + 5)

    a1 = p.chart(M + 40, y + 13, 50, 38, "Rows per table, loaded and matched", grid="x")
    items = sorted(TABLES.items(), key=lambda kv: kv[1])
    a1.barh(range(len(items)), [v for _, v in items], color=BLUE, height=0.55)
    for i, (_, v) in enumerate(items):
        a1.text(v * 1.3, i, f"{v:,}", va="center", fontsize=6.0)
    a1.set_xscale("log")
    a1.set_xlim(100, 3e7)
    a1.set_xticks([])
    a1.set_xticks([], minor=True)
    a1.xaxis.grid(False)
    a1.spines["bottom"].set_visible(False)
    a1.set_xlabel("log scale", fontsize=5.8)
    a1.set_yticks(range(len(items)), [k for k, _ in items], fontsize=6.0)
    a1.tick_params(axis="y", length=0)
    a1.spines["left"].set_visible(False)

    a2 = p.chart(130, y + 13, W - M - 130, 38, "Data-quality checks", grid="x")
    for i, (k, colr) in enumerate((("fail", BAD), ("warn", WARN), ("pass", GOOD))):
        a2.barh(i, DQ[k], color=colr, height=0.55)
        a2.text(DQ[k] + 0.5, i, str(DQ[k]), va="center", fontsize=6.3)
    a2.set_yticks(range(3), ["fail", "warn", "pass"], fontsize=6.4)
    a2.set_xlim(0, DQ["pass"] * 1.25)
    a2.tick_params(axis="y", length=0)
    a2.spines["left"].set_visible(False)

    y2 = y + 13 + 38 + 14
    a3 = p.chart(M + 40, y2, 50, 26, "Coverage, kept apart from discrepancies", grid="x")
    cov = list(COVERAGE.items())[::-1]
    a3.barh(range(len(cov)), [v for _, v in cov], color=INK2, height=0.5)
    for i, (_, v) in enumerate(cov):
        a3.text(v * 1.3, i, f"{v:,}", va="center", fontsize=6.0)
    a3.set_xscale("log")
    a3.set_xlim(10, 1e7)
    a3.set_xticks([])
    a3.set_xticks([], minor=True)
    a3.xaxis.grid(False)
    a3.spines["bottom"].set_visible(False)
    a3.set_xlabel("log scale", fontsize=5.8)
    a3.set_yticks(range(len(cov)), [k for k, _ in cov], fontsize=6.0)
    a3.tick_params(axis="y", length=0)
    a3.spines["left"].set_visible(False)

    p.heading("The three warnings, all real", 130, y2 - 6, size=8)
    p.bullets(WARNINGS, y2, width=58, size=6.3, x=130)
    y3 = y2 + 26 + 10

    shot = ROOT / "docs" / "img" / "snowflake_load_log.png"
    if shot.exists():
        p.heading("Load log in Snowsight", M, y3, size=8.5)
        img = mpimg.imread(shot)
        h = (W - 2 * M) * img.shape[0] / img.shape[1]
        ax = p._ax(M, y3 + 5, W - 2 * M, h)
        ax.imshow(img)
        ax.axis("off")
        y3 = y3 + 5 + h + 6

    end = p.bullets([
        f"The warehouse copy is exact: {len(TABLES)} of {len(TABLES)} tables match the Postgres source on row count and "
        "fingerprint, and every SQL statement ran on Snowflake as written after being tested end to end on DuckDB.",
        "Recomputing the reconciliation in the warehouse gives 188,177 pairs and 8,506 flags against the lakehouse report's "
        "192,037 and 9,094. The gap is exactly two tickers (AJG, DVN) with no yfinance rows in the re-pulled partition: "
        "3,860 pairs and 588 flags.",
    ], y3 + 1, width=130, size=7.1)
    p.footer("Figures quoted from the README's record of the live Snowflake run (trial account, key-pair auth, run "
             "2ebde46ce4d7); screenshots in docs/img/. Power BI report: specified in docs/powerbi_spec.md, not built. "
             f"Built by scripts/build_overview.py. {REPO_URL}", end)
    p.save(ROOT / "docs")


if __name__ == "__main__":
    main()
