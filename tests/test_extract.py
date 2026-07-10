import os
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from pipeline.extract import extract_earthquakes

class TestExtract(unittest.TestCase):
    @patch("requests.get")
    def test_extract_earthquakes_saves_file_and_returns_data(self, mock_get):
        # Mocking requests.get and its response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": "us1000abc",
                    "properties": {"mag": 3.5, "place": "Pacific Ocean"},
                    "geometry": {"coordinates": [-120.0, 34.0, 10.0]}
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        with tempfile.TemporaryDirectory() as tmpdir:
            temp_output = os.path.join(tmpdir, "earthquakes_test.json")
            
            # Execute
            data = extract_earthquakes("2026-07-09", temp_output)
            
            # Assertions
            self.assertEqual(data["type"], "FeatureCollection")
            self.assertEqual(len(data["features"]), 1)
            self.assertEqual(data["features"][0]["id"], "us1000abc")
            self.assertTrue(os.path.exists(temp_output))

if __name__ == "__main__":
    unittest.main()
