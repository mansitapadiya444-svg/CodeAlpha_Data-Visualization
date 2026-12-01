"""CodeAlpha Data Analytics — Task 3: Data Visualization.

Dataset: Amazon Alexa reviews (amazon_alexa.tsv), kept in this folder.
Charts use Matplotlib.
Run:  python visualize.py
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

OUT = Path(__file__).resolve().parent
CREAM, INK, RUST, STONE, MUTED = "#f7f4ef", "#1c1917", "#9a3412", "#44403c", "#78716c"


def style(ax, title):
    ax.set_facecolor(CREAM)
    ax.figure.patch.set_facecolor(CREAM)
    ax.set_title(title, loc="left", color=INK, fontsize=13, pad=10)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#d6d3d1")
    ax.grid(axis="y", color="#e7e5e4", linewidth=0.7)


def load():
    df = pd.read_csv(OUT / "amazon_alexa.tsv", sep="\t")
    df["date"] = pd.to_datetime(df["date"], format="%d-%b-%y")
    df["variation"] = df["variation"].astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
    df["low"] = df["rating"].isin([1, 2])
    return df


def main():
    plt.rcParams["font.family"] = "Times New Roman"
    df = load()
    n = len(df)

    daily = df.groupby("date").size()
    peak_day = daily.idxmax()
    fig, ax = plt.subplots(figsize=(9.4, 3.8), dpi=140)
    ax.fill_between(daily.index, daily.values, color="#fdba74", alpha=0.85)
    ax.plot(daily.index, daily.values, color=RUST, lw=1.5)
    ax.scatter([peak_day], [daily.max()], color=INK, zorder=3, s=22)
    ax.annotate(
        f"{peak_day:%d %b}: {int(daily.max())} reviews",
        xy=(peak_day, daily.max()),
        xytext=(-110, -28),
        textcoords="offset points",
        fontsize=8,
        color=INK,
    )
    style(ax, "The reviews arrive as a July rush")
    ax.set_ylabel("Reviews")
    fig.tight_layout()
    fig.savefig(OUT / "01_reviews_over_time.png", dpi=140, facecolor=CREAM)
    plt.close()

    shares = df["rating"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(7.2, 4.0), dpi=140)
    colors = ["#44403c", "#57534e", "#a8a29e", "#c2410c", RUST]
    bars = ax.bar([str(i) for i in shares.index], shares.values / n * 100, color=colors, width=0.66)
    for bar, count in zip(bars, shares.values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.8,
            f"{count / n:.0%}",
            ha="center",
            color=INK,
            fontsize=9,
        )
    style(ax, "Five stars are the whole story at first glance")
    ax.set_xlabel("Star rating")
    ax.set_ylabel("Share of reviews (%)")
    ax.set_ylim(0, (shares.max() / n * 100) + 12)
    fig.tight_layout()
    fig.savefig(OUT / "02_star_share.png", dpi=140, facecolor=CREAM)
    plt.close()

    g = (
        df.groupby("variation")
        .agg(reviews=("rating", "size"), low_rate=("low", "mean"), mean_stars=("rating", "mean"))
        .query("reviews >= 50")
        .sort_values("low_rate")
    )
    fig, ax = plt.subplots(figsize=(9.2, 5.2), dpi=140)
    colors = [RUST if v == g["low_rate"].max() else STONE for v in g["low_rate"]]
    ax.barh(g.index, g["low_rate"] * 100, color=colors, height=0.62)
    for y, (rate, reviews) in enumerate(zip(g["low_rate"], g["reviews"])):
        ax.text(rate * 100 + 0.15, y, f"{rate:.1%}  (n={int(reviews)})", va="center", fontsize=8, color=INK)
    style(ax, "Same brand, different low-star rates")
    ax.set_xlabel("Share of 1-star and 2-star reviews (%)")
    ax.set_xlim(0, g["low_rate"].max() * 100 + 6)
    fig.tight_layout()
    fig.savefig(OUT / "03_low_stars_by_product.png", dpi=140, facecolor=CREAM)
    plt.close()

    fig = plt.figure(figsize=(11.2, 7.4), dpi=140)
    fig.patch.set_facecolor(CREAM)
    fig.suptitle(
        "Alexa reviews look excellent until you split them",
        x=0.06,
        ha="left",
        color=INK,
        fontsize=16,
        fontname="Times New Roman",
    )
    grid = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.35], hspace=0.38, wspace=0.28)

    ax1 = fig.add_subplot(grid[0, 0])
    ax1.plot(daily.index, daily.values, color=RUST, lw=1.4)
    style(ax1, "When the reviews were written")
    ax1.set_ylabel("Reviews per day")

    ax2 = fig.add_subplot(grid[0, 1])
    ax2.bar([str(i) for i in shares.index], shares.values / n * 100, color=colors, width=0.66)
    style(ax2, "Share of each star rating")
    ax2.set_ylabel("Percent")

    ax3 = fig.add_subplot(grid[1, :])
    ax3.barh(
        g.index,
        g["low_rate"] * 100,
        color=[RUST if v == g["low_rate"].max() else STONE for v in g["low_rate"]],
        height=0.62,
    )
    style(ax3, "Where the 1-star and 2-star reviews sit")
    ax3.set_xlabel("Percent of that product's reviews")

    fig.text(
        0.06,
        0.01,
        "Source: Amazon Alexa reviews. Products with fewer than 50 reviews are left off the comparison.",
        color=MUTED,
        fontsize=8,
        fontname="Times New Roman",
    )
    fig.savefig(OUT / "04_dashboard.png", dpi=140, facecolor=CREAM, bbox_inches="tight")
    plt.close()

    worst = g["low_rate"].idxmax()
    best = g["low_rate"].idxmin()
    share5 = float((df["rating"] == 5).mean())
    low_share = float(df["low"].mean())
    lines = [
        "CODEALPHA DATA ANALYTICS",
        "TASK 3 — DATA VISUALIZATION",
        "Dataset: Amazon Alexa customer reviews (amazon_alexa.tsv)",
        "Tool: Matplotlib",
        "",
        "Data story",
        f"Read in order, the pictures say one thing. Of {n:,} reviews, {share5:.0%} are 5 stars, "
        f"and only {low_share:.1%} are 1 or 2 stars, so a single average looks like a success. "
        f"The daily chart breaks that calm: the busiest day is {peak_day:%d %b %Y} "
        f"with {int(daily.max()):,} reviews, inside a July rush rather than a steady year. "
        f"The product chart then shows the average is not the product. "
        f"{worst} has the highest low-star share among products with at least 50 reviews "
        f"({g.loc[worst, 'low_rate']:.1%}, mean stars {g.loc[worst, 'mean_stars']:.2f}). "
        f"{best} has the lowest ({g.loc[best, 'low_rate']:.1%}, mean stars {g.loc[best, 'mean_stars']:.2f}). "
        "A portfolio page should lead with the overall stars, then the July timing, then this product gap.",
        "",
        "What each file shows",
        "   01_reviews_over_time.png — daily volume, with the peak day marked.",
        "   02_star_share.png — percent of reviews at each star, so the 5-star pile is obvious.",
        "   03_low_stars_by_product.png — 1-star and 2-star share by product colour / device.",
        "   04_dashboard.png — the three views on one page for a slide or portfolio cover.",
        "",
        "Products left out of the comparison because they have fewer than 50 reviews:",
    ]
    small = df.groupby("variation").size()
    small = small[small < 50].sort_values()
    for name, count in small.items():
        lines.append(f"   - {name}: {int(count)} reviews")
    lines += [
        "",
        "Decision the charts support",
        f"Do not brief this catalogue with one star average. Show the July concentration, "
        f"then open {worst} before treating every colour as equally loved.",
    ]
    report = "\n".join(lines) + "\n"
    (OUT / "STORY.txt").write_text(report, encoding="utf-8")
    (OUT / "viz_stats.json").write_text(
        json.dumps(
            {
                "n": n,
                "share_5star": share5,
                "low_star_share": low_share,
                "peak_day": str(peak_day.date()),
                "peak_n": int(daily.max()),
                "highest_low_star_product": worst,
                "highest_low_star_rate": float(g.loc[worst, "low_rate"]),
                "lowest_low_star_product": best,
                "lowest_low_star_rate": float(g.loc[best, "low_rate"]),
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(report)


if __name__ == "__main__":
    main()
