import json
import os
import sys

STATE_FILE = "data/column-state.json"

selected_column = os.environ.get("SELECTED_COLUMN")

if not selected_column:
    sys.exit("ERROR: SELECTED_COLUMN is missing")

# Load existing state
if os.path.exists(STATE_FILE):
    with open(STATE_FILE) as file:
        state = json.load(file)
else:
    state = {"used_columns": []}

used_columns = state.get("used_columns", [])

# Avoid duplicate entries
if selected_column not in used_columns:
    used_columns.append(selected_column)

state["used_columns"] = used_columns

# Save state
with open(STATE_FILE, "w") as file:
    json.dump(state, file, indent=4)

print(f"Successfully marked {selected_column} as completed.")

