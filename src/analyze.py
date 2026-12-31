"""Answer business questions with SQL and turn the results into charts."""

import re
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean" / "sales_clean.csv"
SQL = ROOT / "sql" / "queries.sql"
CHARTS = ROOT / "charts"

BLUE = "#2E6FBA"


def load_queries(path: Path) -> dict[str, str]:
    """Split queries.sql into {name: query} using '-- name:' markers."""
    parts = re.split(r"^-- name:\s*(\w+)\s*$", path.read_text(), flags=re.M)
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def money(x, _=None) -> str:
    return f"${x / 1000:,.0f}K" if x >= 1000 else f"${x:,.0f}"


def style(ax, title: str) -> None:
    ax.set_title(title, loc="left", fontsize=13, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)


def chart_monthly(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.5))
    labels = pd.to_datetime(df["month"]).dt.strftime("%b")
    ax.plot(labels, df["revenue"], marker="o", color=BLUE, linewidth=2.5)
    ax.set_ylim(0, df["revenue"].max() * 1.1)
    ax.yaxis.set_major_locator(MultipleLocator(5000))
    ax.yaxis.set_major_formatter(money)
    style(ax, "Monthly revenue, 2025")
    fig.tight_layout()
    fig.savefig(CHARTS / "monthly_revenue.png", dpi=150)
    plt.close(fig)


def chart_category(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    df = df.sort_values("revenue")
    ax.barh(df["category"], df["revenue"], color=BLUE)
    for y, (rev, pct) in enumerate(zip(df["revenue"], df["pct_of_total"])):
        ax.text(rev, y, f"  {money(rev)} ({pct}%)", va="center")
    ax.xaxis.set_major_formatter(money)
    ax.set_xlim(0, df["revenue"].max() * 1.3)
    style(ax, "Revenue by category")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(CHARTS / "revenue_by_category.png", dpi=150)
    plt.close(fig)


def chart_region_channel(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7, 4))
    x = range(len(df))
    ax.bar(x, df["online"], color=BLUE, label="Online")
    ax.bar(x, df["in_store"], bottom=df["online"], color="#9DBCE3", label="In-Store")
    ax.set_xticks(list(x), df["region"])
    ax.yaxis.set_major_formatter(money)
    ax.set_ylim(0, df["total"].max() * 1.2)
    ax.legend(frameon=False, ncol=2, loc="upper right")
    style(ax, "Revenue by region and channel")
    fig.tight_layout()
    fig.savefig(CHARTS / "region_channel.png", dpi=150)
    plt.close(fig)


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    con = sqlite3.connect(":memory:")
    pd.read_csv(CLEAN).to_sql("sales", con, index=False)

    results = {name: pd.read_sql(q, con) for name, q in load_queries(SQL).items()}

    for name, df in results.items():
        print(f"\n== {name} ==")
        print(df.to_string(index=False))

    chart_monthly(results["revenue_by_month"])
    chart_category(results["revenue_by_category"])
    chart_region_channel(results["revenue_by_region_channel"])
    print(f"\nCharts saved to {CHARTS.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
