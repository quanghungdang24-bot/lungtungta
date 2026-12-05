import os
import tempfile
import unittest
import pandas as pd
from modules.skills.prepare_data import prepare_data

class PrepareDataTests(unittest.TestCase):
    def test_duplicate_and_missing_id_are_accounted(self):
        with tempfile.TemporaryDirectory() as temp:
            source = os.path.join(temp, "input.csv")
            pd.DataFrame([
                {"order_id":"A1","amount":100},
                {"order_id":"A1","amount":100},
                {"order_id":None,"amount":50},
                {"order_id":"A2","amount":999999}
            ]).to_csv(source, index=False)
            clean, quarantine, duplicates, quality = prepare_data(
                [source], ["input.csv"], temp
            )
            self.assertEqual(quality["input_rows"], 4)
            self.assertEqual(quality["clean_rows"] + quality["quarantine_rows"] + quality["duplicate_rows"], 4)
            self.assertTrue(quality["reconciled"])
            self.assertEqual(len(clean), 2)
            self.assertEqual(len(quarantine), 1)
            self.assertEqual(len(duplicates), 1)

if __name__ == "__main__":
    unittest.main()
