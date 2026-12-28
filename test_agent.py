import unittest
from agent import run, extract, retrieve


class Cases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows, cls.board = run()
        cls.r = {x["id"]: x for x in rows}

    def test_1_wrong(self):
        self.assertEqual(self.r[1]["action"], "invalid")

    def test_2_no_answer(self):
        self.assertEqual(self.r[2]["action"], "retry")

    def test_3_withdrawn(self):
        self.assertIn("withdrawn", self.r[3]["reason"])

    def test_4_vague(self):
        self.assertTrue(self.r[4]["human"] and self.r[4]["details"]["slot"] is None)

    def test_5_full(self):
        self.assertIn("full", self.r[5]["reason"])

    def test_6_hazard(self):
        self.assertIn("Urgent", self.r[6]["reason"])

    def test_7_unknown(self):
        self.assertTrue(self.r[7]["human"] and self.r[7]["source"] == "missing")

    def test_8_stop(self):
        self.assertEqual(self.r[8]["action"], "suppress")

    def test_hindi(self):
        self.assertEqual(self.r[9]["details"]["landmark"], "मंदिर")

    def test_prices(self):
        self.assertIn("299", retrieve("What is the visit fee?")[1])

    def test_backfill(self):
        self.assertEqual(self.board["Asha 11:00"], 14)

    def test_safe(self):
        self.assertEqual(sorted(self.board.values()), [9, 10, 12, 13, 14])
