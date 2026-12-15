#!/usr/bin/env python3

import csv
import json
import os
import tempfile
import unittest

import data_analysis_tool as tool

DATA = tool.DEFAULT_INPUT
HEADER = list(tool.REQUIRED_COLUMNS)


def write_csv(path, rows, header=HEADER):
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def sample_row(**changes):
    row = {
        "collision_index": "TEST1", "collision_severity": "2",
        "number_of_vehicles": "2", "number_of_casualties": "1",
        "date": "15/03/2024", "day_of_week": "6", "time": "14:35",
        "road_type": "6", "speed_limit": "30", "weather_conditions": "2",
        "light_conditions": "1", "urban_or_rural_area": "1",
    }
    row.update(changes)
    return row


class AnalysisToolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths = tool.collect_csv_paths([DATA])
        cls.raw = tool.load_rows(cls.paths)
        cls.clean, cls.quality = tool.clean_rows(cls.raw)
        cls.conn = tool.build_database(cls.clean)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_t01_load_annex_a(self):
        self.assertEqual(len(self.raw), 100927)
        self.assertEqual(self.quality["rows_accepted"], 100927)

    def test_t02_missing_required_column(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "bad.csv")
            write_csv(path, [["1", "2024"]], ["collision_index", "date"])
            with self.assertRaises(ValueError):
                tool.load_rows([path])

    def test_t03_duplicate_removed(self):
        row = sample_row()
        clean, quality = tool.clean_rows([row, dict(row)])
        self.assertEqual(len(clean), 1)
        self.assertEqual(quality["exact_duplicates_removed"], 1)

    def test_t04_duplicate_index_removed(self):
        clean, quality = tool.clean_rows([
            sample_row(), sample_row(collision_index="TEST1", time="15:00")])
        self.assertEqual(len(clean), 1)
        self.assertEqual(quality["duplicate_indexes_removed"], 1)

    def test_t05_date_and_time_normalised(self):
        clean, _ = tool.clean_rows([sample_row()])
        self.assertEqual(clean[0]["date"], "2024-03-15")
        self.assertEqual(clean[0]["hour"], 14)
        clean, _ = tool.clean_rows([sample_row(date="2024-03-15", time="9:5")])
        self.assertEqual(clean[0]["date"], "2024-03-15")
        self.assertEqual(clean[0]["hour"], 9)

    def test_t06_missing_numbers_imputed(self):
        clean, quality = tool.clean_rows([
            sample_row(speed_limit="-1", number_of_casualties="-1", number_of_vehicles="")
        ])
        self.assertEqual(len(clean), 1)
        self.assertEqual(quality["imputed_speed_limit"], 1)
        self.assertEqual(quality["imputed_casualties"], 1)
        self.assertEqual(quality["imputed_vehicles"], 1)

    def test_t07_codes_decoded(self):
        clean, _ = tool.clean_rows([sample_row()])
        self.assertEqual(clean[0]["severity_label"], "Serious")
        self.assertEqual(clean[0]["weather_label"], "Raining no high winds")
        self.assertEqual(clean[0]["road_label"], "Single carriageway")
        self.assertEqual(clean[0]["day_label"], "Friday")
        clean, quality = tool.clean_rows([sample_row(weather_conditions="-1")])
        self.assertEqual(clean[0]["weather_label"], "Unknown")
        self.assertEqual(quality["unknown_categories"], 1)

    def test_t08_descriptive_statistics(self):
        stats = tool.descriptive_stats(self.conn)
        self.assertEqual(stats[0], 100927)
        self.assertEqual(stats[4], "2024-01-01")
        self.assertEqual(stats[5], "2024-12-31")
        self.assertAlmostEqual(stats[1], 1.271, places=3)
        self.assertAlmostEqual(stats[2], 2.737, places=3)

    def test_t09_severity_totals(self):
        totals = dict(tool.severity_totals(self.conn))
        self.assertEqual(totals["Fatal"], 1502)
        self.assertEqual(totals["Serious"], 23567)
        self.assertEqual(totals["Slight"], 75858)

    def test_t10_q1_severity_by_weather(self):
        q1 = tool.question1(self.conn)
        self.assertEqual(q1[0][0], "Fine + high winds")
        self.assertAlmostEqual(q1[0][3], 29.95, places=2)
        self.assertEqual(q1[-1][0], "Unknown")
        self.assertAlmostEqual(q1[-1][3], 11.13, places=2)

    def test_t11_q2_road_casualty_rates(self):
        q2 = tool.question2(self.conn)
        self.assertEqual(q2[0][0], "Dual carriageway")
        self.assertAlmostEqual(q2[0][2], 1.385, places=3)
        self.assertEqual(q2[-1][0], "Unknown")

    def test_t12_q3_speed_and_severity(self):
        table, correlation = tool.question3(self.conn)
        self.assertAlmostEqual(correlation, -0.7850, places=4)
        speeds = {r[0]: r[3] for r in table}
        self.assertAlmostEqual(speeds[60], 34.54, places=2)
        self.assertAlmostEqual(speeds[20], 20.94, places=2)

    def test_t13_q4_peak_times(self):
        by_day, by_hour, peaks = tool.question4(self.conn)
        self.assertEqual(by_day[0], ("Friday", 16444))
        busiest_hour = max(by_hour, key=lambda r: r[1])
        self.assertEqual(busiest_hour, (17, 8784))
        self.assertEqual(peaks[0], ("Friday", 15, 1522))

    def test_t14_pearson_helper(self):
        self.assertAlmostEqual(tool.pearson([(1, 1), (2, 2), (3, 3)]), 1.0, places=6)
        self.assertIsNone(tool.pearson([(1, 1)]))

    def test_t15_read_only_query(self):
        columns, rows = tool.run_query(self.conn, "SELECT COUNT(*) AS n FROM collisions")
        self.assertEqual(columns, ["n"])
        self.assertEqual(rows[0][0], 100927)
        with self.assertRaises(ValueError):
            tool.run_query(self.conn, "DELETE FROM collisions")

    def test_t16_cleaned_data_quality(self):
        self.assertEqual(len({r["collision_index"] for r in self.clean}), 100927)
        self.assertTrue(all(r["severity_code"] in tool.SEVERITY for r in self.clean))
        self.assertTrue(all(0 <= r["hour"] <= 23 for r in self.clean))
        self.assertTrue(all(20 <= r["speed_limit"] <= 70 for r in self.clean))

    def test_t17_full_pipeline_writes_outputs(self):
        with tempfile.TemporaryDirectory() as folder:
            code = tool.main(["--input", DATA, "--output", folder, "--log-level", "ERROR"])
            self.assertEqual(code, 0)
            for name in ("analysis_report.txt", "analysis_results.csv",
                         "summary.json", "analysis.log"):
                self.assertTrue(os.path.isfile(os.path.join(folder, name)), name)
            with open(os.path.join(folder, "summary.json"), encoding="utf-8") as handle:
                summary = json.load(handle)
            self.assertEqual(summary["data_quality"]["rows_accepted"], 100927)
            self.assertEqual(summary["q1_severity_by_weather"][0]["weather"], "Fine + high winds")

    def test_t18_empty_folder_raises_error(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                tool.collect_csv_paths([folder])


if __name__ == "__main__":
    unittest.main(verbosity=2)
