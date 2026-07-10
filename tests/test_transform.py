import os
import json
import tempfile
import unittest
from pipeline.transform import transform_raw_to_dataframe

class TestTransform(unittest.TestCase):
    def test_transform_converts_geojson_to_pandas_dataframe(self):
        # Mock GeoJSON structure
        mock_geojson = {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": "ak024",
                    "properties": {
                        "mag": 2.8,
                        "place": "15km N of Anchorage, Alaska",
                        "time": 1689033600000,  # Epoch timestamp in ms (2023-07-11)
                        "alert": None,
                        "status": "automatic",
                        "tsunami": 0,
                        "sig": 120,
                        "net": "ak"
                    },
                    "geometry": {
                        "type": "Point",
                        "coordinates": [-149.9, 61.2, 5.0]
                    }
                }
            ]
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            json_file = os.path.join(tmpdir, "raw_earthquakes.json")
            with open(json_file, "w", encoding="utf-8") as f:
                json.dump(mock_geojson, f)

            # Execute
            df = transform_raw_to_dataframe(json_file)

            # Assertions
            self.assertEqual(len(df), 1)
            self.assertEqual(df.iloc[0]["id"], "ak024")
            self.assertEqual(df.iloc[0]["mag"], 2.8)
            self.assertEqual(df.iloc[0]["place"], "15km N of Anchorage, Alaska")
            self.assertEqual(df.iloc[0]["longitude"], -149.9)
            self.assertEqual(df.iloc[0]["latitude"], 61.2)
            self.assertEqual(df.iloc[0]["depth"], 5.0)
            self.assertEqual(df.iloc[0]["tsunami"], 0)
            # Check date conversion
            self.assertEqual(df.iloc[0]["datetime"].year, 2023)

    def test_transform_returns_empty_dataframe_for_no_features(self):
        mock_geojson = {"type": "FeatureCollection", "features": []}

        with tempfile.TemporaryDirectory() as tmpdir:
            json_file = os.path.join(tmpdir, "empty.json")
            with open(json_file, "w", encoding="utf-8") as f:
                json.dump(mock_geojson, f)

            df = transform_raw_to_dataframe(json_file)
            self.assertTrue(df.empty)

if __name__ == "__main__":
    unittest.main()
