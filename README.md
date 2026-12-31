# saas-license-audit

Small Python script for finding paid SaaS seats that are still assigned to departed employees or have not been used in 60+ days.

Mid-size teams often track departures in HR (Personio/DATEV) while software seats live across separate admin portals (Microsoft 365, Atlassian, Adobe, Slack, Zoom). When an offboarding step gets missed or someone requests a tool for a short project and stops opening it, the seat keeps renewing every month. `audit.py` cross-checks a CSV export of seat assignments and summarizes monthly and annual EUR savings by tool and department.

## Example output

Running the script against the anonymized 29-seat sample dataset in `data/licenses.csv`:

```text
$ python3 audit.py --input data/licenses.csv --as-of 2026-12-31
# SaaS License Audit (2026-12-31)

- Checked licenses: 29 (692.93 EUR/month total spend)
- Flagged licenses: 12 (offboarded or inactive >= 60 days)
- Potential savings: 276.60 EUR/month (3319.20 EUR/year)

## Savings by Tool
| Tool       | Seats | Monthly EUR | Annual EUR |
|------------|-------|-------------|------------|
| Adobe CC   | 2     | 125.98      | 1511.76    |
| M365 E3    | 2     | 71.40       | 856.80     |
| Zoom       | 3     | 41.97       | 503.64     |
| Jira       | 2     | 17.00       | 204.00     |
| Confluence | 2     | 12.00       | 144.00     |
| Slack Pro  | 1     | 8.25        | 99.00      |

## Savings by Department
| Department  | Seats | Monthly EUR | Annual EUR |
|-------------|-------|-------------|------------|
| Marketing   | 3     | 112.68      | 1352.16    |
| Engineering | 3     | 77.49       | 929.88     |
| Sales       | 3     | 58.19       | 698.28     |
| Finance     | 2     | 14.25       | 171.00     |
| Operations  | 1     | 13.99       | 167.88     |
```

The report also prints the individual flagged rows (`User ID`, `Department`, `Tool`, `EUR/mo`, `Inactive Days`, `Reason`) so IT can work through them one by one.

## Usage

Requires Python 3.9+ (standard library only, no third-party packages).

```bash
# Print audit report to terminal
python3 audit.py --input data/licenses.csv

# Change the inactivity window (e.g. 90 days) or pin a reference date
python3 audit.py --input data/licenses.csv --days 90 --as-of 2026-12-31

# Save report as a Markdown file
python3 audit.py --input data/licenses.csv --out reports/2026-12-audit.md
```

## Input CSV columns

The input file expects six columns:

```csv
user_id,department,employee_status,tool,monthly_cost_eur,last_login_date
USR-1001,Engineering,active,M365 E3,35.70,2026-12-30
USR-1004,Marketing,offboarded,Adobe CC,62.99,2026-11-12
USR-1006,Marketing,active,Zoom,13.99,2026-09-25
```

- `employee_status`: `active` or `offboarded` (any `offboarded` row is flagged immediately regardless of last login date).
- `last_login_date`: ISO date (`YYYY-MM-DD`).

## Monthly review workflow

Running the script is only half of the job; how seats are reclaimed matters:

- **Offboarded accounts** are revoked the same day. For Microsoft 365 accounts where a manager still needs incoming email forwarded, convert the mailbox to a free Shared Mailbox first instead of keeping a paid EUR 35.70 E3 license active.
- **Inactive active accounts (60+ days)** get a short 5-day check-in before being moved to a free viewer/basic tier, since some roles only use tools like Adobe CC once a quarter.
- **Annual vs. monthly contracts:** On annual seat commitments, unassigning a license returns it to the free pool for the next new hire rather than reducing the very next monthly bill.

See [docs/monthly-review-process.md](docs/monthly-review-process.md) for the full 1-page HR + IT checklist (including German user check-in template and DSGVO notes).

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
