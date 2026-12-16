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
