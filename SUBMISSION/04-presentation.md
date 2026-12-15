# Presentation: Road Collision Analysis

**Audience:** Boards of YDS and BCD (technical and non-technical)
**Author:** Mohsin Abdullah Khan
**Student ID:** S-12-00028280
**Duration:** 10 minutes | **Slides:** 13 | **Format:** slide content followed by speaker notes

---

## Slide 1 — Title

**Programmatic Analysis of Large Data Sets: Road Collision Analysis**

- Prepared by: Mohsin Abdullah Khan (S-12-00028280), Yearlight Data Services
- For: the Boards of YDS and BCD
- Unit 24: Advanced Programming for Data Analysis

> **Speaker notes:** Good morning. Over the next ten minutes I'll take you through the tool we built for the road collision data, what the data actually shows, and how far we can trust those results. I've kept the technical detail short so we can focus on the practical question: where and when are serious collisions most likely? The full report, code and data are available afterwards if you'd like to look closer.

---

## Slide 2 — The problem and the data

- The client wants to target road safety work where it will have the greatest effect
- Data: DfT STATS19 road collisions in Great Britain, 2024
- 100,927 collisions, 44 fields, supplied as `stats19_2024.csv` (Annexe A)
- Coded fields decoded with the official DfT data guide
- Published under the Open Government Licence

> **Speaker notes:** This is the Department for Transport's record of reported injury collisions on public roads in Great Britain during 2024. There are over a hundred thousand records and 44 fields, many of them stored as codes. We used the official DfT guide to translate those codes, so the figures come from the published meanings rather than from our own guesses. The brief allowed a more relevant data set to replace the original cloud-storage table. This one is still relevant to BCD: insurers, fleet operators, logistics firms and local councils all work with road-risk data and could be customers for a cloud service that stores and analyses it.

---

## Slide 3 — What the tool does

1. Load the CSV from Annexe A
2. Clean and validate: remove duplicates, standardise dates and times, decode codes, fill missing numbers
3. Store clean rows in an in-memory SQLite table
4. Answer four business questions
5. Present results as a report, CSV, JSON, ASCII charts and a log

> **Speaker notes:** The tool follows five straightforward steps. Cleaning happens once, straight after loading, so the database always holds clean data. Every change is written to the log, which means we can trace any figure in the report back to the rows that produced it.

---

## Slide 4 — Two languages, one tool

- **Python** (general-purpose): file handling, cleaning, date parsing, correlation, output
- **SQL** (data-analysis language): filtering, grouping, aggregation, ranking
- Linked at run time through Python's built-in `sqlite3` module
- SQL handles the grouping questions; Python calculates the correlation

> **Speaker notes:** The brief asked for both a general-purpose language and a data-analysis language. Python runs the program and does the jobs SQL cannot, like reading files and calculating a correlation. SQL does what it's best at: grouping and aggregating rows. They're linked inside one program while it runs, not run separately.

---

## Slide 5 — Data quality

| Check | Result |
|---|---|
| Rows read | 100,927 |
| Rows accepted | 100,927 |
| Exact duplicates / duplicate IDs | 0 / 0 |
| Invalid dates / times | 0 / 0 |
| Missing speed limits filled | 3 |
| Rows with unknown codes | 6 |

- Every loaded file and change is logged

> **Speaker notes:** The supplied file turned out to be clean. There were no duplicate collision IDs and no invalid dates or times. Only three speed limits were missing, and we filled those with the median. Six rows had unknown codes, which the tool shows as "Unknown" rather than dropping. Nothing was quietly thrown away.

---

## Slide 6 — Descriptive picture

- 100,927 collisions between 1 January and 31 December 2024
- Mean casualties per collision: **1.271**
- Severity: **1,502 fatal**, **23,567 serious**, **75,858 slight**
- Mean speed limit: **35.88 mph**

> **Speaker notes:** Before looking at the specific questions, I wanted to establish the overall picture. Roughly one collision in four was fatal or serious. The mean severity code of 2.737 sits between serious and slight, which reflects the large number of slight collisions. That gives us a baseline for judging the detailed results.

---

## Slide 7 — Q1: severity by weather

- **Fine + high winds had the highest severe share: 29.95%** (280 of 935 collisions)
- Fog or mist: 29.54%; raining + high winds: 28.27%
- Fine, no high winds: 25.40%; raining, no high winds: 24.44%
- Unknown weather: 11.13%

> **Speaker notes:** We counted fatal and serious collisions as severe. Bad weather with high winds has the highest severe proportion, with fog close behind. Unknown weather has a much lower figure, but that's a reporting artefact rather than a safety finding. Weather is associated with severity here, though the data alone can't prove it causes the difference.

---

## Slide 8 — Q2: road types and casualties

- **Dual carriageway had the highest casualty rate: 1.385 casualties per collision**
- Slip road: 1.310; single carriageway: 1.265
- Roundabout: 1.201; one-way street: 1.119
- Ranked by average, not by total, so road types of different sizes are comparable

> **Speaker notes:** Dual carriageways have the highest average casualties per collision, even though single carriageways account for far more collisions overall. That distinction matters. A ranking by total would simply tell us which road type is most common. Slip roads are also high, which suggests that junctions and merging deserve a closer look.

---

## Slide 9 — Q3: speed limit and severity

- Pearson correlation between speed limit and severity code: **-0.7850**
- Severe share: 20 mph 20.94%; 30 mph 23.14%; 60 mph **34.54%**; 70 mph 25.96%
- A lower severity code means a more serious collision, so the negative figure means higher limits are associated with more severe outcomes
- Association, not proof of cause

> **Speaker notes:** The negative coefficient means that as the speed limit goes up, the severity code goes down, and a lower code means a more serious collision. The 60 mph group has the highest severe share. At 70 mph the figure drops back, so the relationship isn't perfectly straight. We should also remember that different kinds of road sit behind these limits.

---

## Slide 10 — Q4: peak times and days

- **Friday** had the most collisions: 16,444
- Then Thursday 15,461, Wednesday 14,915, Tuesday 14,897
- **17:00** was the busiest hour: 8,784 collisions
- Busiest combination: **Friday at 15:00** with 1,522 collisions

> **Speaker notes:** Friday is the busiest day and late afternoon the busiest stretch of time, which fits with commuting and the run-up to the weekend. The busiest single combination is Friday at three o'clock. That's a fairly clear signal for where information campaigns or patrols could be concentrated.

---

## Slide 11 — Quality of the information

- **Accurate:** results checked by 18 automated tests
- **Consistent:** unique IDs, decoded categories, standardised dates and times
- **Complete:** all 100,927 rows accepted; counts reported throughout
- **Current:** limited — 2024 only, no trend over time
- **Usable:** report, CSV, JSON, charts and an audit log

> **Speaker notes:** I judged the information on accuracy, consistency, completeness, currency and usability. The first three are strong because the cleaning rules and tests are explicit. Currency is the weak spot: one year can't tell us whether things are getting better or worse. Usability is good because the board can look at the results in whatever format suits them and trace a number through the log.

---

## Slide 12 — Improvements and recommendation

1. Add the 2022, 2023 and 2025 collision files to measure trends
2. Join the DfT vehicles and casualties files for vehicle types and casualty ages
3. Apply the DfT severity adjustment figures before policy decisions
4. Add chi-square and t-tests, and a dashboard for non-technical users
5. **Recommendation:** focus the pilot on Friday afternoons and high-speed dual carriageways

> **Speaker notes:** So, to summarise: the tool works on the real Annexe A data, all 18 tests pass, and the four questions are answered. The main improvements I'd suggest are more years of data and the linked vehicle and casualty files. My recommendation is to start with a small safety pilot aimed at Friday afternoons and high-speed dual carriageways, where the data shows the clearest concentration of risk. Thank you — I'm happy to take questions.

---

## Slide 13 — References

Knaflic, C.N. (2015) *Storytelling with Data*. New Jersey: John Wiley & Sons.

Python Software Foundation (n.d.) *sqlite3 — DB-API 2.0 interface for SQLite databases* [online]. Available at: https://docs.python.org/3/library/sqlite3.html (Accessed: 6 December 2026).

UK Government (2024) *Road Safety Data (STATS19)* [online]. Available at: https://www.gov.uk/government/statistical-data-sets/road-safety-open-data (Accessed: 8 December 2026).
