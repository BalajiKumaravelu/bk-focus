# Workday US Benefits & Payroll Configuration Checklist

A configuration checklist for a US Workday HCM implementation covering **Benefits** (B-01 to B-41) and **Payroll** (P-01 to P-38).

- File: [`benefits-payroll-checklist.csv`](benefits-payroll-checklist.csv)
- Opens in Excel, Google Sheets or any spreadsheet tool.
- The working copy, with a Status dropdown and a progress summary, is kept as a Claude Sheet. This file is the versioned snapshot.

## Columns

| Column | What it holds |
|---|---|
| ID | `B-xx` for Benefits, `P-xx` for Payroll |
| Module | Benefits or Payroll |
| Area | Grouping within the module (Foundation, Rules, Tax, Payments, ...) |
| Configuration Item | What is being configured |
| Status | Not started / In progress / Done / N/A |
| Owner | Who is responsible (fill in per project) |
| What to configure / key decisions | The setup and the decisions the client must make |
| Key Workday tasks | Typical Workday tasks for the setup |
| Depends on | IDs that should be configured first |
| Notes | Tips, risks and items that need yearly updates |

## Using it on a project

1. Copy the CSV and fill in **Owner** for each item.
2. Mark items that don't apply (for example 403(b)/457 for corporate clients) as **N/A**.
3. Use **Depends on** to plan the build order.
4. **Check task names in your tenant.** Names in "Key Workday tasks" can differ between Workday releases; some entries describe the setup area rather than an exact task name.

## Keep up to date

Some items change every year: IRS limits (HSA, FSA, 401(k)), SUI rates, and catch-up rules. Review those before each plan year.

This checklist is generic and holds no client data. Keep client-specific copies out of this public repository.
