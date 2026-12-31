from datetime import date
from pathlib import Path
import unittest

from audit import find_unused_licenses, load_licenses, summarize_by_field


class TestLicenseAudit(unittest.TestCase):
    def test_flags_offboarded_user_even_with_recent_login(self):
        rows = [{
            "user_id": "USR-1",
            "department": "Sales",
            "employee_status": "offboarded",
            "tool": "M365 E3",
            "monthly_cost_eur": "35.70",
            "last_login_date": "2026-12-20",
        }]
        flagged = find_unused_licenses(rows, as_of=date(2026, 12, 31), inactive_days=60)
        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0]["reason"], "offboarded")
        self.assertEqual(flagged[0]["days_inactive"], 11)

    def test_inactivity_threshold_boundary(self):
        rows = [
            {
                "user_id": "USR-60",
                "department": "Finance",
                "employee_status": "active",
                "tool": "Confluence",
                "monthly_cost_eur": "6.00",
                "last_login_date": "2026-11-01",
            },
            {
                "user_id": "USR-59",
                "department": "Finance",
                "employee_status": "active",
                "tool": "Confluence",
                "monthly_cost_eur": "6.00",
                "last_login_date": "2026-11-02",
            },
        ]
        flagged = find_unused_licenses(rows, as_of=date(2026, 12, 31), inactive_days=60)
        self.assertEqual([item["user_id"] for item in flagged], ["USR-60"])
        self.assertEqual(flagged[0]["reason"], "inactive")

    def test_offboarded_and_inactive_is_counted_once(self):
        rows = [{
            "user_id": "USR-2",
            "department": "Marketing",
            "employee_status": "offboarded",
            "tool": "Adobe CC",
            "monthly_cost_eur": "62.99",
            "last_login_date": "2026-09-01",
        }]
        flagged = find_unused_licenses(rows, as_of=date(2026, 12, 31), inactive_days=60)
        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0]["reason"], "offboarded")

    def test_summarize_by_field_sorts_by_monthly_savings(self):
        flagged = [
            {"tool": "Jira", "department": "Eng", "cost": 8.50},
            {"tool": "Adobe CC", "department": "Mkt", "cost": 62.99},
            {"tool": "Jira", "department": "Sales", "cost": 8.50},
        ]
        summary = summarize_by_field(flagged, "tool")
        self.assertEqual(summary, [("Adobe CC", 1, 62.99, 755.88), ("Jira", 2, 17.0, 204.0)])

    def test_sample_csv_totals(self):
        csv_path = Path(__file__).resolve().parent.parent / "data" / "licenses.csv"
        rows = load_licenses(csv_path)
        flagged = find_unused_licenses(rows, as_of=date(2026, 12, 31), inactive_days=60)
        monthly_total = round(sum(item["cost"] for item in flagged), 2)
        self.assertEqual(len(rows), 29)
        self.assertEqual(len(flagged), 12)
        self.assertEqual(monthly_total, 276.60)


if __name__ == "__main__":
    unittest.main()
