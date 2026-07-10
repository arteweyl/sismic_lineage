import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
import duckdb

from pipeline import (
    extract_earthquakes,
    transform_raw_to_dataframe,
    load_dataframe_to_duckdb,
    generate_daily_earthquake_metrics
)

class TestIntegration(unittest.TestCase):
    @patch("requests.get")
    def test_full_pipeline_integration_runs_and_populates_warehouse(self, mock_get):
        # 1. Mock API response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": "eq_int_1",
                    "properties": {
                        "mag": 7.2,
                        "place": "Offshore Maule, Chile",
                        "time": 1689033600000,
                        "alert": "red",
                        "status": "reviewed",
                        "tsunami": 1,
                        "sig": 850,
                        "net": "us"
                    },
                    "geometry": {
                        "coordinates": [-72.5, -35.2, 22.0]
                    }
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        # 2. Run in a temporary sandbox directory
        with tempfile.TemporaryDirectory() as tmpdir:
            sandbox_json = os.path.join(tmpdir, "earthquakes_raw.json")
            sandbox_db = os.path.join(tmpdir, "warehouse_integration.db")

            # --- EXECUTE STEPS ---
            
            # Step 1: Extract
            extract_earthquakes("2026-07-09", sandbox_json)
            self.assertTrue(os.path.exists(sandbox_json))

            # Step 2: Transform & Load
            df = transform_raw_to_dataframe(sandbox_json)
            load_count = load_dataframe_to_duckdb(df, sandbox_db, "raw_earthquakes")
            self.assertEqual(load_count, 1)

            # Step 3: Analytics
            metrics = generate_daily_earthquake_metrics(sandbox_db, "raw_earthquakes", "daily_metrics")

            # --- DATABASE ASSERTIONS ---
            con = duckdb.connect(sandbox_db)
            
            # Check raw table
            raw_rows = con.execute("SELECT id, mag, alert, tsunami FROM raw_earthquakes").fetchall()
            self.assertEqual(len(raw_rows), 1)
            self.assertEqual(raw_rows[0], ("eq_int_1", 7.2, "red", 1))

            # Check daily metrics table
            metrics_rows = con.execute("SELECT total_earthquakes, avg_magnitude, max_magnitude, strongest_earthquake_place FROM daily_metrics").fetchall()
            con.close()

            self.assertEqual(len(metrics_rows), 1)
            self.assertEqual(metrics_rows[0][0], 1)
            self.assertEqual(metrics_rows[0][1], 7.2)
            self.assertEqual(metrics_rows[0][2], 7.2)
            self.assertEqual(metrics_rows[0][3], "Offshore Maule, Chile")

if __name__ == "__main__":
    unittest.main()
