import csv
import json
import os
import sys

CSV_FILE = "data/users.csv"
STATE_FILE = "data/column-state.json"

# Read CSV headers
with open(CSV_FILE, newline="") as file:
    reader = csv.reader(file)
    columns = next(reader)

if not columns:
    sys.exit("ERROR: CSV contains no columns")

# Read previous successful executions
if os.path.exists(STATE_FILE):
    with open(STATE_FILE) as file:
        state = json.load(file)
else:
    state = {"used_columns": []}

used_columns = state.get("used_columns", [])

# Find next unused column
selected_column = next(
    (column for column in columns if column not in used_columns),
    None
)

# Stop if all columns have been used
if selected_column is None:
    sys.exit("All CSV columns have been used. No test started.")

print(f"Selected column: {selected_column}")

# Pass selected column to GitHub Actions
with open(os.environ["GITHUB_OUTPUT"], "a") as output:
    output.write(f"column={selected_column}\n")

