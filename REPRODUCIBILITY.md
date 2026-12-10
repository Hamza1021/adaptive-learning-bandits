# Reproducibility and packaging notes

## Verification environment

- Python 3.13.5
- NumPy 2.3.5
- pandas 2.2.3
- SciPy 1.17.0
- statsmodels 0.14.6
- nbformat 5.10.4

Command: `python scripts/run_experiments.py --smoke`

Result: passed. Every original executable section of the three notebooks ran successfully using the reduced-size configuration. Twenty original code cells were retained, with portability and smoke-test adjustments. The smoke-test settings shorten horizons and regime periods, so the resulting numerical scores and regressions are not seminar results.

| Output table | Expected and observed dimensions |
| --- | --- |
| Stationary, partial feedback | 8 × 25 |
| Stationary, full feedback | 8 × 30 |
| Synchronous, partial feedback | 8 × 25 |
| Asynchronous, partial feedback | 8 × 30 |

The table dimensions count panels as rows and algorithm–metric pairs as columns. All four tables passed finite-value and unique-panel checks. All saved per-algorithm metric files had non-negative realised hindsight regret (up to numerical tolerance). No full-scale benchmark has been run as part of this packaging.

## Changes to the supplied notebooks

| Original file | Repository file |
| --- | --- |
| Stationary_Environment.ipynb | 01_stationary_environment.ipynb |
| No_Stationary_Sync_Env.ipynb | 02_synchronous_environment.ipynb |
| Non_Stationary_Async_Env.ipynb | 03_asynchronous_environment.ipynb |

- Removed machine-specific local file paths, author placeholders and an orphaned citation marker in a code docstring.
- Configured a common output directory and ensured it can be created with missing parent directories.
- Restricted stationary simulation input matching to `sim_env_[0-9]*.csv` in both feedback experiments.
- Made the stationary asset-count cycle robust to a reduced or non-divisible number of panels; the original 600-panel cycle is unchanged.
- Added optional smoke-test settings, activated by the command-line runner.
- Corrected the documented count of admissible synchronous asset counts (3–20 inclusive means 18 values).
- Clarified the two-sided alternative in one stationary regression docstring to match the implemented test and sign convention.
- Added Markdown headings and standard Jupyter kernel metadata; cleared outputs.

No new policy algorithm was introduced. The benchmark implementation, metric definitions, default parameters and exploratory statistical comparisons have otherwise been retained.
