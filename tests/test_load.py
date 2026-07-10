import os
import tempfile
import unittest
import pandas as pd
import duckdb
from pipeline.load import load_dataframe_to_duckdb

class TestLoad(unittest.TestCase):
    def test_load_saves_dataframe_to_duckdb_successfully(self):
        # Create a mock DataFrame
        df = pd.DataFrame([
            {"id": "us1", "mag": 4.5, "place": "Somewhere", "tsunami": 0},
            {"id": "us2", "mag": 6.1, "place": "Japan", "tsunami": 1}
        ])

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_db = os.path.join(tmpdir, "test_warehouse.db")

            # Execute load
            count = load_dataframe_to_duckdb(df, temp_db, "raw_earthquakes")

            # Assertions
            self.assertEqual(count, 2)

            # Query database directly to verify
            con = duckdb.connect(temp_db)
            rows = con.execute("SELECT id, mag, place FROM raw_earthquakes ORDER BY id").fetchall()
            con.close()

            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0], ("us1", 4.5, "Somewhere"))
            self.assertEqual(rows[1], ("us2", 6.1, "Japan"))

    def test_load_returns_zero_for_empty_dataframe(self):
        df = pd.DataFrame()
        with tempfile.TemporaryDirectory() as tmpdir:
            temp_db = os.path.join(tmpdir, "empty_test.db")
            count = load_dataframe_to_duckdb(df, temp_db, "raw_earthquakes")
            self.assertEqual(count, 0)
            self.assertFalse(os.path.exists(temp_db))

if __name__ == "__main__":
    unittest.main()
