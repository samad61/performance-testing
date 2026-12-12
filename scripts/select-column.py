
#!/usr/bin/env python3

import csv
import json
import os
import sys
from pathlib import Path


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "data" / "test-data.csv"
STATE_FILE = BASE_DIR / "data" / "column-state.json"


# --------------------------------------------------
# Load CSV column names
# --------------------------------------------------

def load_csv_columns():

    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"CSV file not found: {CSV_FILE}"
        )

    with CSV_FILE.open(
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file)

        headers = next(reader, None)

        if not headers:
            raise ValueError("CSV file is empty or has no header.")

        columns = [
            column.strip()
            for column in headers
            if column.strip()
        ]

        if not columns:
            raise ValueError("No valid CSV columns found.")

        return columns


# --------------------------------------------------
# Load column state
# --------------------------------------------------

def load_column_state():

    if not STATE_FILE.exists():
        return {"used_columns": []}

    with STATE_FILE.open(
        mode="r",
        encoding="utf-8"
    ) as file:

        state = json.load(file)

    if not isinstance(state, dict):
        raise ValueError("Invalid column-state.json format.")

    used_columns = state.get("used_columns", [])

    if not isinstance(used_columns, list):
        raise ValueError(
            "'used_columns' must be a JSON list."
        )

    return state


# --------------------------------------------------
# Select next unused column
# --------------------------------------------------

def select_next_column(columns, used_columns):

    used_set = set(used_columns)

    for column in columns:

        if column not in used_set:
            return column

    raise RuntimeError(
        "All CSV columns have already been used. "
        "No unused columns remain."
    )


# --------------------------------------------------
# Write GitHub Actions output
# --------------------------------------------------

def write_github_output(selected_column):

    github_output = os.environ.get("GITHUB_OUTPUT")

    if not github_output:
        raise RuntimeError(
            "GITHUB_OUTPUT environment variable is missing."
        )

    with open(
        github_output,
        mode="a",
        encoding="utf-8"
    ) as output:

        output.write(
            f"column={selected_column}\n"
        )


# --------------------------------------------------
# Main execution
# --------------------------------------------------

def main():

    print("======================================")
    print(" CSV Column Selection")
    print("======================================")

    print(f"CSV file: {CSV_FILE}")
    print(f"State file: {STATE_FILE}")

    # Load CSV columns
    columns = load_csv_columns()

    print(f"Total CSV columns: {len(columns)}")

    # Load existing state
    state = load_column_state()

    used_columns = state.get("used_columns", [])

    print(f"Previously used columns: {len(used_columns)}")

    # Select next available column
    selected_column = select_next_column(
        columns,
        used_columns
    )

    # Export selected column to GitHub Actions
    write_github_output(selected_column)

    print("--------------------------------------")
    print(f"Selected column: {selected_column}")
    print("GitHub Actions output updated.")
    print("--------------------------------------")

    print("Column selection completed successfully.")


# --------------------------------------------------
# Entry point
# --------------------------------------------------

if __name__ == "__main__":

    try:
        main()

    except Exception as error:

        print(
            f"ERROR: {error}",
            file=sys.stderr
        )

        sys.exit(1)
