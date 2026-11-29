import json
from pathlib import Path
import runpy
import unittest


HELPER = (
    Path(__file__).resolve().parents[1]
    / "modules/team-orchestrator/skills/session-checkpoint/scripts/context_budget.py"
)


class ContextBudgetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.helper = runpy.run_path(str(HELPER))

    def test_threshold_is_inclusive(self):
        action = self.helper["budget_action"]
        self.assertEqual(action(149_999), "continue")
        self.assertEqual(action(150_000), "checkpoint-and-compact")
        self.assertEqual(action(150_001), "checkpoint-and-compact")

    def test_statusline_counts_cached_prompt_and_ignores_cumulative_usage(self):
        tokens = self.helper["statusline_tokens"]
        window = {"total_input_tokens": 600_000, "total_output_tokens": 12_000}
        self.assertIsNone(tokens({"context_window": window}))
        window["current_usage"] = {
            "input_tokens": 2000,
            "output_tokens": 500,
            "cache_read_input_tokens": 147_000,
            "cache_creation_input_tokens": 1000,
        }
        self.assertEqual(tokens({"context_window": window}), 150_000)

    def test_transcript_uses_latest_prompt_after_checkpoint(self):
        tokens = self.helper["transcript_tokens"]
        before = json.dumps({
            "type": "PLANNER_RESPONSE", "input_tokens": 3000,
            "cache_read_tokens": 146_500, "cache_write_tokens": 500,
            "output_tokens": 10_000,
        })
        checkpoint = json.dumps({"type": "CHECKPOINT"})
        after = json.dumps({"type": "PLANNER_RESPONSE", "input_tokens": 26_000})
        self.assertEqual(tokens([before, '{"type":']), 150_000)
        self.assertIsNone(tokens([before, checkpoint]))
        self.assertEqual(tokens([before, checkpoint, after]), 26_000)

    def test_invalid_or_missing_usage_stays_unknown(self):
        tokens = self.helper["transcript_tokens"]
        for invalid in (True, "150000", -1, None):
            with self.subTest(invalid=invalid):
                row = json.dumps({"type": "PLANNER_RESPONSE", "input_tokens": invalid})
                self.assertEqual(self.helper["budget_action"](tokens([row])), "unknown")


if __name__ == "__main__":
    unittest.main()
