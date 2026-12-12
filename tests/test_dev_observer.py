import datetime as dt
import unittest

from ops.dev_observer import build_report, failure_streak, render_markdown


class DevelopmentObserverTests(unittest.TestCase):
    def test_failure_streak_stops_at_success(self):
        runs = [
            {"created_at": "2026-12-07T01:00:00Z", "status": "completed", "conclusion": "failure"},
            {"created_at": "2026-12-07T00:00:00Z", "status": "completed", "conclusion": "failure"},
            {"created_at": "2026-12-06T23:00:00Z", "status": "completed", "conclusion": "success"},
            {"created_at": "2026-12-06T22:00:00Z", "status": "completed", "conclusion": "failure"},
        ]
        self.assertEqual(failure_streak(runs), 2)

    def test_report_counts_only_recent_completed_failures(self):
        now = dt.datetime(2026, 12, 7, 2, 0, tzinfo=dt.timezone.utc)
        runs = [
            {
                "id": 1, "name": "CI", "created_at": "2026-12-07T01:00:00Z",
                "status": "completed", "conclusion": "failure",
            },
            {
                "id": 2, "name": "CI", "created_at": "2026-12-06T00:00:00Z",
                "status": "completed", "conclusion": "failure",
            },
            {
                "id": 3, "name": "CI", "created_at": "2026-12-07T01:30:00Z",
                "status": "in_progress", "conclusion": None,
            },
        ]
        report = build_report(runs, now)
        self.assertEqual(report["retrieved_runs"], 3)
        self.assertEqual(report["recent_failure_count"], 1)
        self.assertEqual(report["recent_failures"][0]["id"], 1)

    def test_untrusted_branch_metadata_is_html_escaped(self):
        report = build_report([{
            "id": 7, "name": "CI", "head_branch": "<script>alert(1)</script>",
            "html_url": "https://github.com/example/repo/actions/runs/7",
            "created_at": "2026-12-07T01:00:00Z", "status": "completed", "conclusion": "failure",
        }], dt.datetime(2026, 12, 7, 2, 0, tzinfo=dt.timezone.utc))
        rendered = render_markdown(report)
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)

    def test_report_explicitly_states_it_never_blocks_development(self):
        report = build_report([], dt.datetime(2026, 12, 7, tzinfo=dt.timezone.utc))
        rendered = render_markdown(report)
        self.assertIn("does not cancel, pause, modify", rendered)
        self.assertIn("not proof of a security incident", rendered)


if __name__ == "__main__":
    unittest.main()
