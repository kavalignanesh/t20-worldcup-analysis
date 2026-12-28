"""Run the T20 sample analysis locally and save summaries and charts."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {"player", "team", "runs", "balls", "wickets"}
PROJECT_DIR = Path(__file__).resolve().parent


def analyze(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, pd.Series]]:
    """Validate the input and calculate player and team summaries."""
    missing = REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if frame.empty:
        raise ValueError("The input dataset is empty.")

    result = frame.copy()
    for column in ("player", "team"):
        result[column] = result[column].astype("string").str.strip()
        if result[column].isna().any() or result[column].eq("").any():
            raise ValueError(f"{column.title()} names must not be blank.")
    for column in ("runs", "balls", "wickets"):
        result[column] = pd.to_numeric(result[column], errors="coerce")
    numeric = result[["runs", "balls", "wickets"]]
    if numeric.isna().any().any() or not np.isfinite(numeric.to_numpy(dtype=float)).all():
        raise ValueError("Runs, balls, and wickets must contain finite numeric values.")
    if (numeric % 1 != 0).any().any():
        raise ValueError("Runs, balls, and wickets must be whole numbers.")
    if (numeric < 0).any().any():
        raise ValueError("Runs, balls, and wickets cannot be negative.")
    if (result["balls"] <= 0).any():
        raise ValueError("Every row must have more than zero balls for strike rate.")
    result["strike_rate"] = result["runs"] / result["balls"] * 100

    summaries = {
        "player_runs": result.groupby("player")["runs"].sum().sort_values(ascending=False),
        "player_wickets": result.groupby("player")["wickets"].sum().sort_values(ascending=False),
        "team_runs": result.groupby("team")["runs"].sum().sort_values(ascending=False),
    }
    return result, summaries


def run_analysis(input_path: Path, output_dir: Path) -> dict[str, Path]:
    frame = pd.read_csv(input_path)
    result, summaries = analyze(frame)
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs = {}
    for name, series in summaries.items():
        output = output_dir / f"{name}.csv"
        series.rename(name).to_csv(output, index_label="name")
        outputs[name] = output

        figure, axis = plt.subplots(figsize=(10, 5))
        series.sort_values().plot(kind="barh", ax=axis, color="#3b82f6")
        axis.set_title(name.replace("_", " ").title())
        axis.set_xlabel("Total")
        figure.tight_layout()
        chart = output_dir / f"{name}.png"
        figure.savefig(chart, dpi=150)
        plt.close(figure)
        outputs[f"{name}_chart"] = chart

    strike_rate_chart = output_dir / "strike_rate_distribution.png"
    figure, axis = plt.subplots(figsize=(8, 5))
    result["strike_rate"].plot(kind="hist", bins=10, ax=axis, color="#f59e0b")
    axis.set_title("Strike Rate Distribution")
    axis.set_xlabel("Strike rate")
    figure.tight_layout()
    figure.savefig(strike_rate_chart, dpi=150)
    plt.close(figure)
    outputs["strike_rate_chart"] = strike_rate_chart
    return outputs


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze the included T20 sample CSV.")
    parser.add_argument("--input", type=Path, default=PROJECT_DIR / "t20_dataset.csv")
    parser.add_argument("--output", type=Path, default=PROJECT_DIR / "reports")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        outputs = run_analysis(args.input, args.output)
    except (OSError, pd.errors.ParserError, ValueError) as error:
        print(f"Analysis failed: {error}")
        return 1
    print(f"Analyzed {args.input}")
    for output in outputs.values():
        print(f"Saved {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
