import unittest, csv, json
from scipy.stats import f as fisher
from analyse import adjust, interaction, ROOT


class Study(unittest.TestCase):
    def test_adjustment(self):
        for v, y in zip(adjust([0.02, 0.5, 0.001, 0.03]), [0.04, 0.5, 0.004, 0.04]):
            self.assertAlmostEqual(v, y)

    def test_interaction(self):
        self.assertEqual(interaction([1, 2, 3, 4], 44), (0, 1))
        diff, p = interaction([1, 2, 3, 5], 44)
        self.assertEqual(diff, 1)
        self.assertAlmostEqual(p, fisher.sf(3, 1, 44))

    def test_full_screen(self):
        with (ROOT / "data/groups.csv").open() as f:
            rows = list(csv.reader(f))[1:]
        ps = [interaction(list(map(float, r[1:5])), float(r[5]))[1] for r in rows]
        self.assertEqual(len(ps), 32016)
        self.assertEqual(sum(p <= 0.05 for p in ps), 597)
        self.assertEqual(sum(p <= 0.05 for p in adjust(ps)), 0)
        self.assertEqual(
            sum(json.loads((ROOT / "results/report.json").read_text())["bins"]), len(ps)
        )

    def test_audit_and_distributions(self):
        r = json.loads((ROOT / "results/report.json").read_text())
        a = r["audit"]
        self.assertEqual(a["rows"] - sum(a["excluded"].values()), r["n"])
        for example in r["examples"]:
            self.assertEqual(len(example["counts"]), 4)
            for bins, mean in zip(example["counts"], example["means"]):
                self.assertEqual(sum(bins), 12)
                lower = sum((example["start"] + j) * k for j, k in enumerate(bins)) / 12
                self.assertTrue(lower <= mean < lower + 1)

    def test_examples_match_source_and_ranks(self):
        r = json.loads((ROOT / "results/report.json").read_text())
        with (ROOT / "results/tests.csv").open() as source:
            tests = list(csv.DictReader(source))
        with (ROOT / "data/groups.csv").open() as source:
            groups = {
                int(row[0]): list(map(float, row[1:]))
                for row in list(csv.reader(source))[1:]
            }
        for e in r["examples"]:
            self.assertEqual(groups[e["row"]][:4], e["means"])
            self.assertAlmostEqual(e["women"] - e["men"], e["diff"])
            self.assertAlmostEqual(e["se"] ** 2, groups[e["row"]][-1] / 132)
        for e in r["examples"] + r["ranks"]:
            row = tests[e["rank"] - 1]
            self.assertEqual(int(row["row"]), e["row"])
            self.assertAlmostEqual(float(row["p"]), e["p"])

    def test_all_cutoffs_against_scipy(self):
        from scipy.stats import false_discovery_control

        r = json.loads((ROOT / "results/report.json").read_text())
        with (ROOT / "results/tests.csv").open() as source:
            rows = list(csv.DictReader(source))
        ps = [float(row["p"]) for row in rows]
        corrected = false_discovery_control(ps, method="bh")
        self.assertLess(
            max(abs(x - float(row["adjusted_p"])) for x, row in zip(corrected, rows)),
            1e-12,
        )
        for check in r["results"]:
            self.assertEqual(sum(x <= check["level"] for x in ps), check["raw"])
            self.assertEqual(sum(corrected <= check["level"]), check["adjusted"])


class CoverageCheck(unittest.TestCase):
    def test_full_file_and_subset(self):
        import json
        from pathlib import Path

        report = json.loads((Path(__file__).parent / "results/report.json").read_text())
        c = report["coverage"]
        self.assertEqual(c["samples"], 4 * report["audit"]["group_size"])
        self.assertEqual(c["all"]["tested"] + c["excluded"], c["rows"])
        self.assertEqual(c["annotated"]["tested"], report["n"])
        self.assertEqual(
            c["annotated"]["raw"],
            next(r["raw"] for r in report["results"] if r["level"] == 0.05),
        )
        self.assertEqual(c["all"]["adjusted"], 0)
        self.assertEqual(len(c["lists"]), 4)
