# Notes

Daily notes and what I'm learning, kept in Git so they have history.

> **This repo is public.** Write notes so anyone could read them: no client names, no colleagues' personal details, no salaries, contract terms or passwords. Describe the lesson, not the client.

## Layout

| Folder | What goes in it |
|---|---|
| [`daily/`](daily/) | One note per day, named `YYYY-MM-DD.md` |
| [`learning/`](learning/) | Running pages per topic, built up over time |
| [`templates/`](templates/) | Templates for the [daily note](templates/daily-template.md) and the [weekly status](templates/weekly-status-template.md) |

## Learning pages

- [Claude Code](learning/claude-code.md)
- [Workday](learning/workday.md)
- [Workday hands-on practice guide](learning/workday-hands-on-guide.md): payroll year-end, payroll support, AP and 1099 exercises

## Daily routine

1. Start a Claude Code session with **bk-focus** selected.
2. Say what you did, learned and need to follow up, for example:
   "Notes for today: worked on benefit eligibility rules, learned that…, follow up on…"
3. Claude writes `daily/<today>.md` from the template, adds anything worth keeping to the learning pages, and opens a pull request.

## Weekly status (Fridays)

1. Start a session with **bk-focus** selected and say "Week N status".
2. Claude fills in the [weekly status template](templates/weekly-status-template.md) from that week's daily notes and learning pages.
3. The filled-in status is kept private (a Claude Doc or email draft), not in this repo.
