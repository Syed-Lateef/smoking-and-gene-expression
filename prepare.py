"""Reduce already normalised public course measurements to anonymous group statistics."""

import csv, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def prepare(path):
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
                continue
            values = list(map(float, row[1:49]))
            if not all(math.isfinite(x) for x in values):
                continue
            means = [sum(values[k] for k in g) / 12 for g in groups]
            ss = sum((values[k] - avg) ** 2 for avg, g in zip(means, groups) for k in g)
            if ss > 0:
                out.writerow([i, *[round(v, 9) for v in means], round(ss, 9)])


if __name__ == "__main__":
    prepare(sys.argv[1])
