import argparse
import csv
from datetime import date
from pathlib import Path


def load_licenses(csv_path):
    with open(csv_path, mode="r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def find_unused_licenses(rows, as_of, inactive_days=60):
    flagged = []
    for row in rows:
        cost = float(row["monthly_cost_eur"])
        days_inactive = (as_of - date.fromisoformat(row["last_login_date"].strip())).days
        status = row["employee_status"].strip().lower()
        if status == "offboarded":
            reason = "offboarded"
        elif days_inactive >= inactive_days:
            reason = "inactive"
        else:
            continue
        flagged.append({
            "user_id": row["user_id"].strip(),
            "department": row["department"].strip(),
            "tool": row["tool"].strip(),
            "cost": cost,
            "days_inactive": days_inactive,
            "reason": reason,
        })
    return flagged


def summarize_by_field(flagged, field):
    totals = {}
    for item in flagged:
        seats, monthly = totals.get(item[field], (0, 0.0))
        totals[item[field]] = (seats + 1, round(monthly + item["cost"], 2))
    rows = [(k, s, m, round(m * 12, 2)) for k, (s, m) in totals.items()]
    return sorted(rows, key=lambda r: (-r[2], r[0]))


def render_table(headers, rows):
    widths = [len(h) for h in headers]
    for row in rows:
        widths = [max(w, len(str(cell))) for w, cell in zip(widths, row)]
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    sep = "|-" + "-|-".join("-" * w for w in widths) + "-|"
    body = [fmt.format(*[str(c) for c in r]) for r in rows]
    return "\n".join([fmt.format(*headers), sep] + body)


def build_report(all_rows, flagged, as_of, inactive_days):
    total_spend = round(sum(float(r["monthly_cost_eur"]) for r in all_rows), 2)
    monthly = round(sum(i["cost"] for i in flagged), 2)
    tool_rows = [(k, s, f"{m:.2f}", f"{y:.2f}") for k, s, m, y in summarize_by_field(flagged, "tool")]
    dept_rows = [(k, s, f"{m:.2f}", f"{y:.2f}") for k, s, m, y in summarize_by_field(flagged, "department")]
    seat_rows = [
        (i["user_id"], i["department"], i["tool"], f"{i['cost']:.2f}", i["days_inactive"], i["reason"])
        for i in flagged
    ]
    return "\n".join([
        f"# SaaS License Audit ({as_of.isoformat()})",
        "",
        f"- Checked licenses: {len(all_rows)} ({total_spend:.2f} EUR/month total spend)",
        f"- Flagged licenses: {len(flagged)} (offboarded or inactive >= {inactive_days} days)",
        f"- Potential savings: {monthly:.2f} EUR/month ({monthly * 12:.2f} EUR/year)",
        "",
        "## Savings by Tool",
        render_table(["Tool", "Seats", "Monthly EUR", "Annual EUR"], tool_rows),
        "",
        "## Savings by Department",
        render_table(["Department", "Seats", "Monthly EUR", "Annual EUR"], dept_rows),
        "",
        "## Flagged Licenses",
        render_table(["User ID", "Department", "Tool", "EUR/mo", "Inactive Days", "Reason"], seat_rows),
    ])


def main():
    parser = argparse.ArgumentParser(description="Spot unused SaaS licenses from a CSV export.")
    parser.add_argument("--input", default="data/licenses.csv", help="Path to CSV license export")
    parser.add_argument("--days", type=int, default=60, help="Inactivity threshold in days (default: 60)")
    parser.add_argument("--as-of", default=date.today().isoformat(), help="Reference date YYYY-MM-DD")
    parser.add_argument("--out", help="Optional path to write Markdown report")
    args = parser.parse_args()

    as_of = date.fromisoformat(args.as_of)
    all_rows = load_licenses(args.input)
    flagged = find_unused_licenses(all_rows, as_of=as_of, inactive_days=args.days)
    report = build_report(all_rows, flagged, as_of=as_of, inactive_days=args.days)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(report + "\n", encoding="utf-8")
        print(f"Wrote report to {args.out} ({len(flagged)} flagged licenses)")
    else:
        print(report)


if __name__ == "__main__":
    main()
