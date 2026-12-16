"""Compute a balanced two-factor interaction test from group summaries."""

import csv, json, math
from pathlib import Path
from scipy.special import stdtr

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "results"


def adjust(ps):
    # Benjamini–Hochberg adjusted p-values in the original row order.
    order = sorted(range(len(ps)), key=ps.__getitem__)
    result = [0] * len(ps)
    bound = 1
    for j in reversed(range(len(ps))):
        i = order[j]
        bound = min(bound, ps[i] * len(ps) / (j + 1))
        result[i] = bound
    return result


def interaction(means, ss):
    # The contrast uses four means of 12 observations and 48 - 4 residual degrees of freedom.
    a, b, c, d = means
    diff = (d - c) - (b - a)
    se = math.sqrt((ss / 44) * (4 / 12))
    return diff, float(2 * stdtr(44, -abs(diff / se)))


def main():
    rows = []
    with (ROOT / "data/groups.csv").open() as f:
        for row in list(csv.reader(f))[1:]:
            values = list(map(float, row[1:]))
            diff, p = interaction(values[:4], values[4])
            rows.append(
                dict(
                    row=int(row[0]),
                    means=values[:4],
                    diff=diff,
                    p=p,
                    se=math.sqrt(values[4] / 132),
                )
            )
    ps = [r["p"] for r in rows]
    qs = adjust(ps)
    for r, q in zip(rows, qs):
        r["q"] = q
    rows.sort(key=lambda r: r["p"])
    OUT.mkdir(exist_ok=True)
    with (OUT / "tests.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["row", "contrast", "p", "adjusted_p"])
        w.writerows((r["row"], r["diff"], r["p"], r["q"]) for r in rows)
    bins = [0] * 20
    for p in ps:
        bins[min(int(p * 20), 19)] += 1
    results = [
        dict(level=a, raw=sum(p <= a for p in ps), adjusted=sum(q <= a for q in qs))
        for a in (0.001, 0.01, 0.05, 0.1)
    ]
    # Track each comparison through the full screen, without exporting personal records.
    audit = json.loads((ROOT / "data/audit.json").read_text())
    profiles = audit.pop("examples")
    assert audit["rows"] - sum(audit["excluded"].values()) == len(rows)
    examples = {}
    for rank, r in enumerate(rows, 1):
        key = str(r["row"])
        if key in profiles:
            a, b, c, d = r["means"]
            examples[r["row"]] = dict(
                **r, **profiles[key], rank=rank, men=b - a, women=d - c
            )
    # Give both the raw p-value and the allowed value at each inspected rank.
    # BH accepts the whole prefix ending at the LAST passing rank.

    for res in results:
        passing = max(
            (
                i
                for i, r in enumerate(rows, 1)
                if r["p"] <= res["level"] * i / len(rows)
            ),
            default=0,
        )
        assert passing == res["adjusted"]

    report = dict(
        audit=audit,
        coverage=json.loads((OUT / "full-check.json").read_text()),
        ranks=[
            dict(rank=i, p=rows[i - 1]["p"], row=rows[i - 1]["row"])
            for i in [1, 2, 3, 7, 84, 597, 1471, 16008, len(rows)]
        ],
        n=len(rows),
        bins=bins,
        results=results,
        examples=[examples[i] for i in (15089, 7192, 30369, 30478, 26590)],
    )
    (OUT / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(len(rows), results, rows[0])


if __name__ == "__main__":
    main()
