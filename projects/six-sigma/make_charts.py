"""Draw the Six Sigma project's charts from the walk spreadsheet (MBC 638).

    uv run --with matplotlib --with openpyxl python projects/six-sigma/make_charts.py

Reads dog_walk_data.xlsx (kept local, not in Git) and writes charts/histogram.png and
charts/scatter.png, drawn in the site's ink-on-cream style so they read on both colour themes.
Only the Phase and Avg_Pace columns are used: the spreadsheet's notes say some count columns
(Pee, Dogs) were filled in with estimates, so they are not shown as data.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
CREAM, INK = "#f2ead3", "#000000"
BASE_COLOR, IMPROVE_COLOR = "#4f8fe6", "#e0524a"


def style(ax, fig) -> None:
    fig.patch.set_facecolor(CREAM)
    ax.set_facecolor(CREAM)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(INK)
    ax.tick_params(colors=INK, labelsize=11)
    ax.xaxis.label.set_color(INK)
    ax.yaxis.label.set_color(INK)
    ax.title.set_color(INK)


def main() -> None:
    walks = pd.read_excel(HERE / "dog_walk_data.xlsx", sheet_name="Walk Data")[["Phase", "Avg_Pace"]].dropna()
    base = walks[walks["Phase"] == "Baseline"]["Avg_Pace"].reset_index(drop=True)
    improve = walks[walks["Phase"] == "Improvement"]["Avg_Pace"].reset_index(drop=True)
    out = HERE / "charts"
    out.mkdir(exist_ok=True)
    plt.rcParams["font.family"] = "DejaVu Sans"

    # Histogram of the baseline, in the same 3-minute bins as the slides.
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    style(ax, fig)
    ax.hist(base, bins=[15.2, 18.2, 21.2, 24.2, 27.2, 30.2], color=BASE_COLOR, edgecolor=INK, linewidth=1)
    ax.set_xticks([15.2, 18.2, 21.2, 24.2, 27.2, 30.2])
    ax.set_title(f"Before any changes: pace of {len(base)} walks", fontsize=14, pad=12)
    ax.set_xlabel("Average pace (minutes per mile; lower is faster)", fontsize=12)
    ax.set_ylabel("Number of walks", fontsize=12)
    fig.tight_layout()
    fig.savefig(out / "histogram.png", facecolor=CREAM)
    plt.close(fig)

    # Every walk, before and after, with each phase's average.
    fig, ax = plt.subplots(figsize=(8, 4.5), dpi=150)
    style(ax, fig)
    ax.scatter(range(1, len(base) + 1), base, color=BASE_COLOR, edgecolor=INK, s=38, label="Before (baseline)")
    start = len(base) + 1
    ax.scatter(range(start, start + len(improve)), improve, color=IMPROVE_COLOR, edgecolor=INK, s=38,
               label="After changes (improvement)")
    ax.hlines(base.mean(), 1, len(base), colors=BASE_COLOR, linestyles="--", linewidth=2)
    ax.hlines(improve.mean(), start, start + len(improve) - 1, colors=IMPROVE_COLOR, linestyles="--", linewidth=2)
    ax.text(len(base) / 2, base.mean() - 0.9, f"average {base.mean():.2f}", ha="center", color=INK, fontsize=11, bbox=dict(facecolor=CREAM, edgecolor="none", pad=1.5))
    ax.text(start + len(improve) / 2, improve.mean() - 0.9, f"average {improve.mean():.2f}", ha="center",
            color=INK, fontsize=11, bbox=dict(facecolor=CREAM, edgecolor="none", pad=1.5))
    ax.set_title("Every walk, before and after the changes", fontsize=14, pad=12)
    ax.set_xlabel("Walk number, in order", fontsize=12)
    ax.set_ylabel("Minutes per mile (lower is faster)", fontsize=12)
    legend = ax.legend(frameon=False, fontsize=11, loc="upper left")
    for text in legend.get_texts():
        text.set_color(INK)
    fig.tight_layout()
    fig.savefig(out / "scatter.png", facecolor=CREAM)
    plt.close(fig)
    print(f"baseline n={len(base)} mean={base.mean():.2f}; improvement n={len(improve)} mean={improve.mean():.2f}")


if __name__ == "__main__":
    main()
