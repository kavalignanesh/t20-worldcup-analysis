import unittest

import pandas as pd

from analyze import analyze


class AnalyzeTests(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame(
            [
                {"player": "A", "team": "X", "runs": 30, "balls": 20, "wickets": 1},
                {"player": "B", "team": "X", "runs": 20, "balls": 10, "wickets": 2},
                {"player": "A", "team": "Y", "runs": 10, "balls": 10, "wickets": 0},
            ]
        )

    def test_calculates_strike_rate_and_summaries(self):
        result, summaries = analyze(self.frame)
        self.assertEqual(result["strike_rate"].tolist(), [150.0, 200.0, 100.0])
        self.assertEqual(summaries["player_runs"].to_dict(), {"A": 40, "B": 20})
        self.assertEqual(summaries["player_wickets"].to_dict(), {"B": 2, "A": 1})
        self.assertEqual(summaries["team_runs"].to_dict(), {"X": 50, "Y": 10})

    def test_rejects_missing_columns(self):
        with self.assertRaisesRegex(ValueError, "Missing required columns"):
            analyze(self.frame.drop(columns=["balls"]))

    def test_rejects_zero_balls(self):
        self.frame.loc[0, "balls"] = 0
        with self.assertRaisesRegex(ValueError, "more than zero balls"):
            analyze(self.frame)


if __name__ == "__main__":
    unittest.main()
