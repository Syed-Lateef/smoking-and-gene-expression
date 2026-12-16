"""Reduce already normalised public course measurements to anonymous group statistics."""

import csv, math, sys, json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def prepare(path):
    # Keep only grouped counts for the five examples shown in the explainer.
    excluded = Counter()
    examples = {}
    with open(path, encoding="utf-8-sig") as source, (ROOT / "data/groups.csv").open(
        "w", newline=""
    ) as dest:
        reader = csv.reader(source, delimiter="\t")
        header = next(reader)
        labels = [
            s.split("_")[1].lower() + s.split("_")[2][:2].lower() for s in header[1:49]
        ]
        groups = [
            [i for i, v in enumerate(labels) if v == key]
            for key in ("mns", "msm", "fns", "fsm")
        ]
        assert [len(g) for g in groups] == [12] * 4
        out = csv.writer(dest, lineterminator="\n")
        out.writerow(
            ["row", "men_non", "men_smoke", "women_non", "women_smoke", "within_ss"]
        )
        for i, row in enumerate(reader, 1):
            if not row[49].strip():
                excluded["missing_symbol"] += 1
                continue
            try:
                values = list(map(float, row[1:49]))
            except ValueError:
                excluded["missing_reading"] += 1
                continue
            if not all(math.isfinite(x) for x in values):
                excluded["missing_reading"] += 1
                continue
            means = [sum(values[k] for k in g) / 12 for g in groups]
            ss = sum((values[k] - avg) ** 2 for avg, g in zip(means, groups) for k in g)
            if round(ss, 9) <= 0:
                excluded["constant"] += 1
                continue
            if i in (15089, 7192, 30369, 30478, 26590):
                # A common bin width within each example lets readers compare the four groups.
                start = math.floor(min(values))
                stop = math.floor(max(values)) + 1
                counts = []
                for g in groups:
                    bins = [0] * (stop - start)
                    for k in g:
                        bins[math.floor(values[k]) - start] += 1
                    counts.append(bins)
                examples[i] = dict(
                    symbol=row[49], probe=row[0], start=start, counts=counts
                )

            out.writerow([i, *[round(v, 9) for v in means], round(ss, 9)])

    audit = dict(rows=i, group_size=12, excluded=excluded, examples=examples)
    (ROOT / "data/audit.json").write_text(json.dumps(audit, indent=2) + "\n")


if __name__ == "__main__":
    prepare(sys.argv[1])
