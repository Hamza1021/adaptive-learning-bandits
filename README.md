# Adaptive Learning in Stationary and Non-Stationary Financial Environments

A computational research project from the **Advanced Seminar in Quantitative Economic Research** at the Technical University of Munich (TUM). This repository investigates how multi-armed bandit strategies adapt to uncertain and changing asset-return distributions, and how performance depends on the number of available actions, the time horizon, and feedback structure.

## Research question

How do exploration–exploitation strategies perform when the reward distribution is either stable or changing over time? The experiments evaluate adaptive decisions on synthetic financial return panels with controlled distributional assumptions. They compare Upper Confidence Bound (UCB) variants and Thompson Sampling, and include a Follow-the-Leader baseline in selected settings.

## Experimental design

At each time step, a learning policy selects one asset. In the bandit-feedback setting, it observes only the chosen asset's realised return. In the stationary full-feedback experiment, it also observes all asset returns **after** making its choice. Simulated return panels are reused across algorithms within each experiment.

| Environment | Panels (full run) | Assets per panel | Reward process |
| --- | ---: | ---: | --- |
| Stationary | 600 | 3–10 | Independent Gaussian returns with fixed asset-specific means and standard deviations |
| Synchronous non-stationary | 600 | 3–20 | Shared regime-change clock, asset-specific mean shifts and sinusoidal drift |
| Asynchronous non-stationary | 600 | 3–19 | Asset-specific regime-change clocks and sinusoidal drift |

Each panel has 3,000–8,000 simulated trading days. In the full experiment, regime lengths range from 600 to 2,000 days, with sinusoidal periods of 500–2,000 days. The simulation seed is 42; the benchmark seeds are 2025 (stationary and asynchronous) and 2026 (synchronous). The original window-size range is 50–250 observations per arm, and the shared confidence parameter ranges from 0.01 to 0.20.

## Methods

- **UCB1:** empirical mean plus an exploration bonus.
- **Gaussian UCB:** empirical mean and estimated variance with a Gaussian confidence quantile.
- **Gaussian KL-UCB variant:** a variance-dependent exploration index.
- **Bayesian UCB variant:** an upper quantile using a normal approximation.
- **Thompson Sampling:** sampling from a normal distribution parameterised by observed rewards and observation counts.
- **Follow-the-Leader (FTL):** greedy selection by empirical mean, included in the asynchronous bandit-feedback and stationary full-feedback experiments.

The repository preserves the original seminar implementations, including their sliding-window and normal-approximation conventions. These are experimental variants rather than a claim that every implementation exactly reproduces a canonical algorithm or a theoretically calibrated financial-return model. In the partial-feedback experiments, each deque retains the most recent *observations of that arm*, rather than expiring observations according to a shared global clock.

## Repository structure

| File | Purpose |
| --- | --- |
| [`01_stationary_environment.ipynb`](01_stationary_environment.ipynb) | Stationary simulator, bandit and full-feedback benchmarks, leaderboards, and regressions on action-space size and horizon |
| [`02_synchronous_environment.ipynb`](02_synchronous_environment.ipynb) | Shared-regime simulator, adaptive-policy benchmarking, and metric aggregation |
| [`03_asynchronous_environment.ipynb`](03_asynchronous_environment.ipynb) | Asset-specific regime simulator, benchmarking, and exploratory comparison with stationary performance |
| [`scripts/run_experiments.py`](scripts/run_experiments.py) | Sequential, command-line execution and reduced-scale validation |
| [`requirements.txt`](requirements.txt) | Python dependencies |

## Reproduce the experiments

Python 3.13 was used for the reduced-scale verification of this packaged version. Python 3.12 or 3.13 is recommended for the pinned dependencies. All return panels are generated locally; no external dataset, API key, or proprietary market data is needed.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**Quick verification** (eight panels per environment, 80–120 days each, and shorter non-stationary regimes):

```bash
python scripts/run_experiments.py --smoke
```

This executes all three notebooks, including the aggregate metrics, leaderboards and regressions. It checks the expected dimensions of the four wide metric tables, finite numerical values, unique panel identifiers, environment-specific file selection and non-negative hindsight regret. Temporary smoke-test outputs are removed automatically. To keep them, use `--smoke --output-dir results-smoke`.

**Full seminar configuration:**

```bash
python scripts/run_experiments.py --output-dir results
```

The full run creates 1,800 synthetic panels and evaluates multiple algorithms over millions of time steps; it may require substantial computation and disk space. Use a new or empty output directory to avoid mixing experiments. The repository excludes generated CSV files from version control.

**Interactive notebooks:**

```bash
jupyter lab
```

Open the notebooks from the repository root in numeric order and run all cells. The asynchronous cross-environment comparisons require outputs from the stationary notebook. All notebooks use the same `results/` directory by default; `BANDIT_OUTPUT_DIR` can override it. Use a fresh directory for each run. The full-feedback and non-stationary output files have distinct suffixes.

## Evaluation and outputs

The notebooks compute the following metrics for each panel and algorithm:

| Metric | Meaning |
| --- | --- |
| Total return | Sum of selected daily returns; not a compounded portfolio return |
| Sharpe ratio | Mean selected daily return divided by its standard deviation; unannualised, with no risk-free-rate adjustment |
| Cumulative regret | Sum of differences between the best realised asset return at each step and the selected return (a hindsight benchmark) |
| Cumulative regret prime | Cumulative difference from the highest empirical asset mean over the panel |
| Time to optimal | First step after which the empirically best-average arm is always selected; the original convention returns the horizon if no earlier permanent selection occurs |

The per-algorithm CSV files store the simulation identifier, the shared hyperparameters, the metrics, and the empirical best-average arm. Aggregation produces panel-by-algorithm tables and per-metric winner tables. The stationary notebook fits simple OLS models to analyse how the Thompson–UCB performance difference varies with the number of arms and the horizon. The asynchronous notebook uses descriptive regressions and a robustness index to compare stationary and drifting environments.

## Interpretation and limitations

- These are simulated financial environments; results should not be read as live trading performance or investment recommendations.
- The hindsight maximum and empirical mean benchmarks are not the same as theoretical pseudo-regret against known population means.
- The stationary and asynchronous scenarios differ in asset-count ranges and other simulation characteristics. Their unadjusted differences and drift regressions are descriptive, not isolated causal estimates of the effect of drift.
- The exploratory robustness index averages absolute changes in metrics with different units and scales; it is not a scale-invariant measure. FTL has no stationary partial-feedback result and is therefore skipped in the corresponding cross-environment comparison.
- The time-to-optimal measure conflates no permanent commitment with commitment at the final step; some adaptive policies are not intended to commit permanently.
- Per-metric winner selection breaks exact ties using the first selected label; exploratory regression p-values are not adjusted for multiple comparisons.

## Reproducibility status

The supplied notebooks were reorganised for public presentation, and machine-specific paths were replaced by configurable relative paths. The stationary input search now excludes synchronous and asynchronous panels. The default simulation sizes, reward distributions, random seeds, policy implementations and metric calculations were retained. Markdown section headings, documentation, dependency specifications and a smoke-test runner were added.

All three packaged notebooks passed a reduced-scale end-to-end execution and the smoke-test assertions under Python 3.13.5. The full 1,800-panel experiment was **not rerun** for this packaging step; no full-run empirical conclusions are asserted here. See [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) for the exact verification scope.

## Academic context

Technical University of Munich — Advanced Seminar in Quantitative Economic Research.

Portfolio submission: Alhamza Abu-ragheef. The code is based on the supplied seminar notebooks. Where the seminar was collaborative, appropriate contributor attribution and permission to redistribute should be confirmed before public release. No open-source licence has been assigned by this packaging step.
