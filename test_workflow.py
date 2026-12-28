import json
import unittest
from pathlib import Path
from unittest.mock import patch

from agent import CASES, INITIAL, WAIT, Details, extract, graph, retrieve, run, visit


def call(text, **kwargs):
    return graph.invoke(dict(id=101, key="1", text=text, board={}, **kwargs))


class Workflow(unittest.TestCase):
    def test_free_text(self):
        d = extract("My fridge is leaking by City Mall. Please come at 2 pm.")
        self.assertEqual((d["landmark"], d["slot"]), ("City Mall", "14:00"))

    def test_hindi_digits(self):
        d = extract("फ्रिज खराब है, मंदिर के पास, दोपहर २ बजे")
        self.assertEqual((d["landmark"], d["slot"]), ("मंदिर", "14:00"))

    def test_multiple_times(self):
        self.assertTrue(call("AC broken near Mall at 09:00 or 11:00")["human"])

    def test_no_rounding(self):
        self.assertTrue(call("AC broken near Mall at 2:30 pm")["human"])

    def test_missing(self):
        self.assertTrue(call("AC broken at 2 pm")["human"])

    def test_known_question(self):
        r = call("What is the visit fee?")
        self.assertFalse(r["human"])
        self.assertEqual(r["action"], "collect")
        self.assertIn("299", r["log"][-1])

    def test_hindi_fee(self):
        self.assertEqual(call("विजिट का चार्ज कितना है?")["source"], "visit")

    def test_mixed_question(self):
        self.assertEqual(retrieve("visit fee and repair cost?")[0], "missing")

    def test_payment(self):
        self.assertEqual(call("Can I pay by UPI?")["source"], "payment")

    def test_hazard_priority(self):
        self.assertIn(
            "Urgent", call("Smoke near Mall at 2 pm. What is the fee?")["reason"]
        )

    def test_prior_opt_out(self):
        self.assertEqual(
            call("AC broken near Mall at 09:00", suppressed=True)["log"], []
        )

    def test_no_release(self):
        self.assertEqual(visit(14, {})["action"], "wait")

    def test_exact_vacancy(self):
        self.assertEqual(visit(14, {}, ["Dev 11:00"])["board"], {"Dev 11:00": 14})

    def test_originals(self):
        self.assertEqual(len(set(INITIAL.values())), 10)
        self.assertTrue(set(INITIAL).isdisjoint(WAIT))

    def test_cancel_backfill(self):
        rows, board = run()
        self.assertEqual(rows[10]["action"], "cancel")
        self.assertEqual(board[INITIAL[11]], 14)

    def test_model_error(self):
        with patch("agent.extract", side_effect=TimeoutError):
            self.assertTrue(call("AC broken near Mall at 2 pm")["human"])

    def test_examples(self):
        examples = Path("training.jsonl").read_text(encoding="utf8").splitlines()
        self.assertEqual(len(examples), 10)
        for line in examples:
            item = json.loads(line)
            self.assertEqual(
                extract(item["input"]),
                Details.model_validate(item["output"]).model_dump(),
            )

    def test_combined_hazard_stop(self):
        r = call("Smoke from AC. Do not call again")
        self.assertTrue(r["human"] and r["suppressed"])

    def test_double_booking(self):
        r = graph.invoke(
            dict(
                id=101,
                key="1",
                text="AC broken near Mall at 2 pm",
                board={"Asha 11:00": 101},
            )
        )
        self.assertTrue(r["human"])
        self.assertEqual(len(r["board"]), 1)

    def test_no_vacancy_batch(self):
        with patch(
            "agent.CASES",
            CASES[:9] + [("1", "Unavailable"), ("1", "Unclear")] + CASES[11:],
        ):
            rows, _ = run()
            self.assertFalse(any(r["log"] for r in rows if r["id"] in WAIT))
