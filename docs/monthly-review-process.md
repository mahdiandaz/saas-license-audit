# Monthly SaaS License Review (HR + IT)

Short checklist for running a 30-minute license review on the first Tuesday of each month.

## 1. Prepare the CSV input

Pull two sources before the meeting:

1. **HR offboarding list (*Austrittsliste*):** Export departures from the last 60 days from Personio or DATEV (`user_id`, `department`, `employee_status`).
2. **Tool usage exports:** Download active seat assignments and `last_login_date` from the admin consoles in scope (Microsoft 365 Admin Center, Atlassian Admin, Adobe Admin Console, Slack, Zoom).

Combine them into the six columns expected by `audit.py`:

```text
user_id,department,employee_status,tool,monthly_cost_eur,last_login_date
```

## 2. Run the audit script

```bash
python3 audit.py --input data/licenses.csv --out reports/2026-12-review.md
```

## 3. Handle the two finding types differently

### A. Offboarded users (`reason = offboarded`)

Revoke on the same day, after checking handover rules:

- **Microsoft 365:** If a manager still needs incoming customer mail forwarded, convert the Exchange mailbox to a **Shared Mailbox** (*Freigegebenes Postfach*) first, then remove the EUR 35.70 E3 license. Keeping a paid E3 seat only for mail forwarding is one of the most common recurring leaks.
- **Jira / Confluence / Slack:** Deactivate the user account so historical tickets, comments, and pages keep their author attribution without billing a seat.
- **Adobe CC / Zoom:** Unassign the license in the admin console so the seat returns to the free pool.

### B. Inactive >= 60 days (`reason = inactive`)

Do not revoke paid seats from active staff without asking first; some roles only open Adobe CC or Zoom once per quarter. Send a short message and wait 5 business days before downgrading to a viewer/basic tier:

> Hallo [Name],
> bei unserem monatlichen Lizenz-Check ist aufgefallen, dass dein **[Tool]**-Zugang seit über 60 Tagen nicht genutzt wurde. Falls du die Lizenz aktuell nicht brauchst, stellen wir dein Konto am Freitag auf den kostenlosen Viewer-/Basic-Tarif um (bei Bedarf jederzeit wieder aktivierbar). Kurze Rückmeldung reicht, falls du sie behalten möchtest.

## 4. Monthly vs. annual billing note

- **Monthly plans:** Removing a seat lowers the next invoice directly.
- **Annual seat commitments (*Jahresvertrag mit festem Sitzkontingent*):** Unassigning an unused seat does not shrink the current invoice immediately, but puts the seat back into the available pool so the next new hire does not trigger an add-on purchase. Remaining excess seats are cut before the renewal notice deadline (*Kündigungsfrist*, usually 30-60 days before term end).

## 5. Data privacy (DSGVO)

Raw `last_login_date` exports are used solely for license allocation (purpose limitation / *Zweckbindung*), not for performance tracking. Delete raw exports containing personal email addresses once seat changes are completed, and archive only anonymized IDs or department summaries.
