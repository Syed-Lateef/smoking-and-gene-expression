# Smoking and Gene Expression

**Does the link between smoking and gene activity differ for men and women?**

Look at the two measurements below. For **GPR15**, smokers had higher average readings in both groups. For **AKAP5**, the pattern reversed direction. Men who smoked averaged higher readings than men who didn’t, while women who smoked averaged lower readings than women who didn’t.

![Average blood RNA signals in groups of 12. Blue represents smokers and grey represents non-smokers.](results/groups.png)

The second pattern looks striking. But we looked at **32,016 measurements**. With that many opportunities to spot a pattern, how confident should we be about any one of them?

**The short answer** is that 597 measurements stood out individually at a cutoff of 0.05. After accounting for all the tests, none met the statistical threshold. This leaves open the possibility of a similar association in both groups or differences too small to detect here.

## Does filtering by gene name matter?

The file has 41,093 data rows plus a header. Each row has **48 samples** across four groups of 12. The original coursework asks whether the smoking difference varies by sex. I checked it twice, once with gene names and once with every usable row.

| Rows tested | Probe count | Unadjusted p ≤ 0.05 | After 5% Benjamini–Hochberg correction |
|---|---:|---:|---:|
| Named only | 32,016 | 597 | 0 |
| All usable | 41,086 | 811 | 0 |

Seven rows in the full file lack within-group variation. A missing gene name alone does not prevent a test. [The independent cross-check](check_all.py) fits a model with two separate effects, then allows the smoking difference to vary by sex. The extra term reduces residual error by one degree of freedom. I compare that reduction with the remaining error per degree of freedom using F(1, 44). The p-values agree with the four-mean calculation. Neither analysis establishes that the effect is absent.

The [aggregate check](results/full-check.json) is included. The four course lists cover distinct names. Exact matches in the usable table were 121/125 for DNA repair, 29/31 for free radical response, 126/137 for natural killer cell activity and 101/113 for processing foreign compounds. Coverage alone provides no evidence of an association. With the original course file and its four reference lists in the same folder, run `python check_all.py "Raw Data_GeneSpring.txt"` before `python analyse.py` to regenerate it. No individual measurements are exported.

## Try the interactive charts

From the repository folder, run the following command and open the [local explorer](http://127.0.0.1:8000/explorer/). The charts use the included results. No additional downloads or Python packages are needed to view them.

```sh
python -m http.server 8000 --bind 127.0.0.1
```

1. **Overview** — Compare the four group averages. Switch from GPR15 to AKAP5 and watch which bars change direction.
2. **Data** — Choose any of the four groups. Each dot represents one of its 12 samples, placed in the range where its reading fell.
3. **Method** — Follow the same measurement through the subtraction, the uncertainty calculation and the statistical test. Explore the distribution of all 32,016 p-values.
4. **Results** — Change the cutoff and inspect individual ranks to see why the second check changes the answer.

## 1. What was being measured?

Think of DNA as a book of instructions. When a cell uses a gene, it produces RNA copies of that instruction. The amount of RNA is one way to estimate how active the gene is. This is called **gene expression**.

In [study GSE47415](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE47415), researchers measured RNA from blood cells using a chip called a microarray. Each spot on the chip, called a **probe**, gives a signal for a particular RNA target. A higher signal generally means more of that RNA. Several probes may refer to one gene.

The [original study by Paul and Amundson](https://pmc.ncbi.nlm.nih.gov/articles/PMC4303254/) explored several questions. My reanalysis focuses specifically on whether the difference between smokers and non-smokers varies by sex.

| Participants | Non-smokers | Smokers | Total |
|---|---:|---:|---:|
| Men | 12 | 12 | 24 |
| Women | 12 | 12 | 24 |
| Total | 24 | 24 | **48** |

Each person contributed one sample. These are comparisons between different people. We cannot follow what happened to a person after they started or stopped smoking.

## 2. What does the data look like?

I used the normalised GeneSpring export supplied for my IISc coursework. Each row describes a probe. Its 48 sample columns hold signal readings. The file also includes the probe identifier and a gene label where available.

![Distribution of GPR15 signal levels by group. Each panel counts 12 samples.](results/readings.png)

For example, among the 12 men who smoked, **five** had a GPR15 signal between 6 and 7 and **three** had a signal between 7 and 8. The group average was 6.31. I calculated it from the original readings before grouping them into ranges. The numbers are normalised signal units, not percentages or measures of disease risk.

### How I prepared the data

| Step | Rows removed | Rows left |
|---|---:|---:|
| Read the original table | — | 41,093 |
| Remove rows without a gene label | 9,072 | 32,021 |
| Remove rows where all readings were identical | 5 | **32,016** |

[prepare.py](prepare.py) verifies the four groups of 12 and checks the readings are numeric and finite. A constant row has no variation from which to estimate uncertainty. Each remaining probe contributes one test, so **32,016 counts measurements, not distinct genes**.

The [group table](data/groups.csv) stores the original row number, four means and a measure of within-group variation called `within_ss`. The [audit](data/audit.json) stores the cleaning counts and grouped signal ranges for five examples. The repository includes no participant identifiers or individual records.

## 3. How do we compare two gaps?

Take GPR15, row 15,089. First subtract the non-smoker average from the smoker average within each group.

| Group | Non-smokers | Smokers | Gap |
|---|---:|---:|---:|
| Men | 5.373 | 6.315 | +0.942 |
| Women | 4.953 | 6.298 | +1.345 |

The difference between the gaps is **1.345 − 0.942 ≈ 0.403** signal units. Calculations use unrounded means.

Imagine both groups had a gap of exactly one unit. The difference between the two gaps would be zero, even though the smokers averaged higher readings in both groups. That distinction is the point of the **interaction test**.

### How large is the gap compared with the uncertainty?

A few unusually high or low readings can move an average when each group contains only 12 people. The **standard error** estimates how much the difference between gaps would vary across repeated samples. For GPR15 it was 0.626 units. The observed difference was only 0.403 ÷ 0.626 ≈ **0.64 standard errors** from zero.

A **p-value** asks how often we would see a difference at least this extreme if the underlying gaps were equal and the model assumptions held. A small value flags an unusual result under those assumptions. It cannot tell us the probability that smoking caused a change.

| Probe label | Men’s gap | Women’s gap | Women’s gap − men’s gap | Raw p-value | Rank out of 32,016 |
|---|---:|---:|---:|---:|---:|
| GPR15 | +0.94 | +1.34 | +0.40 | 0.523105 | 12,529 |
| FAM95A | −0.33 | +0.44 | +0.77 | 0.000111 | 1 |
| AKAP5 | +1.22 | −2.09 | −3.31 | 0.000131 | 2 |
| LPAR2 | −0.37 | +0.64 | +1.01 | 0.000302 | 3 |
| TAGAP | +0.02 | +0.25 | +0.23 | 0.626301 | 16,009 |

I chose GPR15 to illustrate a shared direction, the three smallest p-values to examine the strongest leads, and TAGAP as a comparison near the middle of the ranking. These examples were selected to teach the calculation. They are not independently confirmed findings.

**Why does FAM95A rank ahead of AKAP5?** Its difference is smaller, but its standard error is also much smaller, 0.180 versus 0.790. Relative to their uncertainty, the two differences are about 4.25 and 4.19 standard errors from zero respectively.

<details>
<summary>See the calculation used in Python</summary>

For each reading I squared its distance from its own group mean. Summing those distances gives `within_ss`. Fitting four group means to 48 observations leaves 44 degrees of freedom.

```text
gap_men   = men_smoke − men_non
gap_women = women_smoke − women_non
contrast  = gap_women − gap_men
SE        = sqrt((within_ss / 44) × (4 / 12))
t         = contrast / SE
```

[analyse.py](analyse.py) computes a two-sided p-value from a Student t distribution with 44 degrees of freedom. Squaring the statistic gives the corresponding two-way ANOVA interaction F statistic with 1 and 44 degrees of freedom. The model assumes independent samples, comparable within-group variances and approximately normal errors.

</details>

## 4. Why did 597 leads become zero?

Imagine flipping thousands of fair coins many times. Some will show surprisingly long streaks. If we only report the most remarkable streak, we hide how many chances there were to find one.

![Counts across p-value ranges and the number of measurements that passed each individual cutoff.](results/chart.png)

| Cutoff | Passed individually | Passed after adjustment |
|---:|---:|---:|
| 0.001 | 7 | 0 |
| 0.01 | 84 | 0 |
| **0.05** | **597** | **0** |
| 0.10 | 1,471 | 0 |

I used the **Benjamini–Hochberg** procedure. At 0.05, it aims to control the average proportion of false discoveries among reported findings at 5% under its assumptions. It does not tell us which individual leads are false.

1. Sort the 32,016 p-values from smallest to largest.
2. At each rank, calculate the limit as `cutoff × rank ÷ 32,016`.
3. Find the last rank whose p-value is at or below its limit. Keep that rank and every earlier one.

At rank 1, the limit was about **0.000001562**. The smallest observed p-value was **0.000110554**. The first comparison missed. That alone would not decide the result, because later ranks have larger limits. The code checked every rank. **None qualified.**

### What can we conclude?

These data did not establish that the smoking gap differed between men and women after adjustment. That does not mean smoking has no association with gene activity. A similar association in both groups would cancel out in this comparison.

Only 12 people contributed to each group. Small differences may be hard to detect. Other differences between participants, including age and the mix of blood cell types, could affect the readings. This observational analysis does not establish causation or individual health risks.

## Reproduce the analysis

Use Python 3.11 or newer from the repository folder. The prepared group statistics and audit are sufficient.

```sh
python -m pip install -r requirements.txt
python analyse.py
python -m unittest -v
python plot.py
```

- [All 32,016 comparisons](results/tests.csv) contain the original row number, difference between gaps, raw p-value and adjusted p-value.
- [The explorer report](results/report.json) supplies the chart counts, five examples, inspected ranks and thresholds.
- [The tests](test_analysis.py) check the group counts, calculations and rankings. They compare every adjusted p-value with SciPy’s implementation.
- [The plotting script](plot.py) regenerates the three figures from the report. The [interactive explorer](explorer/index.html) reads that same report.

If you have an authorised copy of the original course export, run `python prepare.py "Raw Data_GeneSpring.txt"` before the commands above to rebuild the group table and audit.
