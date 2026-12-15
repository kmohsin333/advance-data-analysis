# Design Document: Road Collision Analysis Tool

**Prepared for:** the Boards of YDS and BCD
**Author:** Mohsin Abdullah Khan
**Student ID:** S-12-00028280
**Unit:** Unit 24 — Advanced Programming for Data Analysis
**Status:** Design specification for implementation (Learning Outcome 2)

## Contents

1. Purpose and scope
2. Data source (Annexe A)
3. Proposal: method and outcomes
4. Requirements
5. System design
6. Test plan
7. Risks and limitations
8. Conclusion
References

## 1. Purpose and scope

The client wants to know which conditions and road types are linked to the most collisions and the most severe outcomes, so that safety work can be aimed where it will do the most good. The brief says the CTO will accept a more up-to-date, relevant or extensive data set than the one originally supplied, so this project uses the STATS19 road collision file rather than the Eurostat cloud-storage table. The choice still fits BCD's business: insurers, fleet operators, logistics firms and local councils work with road-risk data and are potential customers for a cloud service that stores and analyses it. YDS will build a small tool that takes the supplied collision data, cleans it, stores it, answers four questions and shows the results in a useful form. This document sets out what the tool will do, how it will be built, how Python and SQL will work together, and how the finished tool will be tested.

I have kept the design deliberately simple: one Python file, one embedded SQL database, and ordinary CSV and JSON output. That should make it easy for the client's analysts to look after the tool once the project is over.

## 2. Data source (Annexe A)

The data is `stats19_2024.csv`, the Department for Transport's record-level file of collisions in Great Britain during 2024 (STATS19). It was downloaded from the DfT open data site on 13 December 2026 and is released under the Open Government Licence. There are 100,927 collisions and 44 columns. Most of the categories are stored as codes, so the official DfT guide, `data_guide_2025.xlsx`, is supplied alongside the data in Annexe A.

Only the fields needed for the four questions are used. Table 1 lists them.

**Table 1: Key fields used from Annexe A**

| Field | Type | Meaning |
|---|---|---|
| collision_index | text | Unique collision ID |
| collision_severity | coded integer | 1 = fatal, 2 = serious, 3 = slight |
| number_of_casualties | integer | People hurt or killed |
| number_of_vehicles | integer | Vehicles involved |
| date | text (dd/mm/yyyy) | Date of collision |
| day_of_week | coded integer | 1 = Sunday to 7 = Saturday |
| time | text (HH:MM) | Time of collision |
| road_type | coded integer | 1 = roundabout, 3 = dual carriageway, 6 = single carriageway, etc. |
| speed_limit | integer | Speed limit in mph |
| weather_conditions | coded integer | 1 = fine, 2 = raining, 4 = fine + high winds, etc. |
| light_conditions | coded integer | Daylight or darkness categories |
| urban_or_rural_area | coded integer | 1 = urban, 2 = rural |

Every coded field is decoded using the DfT guide. A value of -1 means missing or out of range, and the tool displays it as "Unknown" rather than guessing.

## 3. Proposal: method and outcomes

### 3.1 Method

The tool follows five steps. It loads the CSV from Annexe A, then cleans it by removing duplicates, putting dates and times into a standard form, decoding the category codes and filling missing numbers with the column median. The clean rows go into an in-memory SQLite table. SQL answers the grouping questions, Python calculates the correlation for Q3, and the results are written to a report, CSV, JSON and a log. Figure 1 shows the flow.

```
Annexe A (stats19_2024.csv)
        |
     Loader  ->  Cleaner/Validator  ->  SQLite in-memory table
                        |                       |
                     log file              Analysis (SQL + Python)
                                                |
                      +-------------------------+------------------+
                      |                         |                  |
                 Console report + charts    results.csv       summary.json
```

*Figure 1: System architecture*

### 3.2 Outcomes

The seven outcomes the tool is meant to deliver are listed in Table 2.

**Table 2: Planned outcomes**

| Outcome | Measure |
|---|---|
| O1 | How accident severity varies by weather condition |
| O2 | Road types ranked by average casualties per collision |
| O3 | Relationship between speed limit and accident severity (correlation) |
| O4 | Days and hours with the most collisions |
| O5 | Descriptive statistics for the whole data set |
| O6 | Quality report covering duplicates, missing values and outliers |
| O7 | Read-only SQL queries written by the analyst, run with --query |

## 4. Requirements

The functional requirements describe what the tool must do; the non-functional ones describe how well it must do it.

**Table 3: Functional requirements**

| ID | Requirement |
|---|---|
| F1 | Accept a CSV file or a folder of CSV files |
| F2 | Check that all required columns are present |
| F3 | Clean dates, times, coded fields, duplicates and missing numbers |
| F4 | Decode category codes using the supplied DfT guide |
| F5 | Compute outcomes O1 to O5 |
| F6 | Accept read-only SQL queries |
| F7 | Write outputs and a log file |
| F8 | Allow the input file and log detail to be configured |

**Table 4: Non-functional requirements**

| ID | Requirement |
|---|---|
| N1 | Use the standard library only |
| N2 | Be deterministic |
| N3 | Give clear errors and never fail silently |
| N4 | Be fast enough for 100,927 collisions |
| N5 | Be tested with automated tests |
| N6 | Use aggregated, non-sensitive fields only |

## 5. System design

### 5.1 Architecture

The CSV in Annexe A is the only input. Python reads and cleans it, then passes the clean rows into SQLite. SQL runs the grouping queries, Python handles the correlation, and the results go out as a report, CSV, JSON and a log. Figure 1 shows this path.

### 5.2 Data model

The clean data sits in a single `collisions` table keyed on `collision_index`. Table 5 shows what is stored.

**Table 5: Columns of the collisions table**

| Column | Type | Meaning |
|---|---|---|
| collision_index | TEXT | Unique collision ID (primary key) |
| date | TEXT | Standardised date, yyyy-mm-dd |
| hour | INTEGER | Hour extracted from the time field |
| day_code / day_label | INTEGER / TEXT | Day code and decoded day name |
| severity_code / severity_label | INTEGER / TEXT | Severity code and name |
| weather_code / weather_label | INTEGER / TEXT | Weather code and name |
| road_code / road_label | INTEGER / TEXT | Road type code and name |
| light_label / urban_label | TEXT | Decoded light and area categories |
| speed_limit | INTEGER | Speed limit in mph, median-filled if missing |
| casualties / vehicles | INTEGER | Counts, median-filled if missing |
| speed_outlier | INTEGER | 1 when the speed limit is outside 20-70 mph |

### 5.3 Modules

Table 6 lists the functions in the Python file and what each is for.

**Table 6: Functions and their responsibilities**

| Function | Responsibility |
|---|---|
| collect_csv_paths / load_rows | Finding the file and reading the CSV |
| clean_rows | Decoding, date/time conversion, deduplication, imputation, quality report |
| build_database | Creating the in-memory SQLite table |
| descriptive_stats / severity_totals | Overall counts and averages in SQL |
| question1 / question2 / question4 | SQL grouping and ranking for Q1, Q2 and Q4 |
| pearson / question3 | Correlation and speed-limit grouping for Q3 |
| run_query | Read-only SQL queries written by the analyst |
| build_report / write_outputs | Console, CSV and JSON output |
| main | Reading arguments and running the other functions in order |

### 5.4 Combining two languages

Python takes care of file handling, cleaning, date parsing, correlation and reporting. SQL handles filtering, grouping, aggregation and ranking. They are linked at run time with `sqlite3.connect(':memory:')` and the DB-API, as Figure 2 shows.

```
Python                                   SQL (embedded in the same process)
------                                   ------------------------------------
read CSV  ->  clean_rows()  ->  INSERT  ->  collisions table
                                          SELECT ... GROUP BY ... ORDER BY
format report  <-  fetchall()  <-  results
calculate correlation with pearson()
```

*Figure 2: How Python and SQL work together*

Q2 is written in SQL:

```sql
SELECT road_label, COUNT(*) AS n,
       ROUND(AVG(casualties), 3) AS avg_casualties,
       SUM(casualties) AS total_casualties
FROM collisions
GROUP BY road_label
ORDER BY avg_casualties DESC, road_label;
```

The correlation for Q3 goes in Python, because SQLite has no built-in correlation function:

```python
def pearson(points):
    n = len(points)
    mx = sum(x for x, _ in points) / n
    my = sum(y for _, y in points) / n
    num = sum((x - mx) * (y - my) for x, y in points)
    denx = sum((x - mx) ** 2 for x, _ in points)
    deny = sum((y - my) ** 2 for _, y in points)
    return num / (denx * deny) ** 0.5
```

### 5.5 Algorithms for the client's questions

Q1 groups collisions by weather condition, counts the fatal and serious ones in each group, and ranks the groups by the percentage severe.

Q2 groups by road type, works out the average casualties per collision, and ranks road types by that average.

Q3 groups by speed limit and calculates the mean severity code. Python then computes the Pearson correlation between speed limit and severity code. A lower code means a more serious collision, so a negative correlation indicates that higher limits are associated with more severe outcomes.

Q4 counts collisions by day of week, by hour and by day/hour pair, then reports the busiest values.

## 6. Test plan

### 6.1 Approach

There are four levels of testing, shown in Figure 3. Unit tests check individual functions. Integration tests check the whole pipeline. Validation tests check how the tool behaves with bad input. An outcome review asks whether the results are plausible and useful. The tests are written with `unittest` and run against Annexe A.

```
Level 1  Unit          decoding, dates, imputation, correlation
Level 2  Unit          Q1 to Q4 expected values
Level 3  Validation    missing columns, empty folder, read-only query
Level 4  Integration   full pipeline creates report, CSV, JSON and log
```

*Figure 3: The four levels of testing*

### 6.2 Test cases and expected outcomes

Table 7 lists each test and what should happen.

**Table 7: Test cases**

| ID | Level | Test | Expected outcome | How tested |
|---|---|---|---|---|
| T01 | Unit | Load Annexe A | 100,927 rows read and accepted | unittest |
| T02 | Unit | Missing required column | Clear ValueError | unittest |
| T03 | Unit | Exact duplicate row | One row retained | unittest |
| T04 | Unit | Duplicate collision index | One row retained | unittest |
| T05 | Unit | Date and time normalised | 15/03/2024 -> 2024-03-15; 14:35 -> hour 14 | unittest |
| T06 | Unit | Missing numbers | Speed, casualties and vehicles imputed | unittest |
| T07 | Unit | Codes decoded | Severity 2 -> Serious; weather 2 -> Raining | unittest |
| T08 | Unit | Descriptive statistics | 100,927 collisions; mean casualties 1.271 | unittest |
| T09 | Unit | Severity totals | Fatal 1,502; Serious 23,567; Slight 75,858 | unittest |
| T10 | Unit | Q1 | Fine + high winds highest severe share, 29.95% | unittest |
| T11 | Unit | Q2 | Dual carriageway highest rate, 1.385 casualties | unittest |
| T12 | Unit | Q3 | Correlation -0.7850; 60 mph highest severe share | unittest |
| T13 | Unit | Q4 | Friday 16,444 collisions; hour 17 busiest | unittest |
| T14 | Unit | Pearson helper | Perfect positive correlation = 1.0 | unittest |
| T15 | Validation | SQL query | COUNT = 100,927; DELETE rejected | unittest |
| T16 | Outcome review | Cleaned data | Unique indexes; valid hours and speeds | Manual review |
| T17 | Integration | Full pipeline | Report, CSV, JSON and log created | unittest |
| T18 | Validation | Empty folder | Clear error | unittest |

### 6.3 Quality criteria

The results are judged on five points. Accuracy means they match a manual or SQL calculation. Completeness means the row counts are visible. Consistency means values are in range and there are no duplicates. Currency is limited because the data covers 2024 only. Usability means the results appear in three formats plus a log. The correlation is described as an association, not proof of cause.

## 7. Risks and limitations

The file covers 2024 only, so it cannot show a trend. It contains reported collisions on public roads in Great Britain, not every incident. Injury-based reporting changed how some forces record severity, so the DfT severity adjustment guidance should be read before any policy decision. Missing values have been filled with medians, which can shift averages slightly, and correlation does not show that speed limits cause severity.

## 8. Conclusion

The design turns the supplied collision file into four business answers using Python and SQL linked at run time. Because the test plan gives exact expected values from Annexe A, the implementation can be checked objectively.

## References

Cooksey, R.W. (2020) Descriptive Statistics for Summarising Data. Singapore: Springer.

DataCamp (2023) Coding Best Practices and Guidelines for Better Code [online]. Available at: https://www.datacamp.com/tutorial/coding-best-practices-and-guidelines (Accessed: 6 December 2026).

GeeksforGeeks (2024) What is Software Testing? [online]. Available at: https://www.geeksforgeeks.org/software-testing-basics/ (Accessed: 6 December 2026).

Python Software Foundation (n.d.) sqlite3 - DB-API 2.0 interface for SQLite databases [online]. Available at: https://docs.python.org/3/library/sqlite3.html (Accessed: 6 December 2026).

UK Government (2024) Road Safety Data (STATS19) [online]. Available at: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data (Accessed: 8 December 2026).

Viescas, J.L. (2018) SQL Queries for Mere Mortals. 4th edn. London: Addison-Wesley.
