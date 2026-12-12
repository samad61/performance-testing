#!/usr/bin/env python3

import csv
import json
import os
import sys
from pathlib import Path


# ==========================================
# Configuration
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
STATE_FILE = DATA_DIR / "column-state.json"


# ==========================================
# Locate CSV file automatically
# ==========================================

def find_csv_file():

    if not DATA_DIR.exists():
        raise FileNotFoundError(
            f"Data directory not found: {DATA_DIR}"
        )

    csv_files = sorted(DATA_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in: {DATA_DIR}"
        )

    if len(csv_files) > 1:
        print("Multiple CSV files found:")
        for file in csv_files:
            print(f" - {file.name}")

        raise RuntimeError(
            "Multiple CSV files found. "
            "Configure the intended CSV file explicitly."
        )

    return csv_files[0]


# ==========================================
# Read CSV headers
# ==========================================

def load_csv_columns(csv_file):

    with csv_file.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)
        headers = next(reader, None)

    if not headers:
        raise ValueError("CSV file is empty.")

    columns = [
        column.strip()
        for column in headers
        if column.strip()
    ]

    if not columns:
        raise ValueError("No valid CSV columns found.")

    return columns


# ==========================================
# Load column state
# ==========================================

def load_column_state():

    if not STATE_FILE.exists():
        return {"used_columns": []}

    with STATE_FILE.open(
        "r",
        encoding="utf-8"
    ) as file:

        state = json.load(file)

    if not isinstance(state, dict):
        raise ValueError("Invalid column-state.json.")

    used_columns = state.get("used_columns", [])

    if not isinstance(used_columns, list):
        raise ValueError("Invalid used_columns format.")

    return state


# ==========================================
# Select next unused column
# ==========================================

def select_next_column(columns, used_columns):

    used = set(used_columns)

    for column in columns:

        if column not in used:
            return column

    raise RuntimeError(
        "All CSV columns have already been used."
    )


# ==========================================
# Export GitHub Actions output
# ==========================================

def write_github_output(column):

    github_output = os.environ.get("GITHUB_OUTPUT")

    if not github_output:
        raise RuntimeError(
            "GITHUB_OUTPUT environment variable is missing."
        )

    with open(
        github_output,
        "a",
        encoding="utf-8"
    ) as output:

        output.write(f"column={column}\n")


# ==========================================
# Main
# ==========================================

def main():

    print("======================================")
    print(" AWS QA CSV Column Selection")
    print("======================================")

    print(f"Repository: {BASE_DIR}")
    print(f"Data directory: {DATA_DIR}")

    # Locate CSV
    csv_file = find_csv_file()

    print(f"CSV file found: {csv_file.name}")

    # Load CSV columns
    columns = load_csv_columns(csv_file)

    print(f"Total CSV columns: {len(columns)}")

    # Load state
    state = load_column_state()

    used_columns = state.get("used_columns", [])

    print(f"Previously used: {len(used_columns)}")

    # Select next column
    selected_column = select_next_column(
        columns,
        used_columns
    )

    # Export output
    write_github_output(selected_column)

    print("--------------------------------------")
    print(f"Selected column: {selected_column}")
    print("GitHub Actions output successfully updated.")
    print("--------------------------------------")

    print("Column selection completed successfully.")


if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
