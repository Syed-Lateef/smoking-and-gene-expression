"""Redraw the README figure from the saved full-precision analysis."""

import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

out = Path(__file__).resolve().parent / "results"
r = json.loads((out / "report.json").read_text())
fig, ax = plt.subplots(figsize=(10.4, 5.7), layout="constrained")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.17)
ax.set_axisbelow(True)
ax.bar(
    [i * 0.05 + 0.025 for i in range(20)],
    r["bins"],
    width=0.046,
    color=["#db7241"] + ["#435bb9"] * 19,
)
ax.set(
    title="597 of 32,016 tests fell below 0.05 before adjustment · none after",
    xlabel="Unadjusted p-value (bins of width 0.05)",
    ylabel="Measurements",
    xlim=(0, 1),
)
fig.savefig(out / "chart.png", dpi=160, bbox_inches="tight")
