"""Draws the Milestone 2 charts from the result files in this folder.

Run from backend/: python -m comparison.results.make_charts   (needs matplotlib)
Charts are saved in comparison/results/charts/.
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "charts")

# colours: Variant A orange, Variant B blue (checked for colour-blind readers)
A, B = "#C2570C", "#2D46B9"
INK, INK2, GRID, BG = "#171B4A", "#4A4F72", "#D8DBEA", "#F4F5FA"
FONT = "Inter" if any("Inter" in f.name for f in font_manager.fontManager.ttflist) else "DejaVu Sans"

plt.rcParams.update({
    "font.family": FONT, "font.size": 15, "text.color": INK,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": BG,
    "figure.facecolor": BG, "savefig.facecolor": BG,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 1,
    "axes.axisbelow": True, "legend.frameon": False,
})


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)


def save(fig, name):
    os.makedirs(OUT, exist_ok=True)
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("saved charts/" + name)


def bar_labels(ax, bars, fmt="{:g}", inside=False):
    for b in bars:
        h = b.get_height()
        ax.annotate(fmt.format(h), (b.get_x() + b.get_width() / 2, h),
                    xytext=(0, 4), textcoords="offset points",
                    ha="center", va="bottom", fontsize=13, color=INK)


def grouped(ax, labels, a_vals, b_vals, width=0.36):
    xs = range(len(labels))
    gap = 0.01  # small gap between the two bars of a pair
    ba = ax.bar([x - width / 2 - gap for x in xs], a_vals, width, color=A, label="A · without patterns")
    bb = ax.bar([x + width / 2 + gap for x in xs], b_vals, width, color=B, label="B · with patterns")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(labels)
    return ba, bb


def chart_change_complexity():
    d = load("changes.json")["changes"]
    crs = list(d)
    labels = ["%s\n%s" % (cr, short) for cr, short in zip(crs, [
        "discount", "payment", "notification", "shipping\nlimits", "card →\nfree shipping"])]
    a = [d[c]["A"]["complexity_of_changed_functions"] for c in crs]
    b = [d[c]["B"]["complexity_of_changed_functions"] for c in crs]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ba, bb = grouped(ax, labels, a, b)
    bar_labels(ax, ba)
    bar_labels(ax, bb)
    ax.set_ylabel("complexity of existing code edited")
    ax.set_ylim(0, max(a + b) * 1.2)
    ax.legend(loc="upper right", ncol=2, bbox_to_anchor=(1, 1.12))
    save(fig, "change_complexity.png")


def chart_growth():
    g = load("changes.json")["growth"]
    labels = ["before\nchanges" if p["after"] == "before" else p["after"] for p in g]
    a = [p["A"]["cc_max"] for p in g]
    b = [p["B"]["cc_max"] for p in g]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    xs = list(range(len(labels)))
    ax.plot(xs, a, color=A, linewidth=2.5, marker="o", markersize=9,
            markeredgecolor=BG, markeredgewidth=2)
    ax.plot(xs, b, color=B, linewidth=2.5, marker="o", markersize=9,
            markeredgecolor=BG, markeredgewidth=2)
    ax.annotate("A · %d" % a[-1], (xs[-1], a[-1]), xytext=(10, 0), textcoords="offset points",
                va="center", fontsize=14, color=INK, fontweight="bold")
    ax.annotate("B · %d" % b[-1], (xs[-1], b[-1]), xytext=(10, 0), textcoords="offset points",
                va="center", fontsize=14, color=INK, fontweight="bold")
    ax.annotate("%d" % a[0], (xs[0], a[0]), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=13, color=INK2)
    ax.annotate("%d" % b[0], (xs[0], b[0]), xytext=(0, 10), textcoords="offset points",
                ha="center", fontsize=13, color=INK2)
    ax.set_xticks(xs)
    ax.set_xticklabels(labels)
    ax.set_xlim(-0.3, len(xs) - 0.4)
    ax.set_ylim(0, 40)
    ax.set_ylabel("complexity of the largest function")
    ax.plot([], [], color=A, linewidth=2.5, marker="o", label="A · without patterns")
    ax.plot([], [], color=B, linewidth=2.5, marker="o", label="B · with patterns")
    ax.legend(loc="upper right", ncol=2, bbox_to_anchor=(1, 1.12))
    save(fig, "complexity_growth.png")


def chart_speed_ratio():
    bm = load("benchmark.json")
    rows = bm["logic_only"]
    labels = ["%d product%s" % (r["cart_size"], "" if r["cart_size"] == 1 else "s") for r in rows]
    vals = [r["B"]["median_us"] / r["A"]["median_us"] for r in rows]
    if "with_database" in bm:
        db = bm["with_database"]
        labels.append("3 products\n+ PostgreSQL")
        vals.append(db["B"]["median_us"] / db["A"]["median_us"])
    fig, ax = plt.subplots(figsize=(10, 5.2))
    bars = ax.bar(range(len(vals)), vals, 0.5, color=B)
    for b, v in zip(bars, vals):
        ax.annotate("%.2f×" % v, (b.get_x() + b.get_width() / 2, v), xytext=(0, 4),
                    textcoords="offset points", ha="center", va="bottom", fontsize=14, color=INK)
    ax.axhline(1.0, color=INK2, linewidth=1.5, linestyle=(0, (6, 4)))
    ax.annotate("same speed · 1.0×", (len(vals) - 0.5, 1.0), xytext=(0, 6), textcoords="offset points",
                ha="right", fontsize=13, color=INK2)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 2.5)
    ax.set_ylabel("time of B ÷ time of A (median)")
    save(fig, "speed_ratio.png")


def chart_load():
    lt = load("load_test.json")
    levels = lt["levels"]
    labels = ["%d client%s" % (l["clients"], "" if l["clients"] == 1 else "s") for l in levels]
    a = [l["A"]["throughput_median"] for l in levels]
    b = [l["B"]["throughput_median"] for l in levels]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ba, bb = grouped(ax, labels, a, b)
    bar_labels(ax, ba, "{:.0f}")
    bar_labels(ax, bb, "{:.0f}")
    ax.set_ylabel("orders per second (median of 3 runs)")
    ax.set_ylim(0, max(a + b) * 1.25)
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.12))
    save(fig, "load_throughput.png")


if __name__ == "__main__":
    chart_change_complexity()
    chart_growth()
    chart_speed_ratio()
    chart_load()
