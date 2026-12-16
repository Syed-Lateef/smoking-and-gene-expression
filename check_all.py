"""Compare the annotated subset with a full-file interaction test. Export totals only."""

import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
from scipy.special import fdtrc
from analyse import OUT, adjust, interaction


def audit(path):
    # Verify the exact classroom extract and column order before testing.
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if sha != "64a5c3ec1b0a2e4e3851482a8a5e712e8140d4085675ce395a31967be667d32e":
        raise ValueError("Expected the original GeneSpring course table")
    with open(path, encoding="utf-8-sig") as f:
        rows = csv.reader(f, delimiter="\t")
        header = next(rows)
        samples = header[1:49]
        assert len(set(samples)) == 48
        groups = [("_".join(s.split("_")[1:3])[:4]).lower() for s in samples]
        assert groups == sum(
            ([label] * 12 for label in ["m_ns", "m_sm", "f_ns", "f_sm"]), []
        )
        matrix = []
        annotated = []
        symbols = []
        for row in rows:
            matrix.append([float(v) for v in row[1:49]])
            annotated.append(bool(row[49].strip()))
            symbols.append(row[49].strip())
    x = np.asarray(matrix)
    assert np.isfinite(x).all()
    # Fit the additive and four-group models separately by least squares.
    sex = np.repeat([0, 0, 1, 1], 12)
    exposure = np.repeat([0, 1, 0, 1], 12)
    design = np.column_stack((np.ones(48), sex, exposure, sex * exposure))

    def rss(cols):
        model = design[:, :cols]
        residual = x.T - model @ np.linalg.lstsq(model, x.T, rcond=None)[0]
        return np.sum(residual**2, axis=0)

    reduced, full = rss(3), rss(4)
    valid = full > 5e-10
    fstat = 44 * np.maximum(0, reduced[valid] - full[valid]) / full[valid]
    p = fdtrc(1, 44, fstat)
    labelled = np.array(annotated)[valid]
    # Check against the original contrast calculation using unrounded means.
    equivalent = [
        interaction(row.reshape(4, 12).mean(axis=1), ss)[1]
        for row, ss in zip(x[valid], full[valid])
    ]
    np.testing.assert_allclose(p, equivalent, atol=2e-6)

    def counts(values):
        return dict(
            tested=len(values),
            raw=int(sum(values <= 0.05)),
            adjusted=int(sum(np.asarray(adjust(values)) <= 0.05)),
        )

    # Count exact symbol coverage only. A gene may have several probes.
    available = set(np.array(symbols)[valid])
    lists = {}
    for filename, label in [
        ("DNARepair1", "DNA repair"),
        ("FreeRadicalResponse", "Free radical response"),
        ("NKCellCytotoxicity", "Natural killer cell activity"),
        ("XenobioticMetabolism1", "Processing foreign compounds"),
    ]:
        source = Path(path).with_name(filename + ".txt")
        if not source.exists():
            raise FileNotFoundError(
                "Keep the four course reference lists beside the table"
            )
        names = {v.strip() for v in source.read_text().splitlines()[2:] if v.strip()}
        lists[label] = dict(total=len(names), present=len(names & available))
    return dict(
        lists=lists,
        rows=len(x),
        samples=len(samples),
        excluded=int(sum(~valid)),
        all=counts(p),
        annotated=counts(p[labelled]),
    )


if __name__ == "__main__":
    result = audit(sys.argv[1])
    OUT.mkdir(exist_ok=True)
    print(result)
    (OUT / "full-check.json").write_text(json.dumps(result, indent=2) + "\n")
