# Unit 24: Advanced Programming for Data Analysis — Complete Submission

Student: Mohsin Abdullah Khan (S-12-00028280)

## Documents to submit

- `01-formal-review.docx` — review of tools for large data sets (LO1)
- `02-design-document.docx` — design and test plan (LO2)
- `03-solution-development.docx` — implementation, testing and evaluation (LO3/LO4)
- `mohsin data analysis presentataion.pptx` — 13 slides with speaker notes (actual slide deck)
- `04-presentation.docx` — slide script and speaker notes

## Data supplied as Annexe A

- `stats19_2024.csv` — DfT STATS19 road collisions in Great Britain, 2024. 100,927 records, 44 columns, 19.2 MB.
- `data_guide_2025.xlsx` — official DfT code guide.
- `source_and_codes.txt` — source URL, licence and codes used.

Source: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data
Licence: Open Government Licence v3.0

## Code base

- `data_analysis_tool.py` — main tool (Python + embedded SQL).
- `test_tool.py` — 18 automated tests against the real data.
- `README.md` — run instructions.
- `analysis_report.txt`, `analysis_results.csv`, `summary.json`, `analysis.log` — generated outputs.
- `figure1_console_report.png`, `figure2_summary_json.png` — annotated screenshots.

## Version control

The complete code base is committed at https://github.com/kmohsin333/advance-data-analysis (commit `756c8e6`).

## Run

Keep the code and `stats19_2024.csv` together, then run:

```powershell
python data_analysis_tool.py --input stats19_2024.csv --output .
python -m unittest test_tool -v
```

The tool uses only the Python standard library. Python handles files, cleaning, decoding, correlation and output; SQL handles filtering, grouping, aggregation and ranking. They are linked at run time through an in-memory SQLite database.
