#!/usr/bin/env python3
"""Run the three seminar notebooks in dependency order, without a Jupyter server."""
import argparse
import os
from pathlib import Path
import tempfile

import nbformat

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOKS = (
    "01_stationary_environment.ipynb",
    "02_synchronous_environment.ipynb",
    "03_asynchronous_environment.ipynb",
)


def run(output_dir: Path, smoke: bool) -> None:
    output_dir = output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()):
        raise SystemExit(f"Use a new or empty output directory: {output_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    os.environ["BANDIT_OUTPUT_DIR"] = str(output_dir)
    os.environ["BANDIT_SMOKE_TEST"] = "1" if smoke else "0"
    for name in NOTEBOOKS:
        print(f"\n=== {name} ===", flush=True)
        notebook = nbformat.read(ROOT / name, as_version=4)
        nbformat.validate(notebook)
        namespace = {"__name__": "__main__"}
        for number, cell in enumerate(notebook.cells, start=1):
            if cell.cell_type == "code":
                exec(compile(cell.source, f"{name}:cell {number}", "exec"), namespace)
    print(f"\nResults: {output_dir}")


def check_smoke(output_dir: Path) -> None:
    """Verify panel counts, metric coverage and isolation across environments."""
    import pandas as pd
    import numpy as np
    expected = {
        "panel_algorithm_metrics.csv": (8, 25),
        "panel_algorithm_metrics_full_feedback.csv": (8, 30),
        "panel_algorithm_metrics_sync.csv": (8, 25),
        "panel_algorithm_metrics_async.csv": (8, 30),
    }
    for filename, shape in expected.items():
        frame = pd.read_csv(output_dir / filename, index_col=0)
        assert frame.shape == shape, (filename, frame.shape, shape)
        assert np.isfinite(frame.to_numpy()).all(), filename
        assert frame.index.is_unique, filename
        if filename.endswith("_sync.csv"):
            assert all(i.startswith("sim_env_sync_") for i in frame.index)
        elif filename.endswith("_async.csv"):
            assert all(i.startswith("sim_env_async_") for i in frame.index)
        else:
            assert all(i.split("_")[2].isdigit() for i in frame.index)
    assert len(list(output_dir.glob("sim_env_[0-9]*.csv"))) == 8
    assert len(list(output_dir.glob("sim_env_sync_*.csv"))) == 8
    assert len(list(output_dir.glob("sim_env_async_*.csv"))) == 8
    # A hindsight best-realised-return benchmark cannot yield negative regret.
    for path in output_dir.glob("*_metrics*.csv"):
        if path.name.startswith("panel_algorithm_metrics"):
            continue
        frame = pd.read_csv(path)
        assert (frame["cum_regret"] >= -1e-10).all(), path.name
    print("Smoke checks passed: panel counts, finite metrics, environment isolation and regret.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smoke", action="store_true", help="Run eight small panels per environment and validate outputs.")
    parser.add_argument("--output-dir", type=Path, help="New/empty output directory. Default: results/ for the full run; temporary directory for smoke test.")
    args = parser.parse_args()
    if args.smoke and args.output_dir is None:
        with tempfile.TemporaryDirectory(prefix="bandit-smoke-") as temp:
            folder = Path(temp)
            run(folder, True)
            check_smoke(folder)
    else:
        folder = args.output_dir or ROOT / "results"
        run(folder, args.smoke)
        if args.smoke:
            check_smoke(folder)


if __name__ == "__main__":
    main()
