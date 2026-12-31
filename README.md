# saas-license-audit

Small Python script for finding paid SaaS seats still assigned to departed employees or unused for 60+ days.

HR tracks departures in tools like Personio or DATEV while software licenses sit across separate admin portals (Microsoft 365, Atlassian, Adobe, Slack, Zoom). When an offboarding step gets skipped, or someone asks for a tool for one short project and never opens it again, the seat keeps renewing every month. `audit.py` reads a CSV export of seat assignments and breaks down monthly and annual EUR savings by tool and department.

## Sample output

![Sample CLI output](docs/output.png)

Running against the anonymized 29-seat sample in `data/licenses.csv` flags 12 seats (`276.60 EUR/month` or `3,319.20 EUR/year`) and also prints each flagged row (`User ID`, `Department`, `Tool`, `EUR/mo`, `Inactive Days`, `Reason`) so IT can go through them one by one.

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

```csv
user_id,department,employee_status,tool,monthly_cost_eur,last_login_date
USR-1001,Engineering,active,M365 E3,35.70,2026-12-30
USR-1004,Marketing,offboarded,Adobe CC,62.99,2026-11-12
USR-1006,Marketing,active,Zoom,13.99,2026-09-25
```

- `employee_status`: `active` or `offboarded` (any `offboarded` row gets flagged right away regardless of last login date).
- `last_login_date`: ISO date (`YYYY-MM-DD`).

## Monthly review notes

Reclaiming seats needs a few practical guardrails in real companies:

- Offboarded accounts should be revoked the same day. If a manager still needs incoming mail forwarded on Microsoft 365, convert the mailbox to a free Shared Mailbox first instead of keeping a paid EUR 35.70 E3 license around.
- Active accounts inactive for 60+ days get a quick 5-day check-in before moving down to a free viewer tier, since some teams only open tools like Adobe CC once a quarter.
- On annual seat contracts, unassigning a seat puts it back in the free pool for the next hire rather than dropping the next invoice right away.

The full 1-page HR + IT checklist (with a German check-in message and DSGVO notes) is in [docs/monthly-review-process.md](docs/monthly-review-process.md).

## Tests

```bash
python3 -m unittest discover -s tests
```

## License

MIT
