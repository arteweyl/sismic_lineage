import os
import tempfile
import unittest
import pandas as pd
import duckdb
from pipeline.analytics import generate_daily_earthquake_metrics

class TestAnalytics(unittest.TestCase):
    def test_generate_daily_metrics_aggregates_correctly(self):
        # Create sample data
        df = pd.DataFrame([
            {"id": "eq1", "mag": 2.5, "place": "Fiji", "tsunami": 0},
            {"id": "eq2", "mag": 6.8, "place": "Indonesia", "tsunami": 1},
            {"id": "eq3", "mag": 4.5, "place": "California", "tsunami": 0}
        ])

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_db = os.path.join(tmpdir, "test_warehouse.db")
            
            # Seed the database with the raw data table
            con = duckdb.connect(temp_db)
            con.execute("CREATE TABLE raw_earthquakes AS SELECT * FROM df")
            con.close()

            # Execute
            metrics = generate_daily_earthquake_metrics(temp_db, "raw_earthquakes", "daily_metrics")

            # Assertions
            # Expected schema of metrics tuple: (date, count, avg_mag, max_mag, tsunami_count, strongest_place)
            self.assertIsNotNone(metrics)
            self.assertEqual(metrics[1], 3)           # Total earthquakes count
            self.assertEqual(metrics[2], 4.6)           # Average: (2.5 + 6.8 + 4.5) / 3 = 4.6
            self.assertEqual(metrics[3], 6.8)           # Maximum magnitude
            self.assertEqual(metrics[4], 1)             # Tsunami alerts count
            self.assertEqual(metrics[5], "Indonesia")   # Location of strongest earthquake

if __name__ == "__main__":
    unittest.main()
