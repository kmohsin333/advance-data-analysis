# YDS Collision Analyser — Source Code

| File | Purpose |
|---|---|
| `data_analysis_tool.py` | Main tool: loads, cleans, stores and analyses the STATS19 collision data |
| `test_tool.py` | 18 automated tests run against the real data |
| `analysis_report.txt` | Generated console report with ASCII charts |
| `analysis_results.csv` | One row per business question |
| `summary.json` | Machine-readable results and quality record |
| `analysis.log` | Timestamped audit log of the run |

The supplied data set is `stats19_2024.csv`, with `data_guide_2025.xlsx` and `source_and_codes.txt`.

## Requirements

Python 3 (tested with Python 3.12). No third-party packages are required: the tool uses only the standard library, including `sqlite3` for the SQL analysis.

## How to run

Keep `data_analysis_tool.py`, `test_tool.py` and `stats19_2024.csv` together, then run:

```powershell
python data_analysis_tool.py --input stats19_2024.csv --output .
python -m unittest test_tool -v
```

Options:

- `--input` — CSV file or folder (repeatable)
- `--output` — folder for generated files
- `--query "SELECT ..."` — run a read-only SQL query on the loaded data
- `--log-level DEBUG|INFO|WARNING|ERROR` — control logging detail

## Languages

Python is the general-purpose language: file handling, validation, cleaning, decoding, correlation, reporting and logging. SQL is the data-analysis language: filtering, grouping, aggregation and ranking. They are linked at run time through Python's built-in `sqlite3` DB-API using an in-memory database.

## Version control

Repository: https://github.com/kmohsin333/advance-data-analysis
Commit: 756c8e6 — "Unit 24 advanced data analysis submission: road collision analyser, reports and evidence"

## Tests

All 18 tests pass against the real data. Run them with `python -m unittest test_tool -v`. The test report and actual results are in `03-solution-development.docx`.
