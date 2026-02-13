#!/usr/bin/env python3
"""
JAK2 gene score inference CLI.

Usage:
  python run_JAK2_inference.py --input 指标表.csv --output 结果.csv [--id-col pid]
  python run_JAK2_inference.py --input 指标表.xlsx --output 结果.xlsx
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from JAK2_predictor import JAK2Predictor


def _get_script_dir() -> Path:
    """Return script directory; when frozen (PyInstaller), use extraction dir."""
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)
    return Path(__file__).parent


def load_column_mapping(mapping_path: Path) -> dict:
    """Load column mapping from JSON. Returns None if file not found."""
    if not mapping_path.exists():
        return None
    with open(mapping_path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(
        description="JAK2 gene score calculator. Input: CSV or Excel with lab/clinical features."
    )
    parser.add_argument("--input", "-i", required=True, help="Input CSV or Excel file")
    parser.add_argument("--output", "-o", required=True, help="Output CSV or Excel file")
    parser.add_argument(
        "--id-col",
        default="pid",
        help="ID column name (default: pid)",
    )
    parser.add_argument(
        "--artifacts-dir",
        default=None,
        help="Path to artifacts directory (default: ./artifacts)",
    )
    args = parser.parse_args()

    script_dir = _get_script_dir()
    artifacts_dir = args.artifacts_dir or str(script_dir / "artifacts")
    mapping_path = script_dir / "column_mapping.json"

    if not Path(artifacts_dir).exists():
        print(f"Error: Artifacts directory not found: {artifacts_dir}")
        print("Run train_and_export_JAK2.py first to generate artifacts.")
        sys.exit(1)

    # Load predictor
    predictor = JAK2Predictor(model_dir=artifacts_dir)
    column_mapping = load_column_mapping(mapping_path)

    # Load input
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {input_path}")
        sys.exit(1)

    if input_path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(input_path)
    else:
        df = pd.read_csv(input_path)

    print(f"Loaded {len(df)} rows from {input_path}")

    # Predict
    result = predictor.predict(df, id_col=args.id_col, column_mapping=column_mapping)

    # Save output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() in (".xlsx", ".xls"):
        result.to_excel(output_path, index=False)
    else:
        result.to_csv(output_path, index=False)

    print(f"Saved {len(result)} rows with JAK2_score to {output_path}")
    print("Done.")


if __name__ == "__main__":
    main()
