#!/usr/bin/env python3

import argparse
import csv
import datetime
import json
import logging
import os
import sqlite3
import statistics
import sys

LOGGER = logging.getLogger("collision_analysis")

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_INPUT = os.path.abspath(os.path.join(HERE, "..", "Annexe A", "stats19_2024.csv"))
if not os.path.isfile(DEFAULT_INPUT):
    DEFAULT_INPUT = os.path.join(HERE, "stats19_2024.csv")

REQUIRED_COLUMNS = (
    "collision_index", "collision_severity", "number_of_vehicles", "number_of_casualties",
    "date", "day_of_week", "time", "road_type", "speed_limit", "weather_conditions",
    "light_conditions", "urban_or_rural_area",
)

SEVERITY = {-1: "Unknown", 1: "Fatal", 2: "Serious", 3: "Slight"}
WEATHER = {
    -1: "Unknown", 1: "Fine no high winds", 2: "Raining no high winds",
    3: "Snowing no high winds", 4: "Fine + high winds", 5: "Raining + high winds",
    6: "Snowing + high winds", 7: "Fog or mist", 8: "Other", 9: "Unknown",
}
ROAD_TYPE = {
    -1: "Unknown", 1: "Roundabout", 2: "One way street", 3: "Dual carriageway",
    6: "Single carriageway", 7: "Slip road", 9: "Unknown", 12: "One way street/Slip road",
}
DAY_OF_WEEK = {-1: "Unknown", 1: "Sunday", 2: "Monday", 3: "Tuesday", 4: "Wednesday",
               5: "Thursday", 6: "Friday", 7: "Saturday"}
LIGHT = {-1: "Unknown", 1: "Daylight", 4: "Darkness - lights lit", 5: "Darkness - lights unlit",
         6: "Darkness - no lighting", 7: "Darkness - lighting unknown"}
URBAN = {-1: "Unknown", 1: "Urban", 2: "Rural", 3: "Unallocated"}


def collect_csv_paths(inputs):
    paths = []
    for item in inputs:
        if os.path.isdir(item):
            found = [os.path.join(item, name) for name in sorted(os.listdir(item))
                     if name.lower().endswith(".csv")]
            if not found:
                raise ValueError("No CSV files found in folder: " + item)
            paths.extend(found)
        elif os.path.isfile(item):
            paths.append(item)
        else:
            raise ValueError("Input path does not exist: " + item)
    if not paths:
        raise ValueError("No input CSV supplied")
    return paths


def load_rows(paths):
    rows = []
    for path in paths:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ValueError("Empty CSV file: " + path)
            missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
            if missing:
                raise ValueError("{} is missing required column(s): {}".format(
                    path, ", ".join(missing)))
            count = 0
            for raw in reader:
                rows.append(raw)
                count += 1
        LOGGER.info("Loaded %d rows from %s", count, os.path.basename(path))
    return rows


def parse_int(value, default=None):
    try:
        return int(float(str(value).strip()))
    except (ValueError, TypeError):
        return default


def parse_date(value):
    text = str(value or "").strip()
    for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse_hour(value):
    text = str(value or "").strip()
    for fmt in ("%H:%M", "%H:%S", "%H", "%H%M"):
        try:
            return datetime.datetime.strptime(text, fmt).hour
        except ValueError:
            continue
    return None


def median_of(values):
    valid = [v for v in values if v is not None]
    return statistics.median(valid) if valid else None


def clean_rows(rows):
    exact = set()
    indexes = set()
    speed_values = []
    casualty_values = []
    vehicle_values = []

    for raw in rows:
        values = {key: (raw.get(key) or "").strip() for key in REQUIRED_COLUMNS}
        if not all(values.values()):
            LOGGER.warning("Row rejected: empty field")
            continue
        fingerprint = tuple(values.values())
        if fingerprint in exact:
            continue
        exact.add(fingerprint)
        speed = parse_int(values["speed_limit"])
        casualties = parse_int(values["number_of_casualties"])
        vehicles = parse_int(values["number_of_vehicles"])
        if speed is not None and speed > 0:
            speed_values.append(speed)
        if casualties is not None and casualties >= 0:
            casualty_values.append(casualties)
        if vehicles is not None and vehicles >= 0:
            vehicle_values.append(vehicles)

    med_speed = median_of(speed_values) or 30
    med_casualties = median_of(casualty_values) or 1
    med_vehicles = median_of(vehicle_values) or 1

    clean = []
    quality = {
        "rows_read": len(rows),
        "rows_accepted": 0,
        "exact_duplicates_removed": 0,
        "duplicate_indexes_removed": 0,
        "invalid_dates": 0,
        "invalid_times": 0,
        "imputed_speed_limit": 0,
        "imputed_casualties": 0,
        "imputed_vehicles": 0,
        "unknown_categories": 0,
        "speed_outliers_flagged": 0,
    }

    seen_exact = set()
    seen_indexes = set()
    for raw in rows:
        values = {key: (raw.get(key) or "").strip() for key in REQUIRED_COLUMNS}
        fingerprint = tuple(values.values())
        if fingerprint in seen_exact:
            quality["exact_duplicates_removed"] += 1
            continue
        seen_exact.add(fingerprint)
        index = values["collision_index"]
        if index in seen_indexes:
            quality["duplicate_indexes_removed"] += 1
            continue
        seen_indexes.add(index)

        date = parse_date(values["date"])
        if date is None:
            quality["invalid_dates"] += 1
            continue
        hour = parse_hour(values["time"])
        if hour is None:
            quality["invalid_times"] += 1
            continue

        severity_code = parse_int(values["collision_severity"], -1)
        weather_code = parse_int(values["weather_conditions"], -1)
        road_code = parse_int(values["road_type"], -1)
        day_code = parse_int(values["day_of_week"], -1)
        light_code = parse_int(values["light_conditions"], -1)
        urban_code = parse_int(values["urban_or_rural_area"], -1)

        if severity_code not in SEVERITY:
            severity_code = -1
        if weather_code not in WEATHER:
            weather_code = -1
        if road_code not in ROAD_TYPE:
            road_code = -1
        if day_code not in DAY_OF_WEEK:
            day_code = -1
        if light_code not in LIGHT:
            light_code = -1
        if urban_code not in URBAN:
            urban_code = -1

        speed = parse_int(values["speed_limit"])
        if speed is None or speed <= 0:
            speed = int(med_speed)
            quality["imputed_speed_limit"] += 1
        casualties = parse_int(values["number_of_casualties"])
        if casualties is None or casualties < 0:
            casualties = int(med_casualties)
            quality["imputed_casualties"] += 1
        vehicles = parse_int(values["number_of_vehicles"])
        if vehicles is None or vehicles < 0:
            vehicles = int(med_vehicles)
            quality["imputed_vehicles"] += 1

        outlier = 1 if not 20 <= speed <= 70 else 0
        if outlier:
            quality["speed_outliers_flagged"] += 1
        unknown = sum(1 for code in (severity_code, weather_code, road_code,
                                     day_code, light_code, urban_code) if code == -1)
        if unknown:
            quality["unknown_categories"] += 1

        clean.append({
            "collision_index": index,
            "date": date,
            "hour": hour,
            "day_code": day_code,
            "day_label": DAY_OF_WEEK[day_code],
            "severity_code": severity_code,
            "severity_label": SEVERITY[severity_code],
            "weather_code": weather_code,
            "weather_label": WEATHER[weather_code],
            "road_code": road_code,
            "road_label": ROAD_TYPE[road_code],
            "light_label": LIGHT[light_code],
            "urban_label": URBAN[urban_code],
            "speed_limit": speed,
            "casualties": casualties,
            "vehicles": vehicles,
            "speed_outlier": outlier,
        })

    quality["rows_accepted"] = len(clean)
    LOGGER.info("Cleaning complete: %d accepted, %d rejected",
                quality["rows_accepted"], quality["rows_read"] - quality["rows_accepted"])
    return clean, quality


def build_database(rows):
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """CREATE TABLE collisions (
               collision_index TEXT PRIMARY KEY,
               date TEXT NOT NULL,
               hour INTEGER NOT NULL,
               day_code INTEGER NOT NULL,
               day_label TEXT NOT NULL,
               severity_code INTEGER NOT NULL,
               severity_label TEXT NOT NULL,
               weather_code INTEGER NOT NULL,
               weather_label TEXT NOT NULL,
               road_code INTEGER NOT NULL,
               road_label TEXT NOT NULL,
               light_label TEXT NOT NULL,
               urban_label TEXT NOT NULL,
               speed_limit INTEGER NOT NULL,
               casualties INTEGER NOT NULL,
               vehicles INTEGER NOT NULL,
               speed_outlier INTEGER NOT NULL
           )"""
    )
    conn.executemany(
        "INSERT INTO collisions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(r["collision_index"], r["date"], r["hour"], r["day_code"], r["day_label"],
          r["severity_code"], r["severity_label"], r["weather_code"], r["weather_label"],
          r["road_code"], r["road_label"], r["light_label"], r["urban_label"],
          r["speed_limit"], r["casualties"], r["vehicles"], r["speed_outlier"]) for r in rows],
    )
    conn.commit()
    LOGGER.info("Database built with %d collisions", len(rows))
    return conn


def descriptive_stats(conn):
    return conn.execute(
        """SELECT COUNT(*) AS n,
                  ROUND(AVG(casualties), 3) AS avg_casualties,
                  ROUND(AVG(severity_code), 3) AS avg_severity,
                  ROUND(AVG(speed_limit), 2) AS avg_speed,
                  MIN(date) AS first_date, MAX(date) AS last_date,
                  SUM(speed_outlier) AS outliers
           FROM collisions"""
    ).fetchone()


def severity_totals(conn):
    return conn.execute(
        """SELECT severity_label, COUNT(*) AS n
           FROM collisions GROUP BY severity_label ORDER BY severity_code"""
    ).fetchall()


def question1(conn):
    return conn.execute(
        """SELECT weather_label, COUNT(*) AS n,
                  SUM(CASE WHEN severity_code IN (1,2) THEN 1 ELSE 0 END) AS severe,
                  ROUND(100.0 * SUM(CASE WHEN severity_code IN (1,2) THEN 1 ELSE 0 END)
                        / COUNT(*), 2) AS severe_pct
           FROM collisions
           GROUP BY weather_label
           ORDER BY severe_pct DESC, weather_label"""
    ).fetchall()


def question2(conn):
    return conn.execute(
        """SELECT road_label, COUNT(*) AS n,
                  ROUND(AVG(casualties), 3) AS avg_casualties,
                  SUM(casualties) AS total_casualties
           FROM collisions
           GROUP BY road_label
           ORDER BY avg_casualties DESC, road_label"""
    ).fetchall()


def pearson(points):
    n = len(points)
    if n < 2:
        return None
    mx = sum(x for x, _ in points) / n
    my = sum(y for _, y in points) / n
    num = sum((x - mx) * (y - my) for x, y in points)
    denx = sum((x - mx) ** 2 for x, _ in points)
    deny = sum((y - my) ** 2 for _, y in points)
    if denx == 0 or deny == 0:
        return None
    return num / (denx * deny) ** 0.5


def question3(conn):
    table = conn.execute(
        """SELECT speed_limit, COUNT(*) AS n,
                  ROUND(AVG(severity_code), 3) AS avg_severity,
                  ROUND(100.0 * SUM(CASE WHEN severity_code IN (1,2) THEN 1 ELSE 0 END)
                        / COUNT(*), 2) AS severe_pct
           FROM collisions
           GROUP BY speed_limit
           ORDER BY speed_limit"""
    ).fetchall()
    points = [(x, y) for x, _, y, _ in table]
    return table, pearson(points)


def question4(conn):
    by_day = conn.execute(
        """SELECT day_label, COUNT(*) AS n FROM collisions
           GROUP BY day_label ORDER BY n DESC"""
    ).fetchall()
    by_hour = conn.execute(
        """SELECT hour, COUNT(*) AS n FROM collisions
           GROUP BY hour ORDER BY hour"""
    ).fetchall()
    peaks = conn.execute(
        """SELECT day_label, hour, COUNT(*) AS n FROM collisions
           GROUP BY day_label, hour ORDER BY n DESC LIMIT 10"""
    ).fetchall()
    return by_day, by_hour, peaks


def run_query(conn, sql):
    first_word = sql.strip().split()[0].upper() if sql.strip() else ""
    if first_word not in ("SELECT", "WITH", "EXPLAIN"):
        raise ValueError("Only read-only queries (SELECT/WITH/EXPLAIN) are allowed")
    cursor = conn.execute(sql)
    return [d[0] for d in cursor.description], cursor.fetchall()


def ascii_bar_chart(title, items, unit=""):
    lines = ["", title, "-" * len(title)]
    if not items:
        return lines + ["  (no data)"]
    maximum = max(abs(float(value)) for _, value in items) or 1.0
    label_width = max(len(str(label)) for label, _ in items)
    for label, value in items:
        bar_length = int(round(40 * abs(float(value)) / maximum))
        lines.append("  {:<{w}} | {:<40} {:>9.2f}{}".format(
            str(label), "#" * max(bar_length, 1), float(value), unit, w=label_width))
    return lines


def format_table(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    fmt = "  ".join("{:<" + str(w) + "}" for w in widths)
    lines = [fmt.format(*headers), "  ".join("-" * w for w in widths)]
    for row in rows:
        lines.append(fmt.format(*(str(c) for c in row)))
    return lines


def build_report(paths, quality, stats, totals, q1, q2, q3, q4, query_result=None):
    table, correlation = q3
    by_day, by_hour, peaks = q4
    lines = [
        "================================================================",
        " ROAD COLLISION ANALYSIS - RESULTS REPORT",
        "================================================================",
        "Source: DfT STATS19 road collisions 2024 (data.gov.uk, Open Government Licence)",
        "Annexe A: " + os.path.basename(paths[0]),
        "Generated: " + datetime.date.today().isoformat(),
        "Rows read: {} | Accepted: {}".format(quality["rows_read"], quality["rows_accepted"]),
        "",
        "1. DATA QUALITY",
        "---------------",
        "  Exact duplicate rows removed .... {}".format(quality["exact_duplicates_removed"]),
        "  Duplicate collision indexes .... {}".format(quality["duplicate_indexes_removed"]),
        "  Invalid dates / times .......... {} / {}".format(
            quality["invalid_dates"], quality["invalid_times"]),
        "  Imputed speed / casualties / vehicles ... {} / {} / {}".format(
            quality["imputed_speed_limit"], quality["imputed_casualties"],
            quality["imputed_vehicles"]),
        "  Rows with unknown categories ... {}".format(quality["unknown_categories"]),
        "  Speed outliers flagged ........ {}".format(quality["speed_outliers_flagged"]),
        "",
        "2. DESCRIPTIVE STATISTICS",
        "------------------------",
        "  Collisions: {} | Dates: {} to {}".format(stats[0], stats[4], stats[5]),
        "  Mean casualties per collision: {}".format(stats[1]),
        "  Mean severity code (1 fatal, 2 serious, 3 slight): {}".format(stats[2]),
        "  Mean speed limit: {} mph".format(stats[3]),
    ]
    lines.extend(format_table(["severity", "collisions"], totals))

    lines.extend(["", "Q1 - Accident severity by weather condition", "------------------------------------------",
                  "  Severe = fatal or serious collision."])
    lines.extend(format_table(["weather", "collisions", "severe", "severe %"], q1))
    lines.extend(ascii_bar_chart("  Percentage of severe collisions by weather (%)",
                                 [(r[0], r[3]) for r in q1], "%"))

    lines.extend(["", "Q2 - Road types ranked by average casualties per collision", "-------------------------------------------------------------"])
    lines.extend(format_table(["road type", "collisions", "avg casualties", "total casualties"], q2))
    lines.extend(ascii_bar_chart("  Average casualties per collision",
                                 [(r[0], r[2]) for r in q2]))

    lines.extend(["", "Q3 - Speed limit and accident severity", "--------------------------------------"])
    lines.extend(format_table(["speed limit", "collisions", "avg severity", "severe %"], table))
    if correlation is None:
        lines.append("  Pearson correlation: not available.")
    else:
        lines.append("  Pearson correlation (speed limit vs severity code): {:.4f}".format(correlation))
        lines.append("  Note: a lower severity code means a more serious collision.")
    lines.extend(ascii_bar_chart("  Severe collisions by speed limit (%)",
                                 [(r[0], r[3]) for r in table], "%"))

    lines.extend(["", "Q4 - Peak times and days", "------------------------"])
    lines.extend(format_table(["day", "collisions"], by_day))
    lines.extend(ascii_bar_chart("  Collisions by day of week", by_day))
    lines.extend(format_table(["hour", "collisions"], by_hour))
    lines.extend(["", "  Busiest day/hour combinations:"])
    lines.extend(format_table(["day", "hour", "collisions"], peaks))

    if query_result:
        columns, rows = query_result
        lines.extend(["", "ANALYST QUERY", "-------------"])
        lines.extend(format_table(columns, rows))

    lines.append("")
    return lines


def write_outputs(output_dir, report_lines, answers, summary):
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "analysis_report.txt"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(report_lines))
    with open(os.path.join(output_dir, "analysis_results.csv"), "w",
              newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["question", "answer", "value", "detail"])
        writer.writerows(answers)
    with open(os.path.join(output_dir, "summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    for line in report_lines:
        print(line)
    print("Outputs written to: " + os.path.abspath(output_dir))
    LOGGER.info("Outputs written to %s", output_dir)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Road collision analysis tool")
    parser.add_argument("--input", action="append", default=None,
                        help="CSV file or folder (default: Annexe A/stats19_2024.csv)")
    parser.add_argument("--output", default="results", help="folder for output files")
    parser.add_argument("--query", default=None, help="optional read-only SQL query")
    parser.add_argument("--log-level", default="INFO",
                        choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    os.makedirs(args.output, exist_ok=True)

    LOGGER.setLevel(getattr(logging, args.log_level))
    LOGGER.handlers.clear()
    formatter = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    file_handler = logging.FileHandler(os.path.join(args.output, "analysis.log"), mode="w")
    file_handler.setFormatter(formatter)
    LOGGER.addHandler(stream_handler)
    LOGGER.addHandler(file_handler)

    try:
        paths = collect_csv_paths(args.input or [DEFAULT_INPUT])
        raw_rows = load_rows(paths)
        clean, quality = clean_rows(raw_rows)
        if not clean:
            raise ValueError("No valid rows remain after cleaning")
        conn = build_database(clean)

        stats = descriptive_stats(conn)
        totals = severity_totals(conn)
        q1 = question1(conn)
        q2 = question2(conn)
        q3 = question3(conn)
        q4 = question4(conn)
        query_result = run_query(conn, args.query) if args.query else None

        answers = [
            ["Q1: severity by weather", q1[0][0], q1[0][3],
             "Highest share of fatal or serious collisions"],
            ["Q2: road type by casualty rate", q2[0][0], q2[0][2],
             "Average casualties per collision"],
            ["Q3: speed limit vs severity", "correlation", round(q3[1], 4) if q3[1] is not None else "",
             "Pearson correlation of speed limit with severity code"],
            ["Q4: busiest day and hour", "{} at {:02d}:00".format(q4[2][0][0], q4[2][0][1]),
             q4[2][0][2], "Most collisions in one day/hour combination"],
        ]

        summary = {
            "generated": datetime.date.today().isoformat(),
            "source": "DfT STATS19 road collisions 2024, data.gov.uk, Open Government Licence",
            "inputs": [os.path.abspath(p) for p in paths],
            "data_quality": quality,
            "descriptive_statistics": {
                "collisions": stats[0], "mean_casualties": stats[1],
                "mean_severity_code": stats[2], "mean_speed_limit": stats[3],
                "first_date": stats[4], "last_date": stats[5], "speed_outliers": stats[6],
            },
            "severity_totals": [{"severity": r[0], "collisions": r[1]} for r in totals],
            "q1_severity_by_weather": [
                {"weather": r[0], "collisions": r[1], "severe": r[2], "severe_pct": r[3]}
                for r in q1],
            "q2_road_type_casualties": [
                {"road_type": r[0], "collisions": r[1], "avg_casualties": r[2],
                 "total_casualties": r[3]} for r in q2],
            "q3_speed_limit_severity": {
                "rows": [{"speed_limit": r[0], "collisions": r[1], "avg_severity": r[2],
                          "severe_pct": r[3]} for r in q3[0]],
                "pearson_correlation": q3[1],
            },
            "q4_peak_times": {
                "by_day": [{"day": r[0], "collisions": r[1]} for r in q4[0]],
                "by_hour": [{"hour": r[0], "collisions": r[1]} for r in q4[1]],
                "top_combinations": [
                    {"day": r[0], "hour": r[1], "collisions": r[2]} for r in q4[2]],
            },
        }

        report = build_report(paths, quality, stats, totals, q1, q2, q3, q4, query_result)
        write_outputs(args.output, report, answers, summary)
        return 0

    except (ValueError, OSError, sqlite3.Error) as exc:
        LOGGER.error("Analysis failed: %s", exc)
        print("ERROR: " + str(exc))
        return 1
    finally:
        for handler in list(LOGGER.handlers):
            handler.flush()
            handler.close()
            LOGGER.removeHandler(handler)


if __name__ == "__main__":
    sys.exit(main())
