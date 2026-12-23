# bk-focus

My personal projects, one folder each.

| Project | What it is |
|---|---|
| Website (`index.md`, `_config.yml`) | A simple static website published with GitHub Pages |
| [`timesheet-mail-automation/`](timesheet-mail-automation/) | A Python script that reads timesheet emails from a mailbox and saves the entries to Excel |
| [`workday-checklist/`](workday-checklist/) | A Workday US Benefits & Payroll configuration checklist (CSV) |
| [`us-status-map/`](us-status-map/) | A Python script that draws a US tile map colored by each state's status |
| [`notes/`](notes/) | Daily notes and learning pages (Claude Code, Workday) |

## Notes

- The website files stay at the top of the repo because GitHub Pages publishes from there. The other project folders are excluded from the site in `_config.yml`.
- Never commit passwords or personal files. Each project keeps its real settings in a local `.env` file, which git ignores.
