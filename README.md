# Smoking and gene expression · which differences hold up?

Suppose a measurement is higher among smokers than non-smokers. Is that difference similar in both groups of men and women? With thousands of measurements, how often might an apparently interesting result happen by chance?

## Data

The source is the normalised GeneSpring table from my IISc coursework for [NCBI GEO study GSE47415](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE47415). The course file contains 48 sample columns in four groups of 12. Of 41,093 measurement rows, 9,072 lacked a gene symbol and five more had no usable variation or incomplete numeric data. That left **32,016 measurements**, not necessarily 32,016 distinct genes.

[prepare.py](prepare.py) reduces the local normalised file to [group statistics](data/groups.csv). Each row holds an index, four means and the sum of squared deviations within groups. No subject identifiers or individual readings are included. To recreate this input from the course export, run `python prepare.py "Raw Data_GeneSpring.txt"`. The included summaries are sufficient for the analysis.

## Method

1. Subtract the non-smoker mean from the smoker mean separately for men and women.
2. Subtract the first difference from the second. This is the interaction in a balanced two-factor ANOVA. A shared change cancels out.
3. Divide by the standard error, `sqrt((within_ss / 44) × (4 / 12))`. [analyse.py](analyse.py) uses SciPy only for the Student t distribution tail. The squared statistic has the corresponding F distribution with 1 and 44 degrees of freedom.
4. Account for the number of comparisons using a Benjamini–Hochberg adjustment implemented from the sorted p-values.

![Unadjusted p-values](results/chart.png)

## Results

| Threshold | Before adjustment | After adjustment |
|---|---:|---:|
| 0.001 | 7 | 0 |
| 0.01 | 84 | 0 |
| 0.05 | 597 | 0 |
| 0.10 | 1,471 | 0 |

At 0.05, **none of the 597 initial hits passed the multiple-testing check**. The data did not give clear evidence of a different smoking association between the two groups under this test. That does not rule out a shared association, smaller differences, or effects hidden by noise. The comparison assumes independent samples with similar within-group variation. It is observational, without adjustment for other covariates.

[All test statistics](results/tests.csv) · [Distribution, counts and selected rows](results/report.json)

## Reproduce the analysis

From this repository with Python 3.11 or newer, use a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python analyse.py
python -m unittest -v
python plot.py
```

The analysis writes the numbers to `results/`. The plotting script reads those numbers and redraws the figure.
