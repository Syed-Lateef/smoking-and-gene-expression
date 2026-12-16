"""Render GitHub figures directly from the same report as the explorer."""

import json
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

out = Path(__file__).resolve().parent / "results"
report = json.loads((out / "report.json").read_text())
ink, blue, teal, grey = "#142c50", "#2556cd", "#007a70", "#8297b7"
plt.rcParams.update(
    {
        "font.size": 11,
        "text.color": ink,
        "axes.labelcolor": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "axes.titleweight": "bold",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.axisbelow": True,
    }
)


def save(fig, name):
    fig.savefig(out / name, dpi=145, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


# All groups use the same zero baseline, even across the two panels.
fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained", sharey=True)
fig.suptitle(
    "Do smokers have higher average readings in both groups?",
    fontsize=16,
    weight="bold",
)
for ax, r in zip(axes, report["examples"][:2]):
    ax.set_title(r["symbol"], loc="left", pad=10)
    ax.grid(axis="y", alpha=0.17)
    for i, (name, col) in enumerate([("Non-smokers", grey), ("Smokers", blue)]):
        bars = ax.bar(
            [i * 0.34 - 0.17, 1 + i * 0.34 - 0.17],
            r["means"][i::2],
            0.31,
            label=name,
            color=col,
        )
        ax.bar_label(bars, fmt="%.2f", padding=4, fontsize=10)
    ax.set_xticks([0, 1], ["Men", "Women"])
    ax.set_xlabel(
        f"Smoker minus non-smoker     {r['men']:+.2f}   /   {r['women']:+.2f}",
        labelpad=13,
        color=teal,
    )
    ax.set_ylim(0, 7.5)
axes[0].set_ylabel("Average signal (normalised units)")
axes[1].legend(frameon=False, loc="upper right")
save(fig, "groups.png")

# Show the number of observations behind each average, without publishing sample-level rows.
fig, axes = plt.subplots(
    2, 2, figsize=(10, 5.5), layout="constrained", sharey=True, sharex=True
)
fig.suptitle(
    "GPR15  ·  The 12 readings behind each average", fontsize=16, weight="bold"
)
r = report["examples"][0]
for i, (ax, label) in enumerate(
    zip(
        axes.flat,
        ["Men, non-smokers", "Men, smokers", "Women, non-smokers", "Women, smokers"],
    )
):
    x = range(len(r["counts"][i]))
    ax.bar(x, r["counts"][i], width=0.8, color=[grey, blue][i % 2])
    ax.grid(axis="y", alpha=0.15)
    ax.set_title(f"{label}    ·    mean {r['means'][i]:.2f}", fontsize=11, loc="left")
    ax.set_xticks(x, [f"{r['start']+j}–{r['start']+j+1}" for j in x])
    ax.set_yticks(range(0, 6))
    if not i % 2:
        ax.set_ylabel("Samples")
fig.supxlabel("Signal range  ·  includes the lower end only", fontsize=11)
save(fig, "readings.png")

# Use one count scale for all cutoffs, with explicit labels for the zero adjusted counts.
fig, axes = plt.subplots(
    1, 2, figsize=(12, 4.4), layout="constrained", gridspec_kw={"wspace": 0.07}
)
a, b = axes
a.bar(
    [i * 0.05 + 0.025 for i in range(20)],
    report["bins"],
    width=0.045,
    color=[blue] + [grey] * 19,
)
a.set(xlim=(0, 1), xlabel="Unadjusted p-value", ylabel="Measurements")
a.set_title("How many tests fell in each range?", loc="left", pad=14)
a.text(
    0.026,
    report["bins"][0] + 55,
    str(report["bins"][0]),
    ha="center",
    color=blue,
    fontsize=10,
)
a.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
a.grid(axis="y", alpha=0.17)
b.set_title("What passed each cutoff?", loc="left", pad=14)
b.set(xlim=(0, 1780), xlabel="Measurements passing the first check")
b.grid(axis="x", alpha=0.17)
b.barh(range(4), [item["raw"] for item in report["results"]], color=blue, height=0.5)
b.set_yticks(range(4), [str(item["level"]) for item in report["results"]])
b.invert_yaxis()
for i, item in enumerate(report["results"]):
    b.text(item["raw"] + 24, i, f"{item['raw']:,}", va="center", weight="bold")
b.set_xticks([0, 500, 1000, 1500])
fig.supxlabel(
    "After adjusting for all 32,016 tests, zero measurements passed at any of these cutoffs.",
    fontsize=12,
    color=teal,
)
save(fig, "chart.png")
