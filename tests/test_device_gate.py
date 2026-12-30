import csv, sys, unittest
from datetime import date
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from device_gate import flag_rows, parse_date
class TestGate(unittest.TestCase):
    def rows(self):
        with open(Path(__file__).parents[1]/"examples"/"devices.csv", newline="") as fh: return list(csv.DictReader(fh))
    def test_legal_hold_stop(self):
        out = flag_rows(self.rows(), 90, today=date(2026,12,29))
        hold = [r for r in out if r["device_name"]=="LAPTOP-HOLD"][0]
        self.assertEqual(hold["gate"], "STOP")
    def test_duplicate_flagged(self):
        out = flag_rows(self.rows(), 90, today=date(2026,12,29))
        self.assertTrue(any("duplicate serial" in r["flags"] for r in out))
    def test_stale_and_escrow_flagged(self):
        out = flag_rows(self.rows(), 90, today=date(2026,12,29))
        old = [r for r in out if r["device_name"]=="LAPTOP-OLD"][0]
        self.assertIn("stale", old["flags"]); self.assertIn("escrow", old["flags"])
    def test_parse_date(self):
        self.assertEqual(parse_date("2026-12-29"), date(2026,12,29)); self.assertIsNone(parse_date("junk"))
if __name__ == "__main__": unittest.main()
