---
name: csv-summary
description: "Summarizes a CSV file. Use when the user asks for a summary of a CSV."
---
# csv-summary
1. Load the CSV and list its columns.
2. For each numeric column compute min, max, mean and null count.
3. Write the summary to `<input>.summary.json` next to the input, as {column: {min, max, mean, nulls}}.
4. Check it: the file parses as JSON and has one key per numeric column. Report the path.
