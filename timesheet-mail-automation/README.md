# Timesheet Mail Automation

This simple Python automation reads email subjects from your mailbox and extracts timesheet data such as date, hours, and optional project details.

## What it does
- connects to your IMAP mail account
- searches messages using IMAP criteria
- reads the subject line of each matching message
- parses timesheet info from the subject
- prints a summary to the console

## Setup

1. Install Python 3.8+.
2. Copy `.env.example` to `.env` and fill in your own values. `.env` is ignored by git, so your password stays on your machine.
3. Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create `.env` with values like:

```ini
IMAP_SERVER=imap.gmail.com
EMAIL_ADDRESS=your.name@example.com
EMAIL_PASSWORD=your-app-password-here
MAILBOX=INBOX
SEARCH_CRITERIA=UNSEEN
```

- `IMAP_SERVER` can be `imap.gmail.com`, `outlook.office365.com`, or your provider.
- `EMAIL_PASSWORD` should be an app password if your provider requires one.
- `SEARCH_CRITERIA` can be `UNSEEN`, `ALL`, or other IMAP search terms.

> For Gmail with 2FA, generate an app password under Google Account > Security > App passwords, then paste that value into `EMAIL_PASSWORD`.

## Subject formats supported

Examples:
- `Timesheet: 2026-04-25 8h Project Alpha`
- `2026-04-25 7.5h ClientX`
- `04/25/2026 8h ProjectA`
- `Timesheet- 04/25 8h`
- `Mon:8 Tue:8 Wed:8 Thu:8 Fri:8 Customer: Acme Project: Alpha`

## Run

```bash
python timesheet_automation.py
```

The script now saves filtered entries to Excel. By default it writes:

```bash
timesheet_2026_04.xlsx
```

The script also supports optional image OCR for message attachments if `pillow` and `pytesseract` are installed. If you want image text parsing, install:

```bash
pip install pillow pytesseract
```

Note: OCR requires the Tesseract binary installed on your machine as well.

If you want a different month or file name, update `.env` with:

```ini
TARGET_YEAR=2026
TARGET_MONTH=4
OUTPUT_FILE=timesheet_april_2026.xlsx
```

## Customization

Adjust `TIMESHEET_PATTERNS` in `timesheet_automation.py` if your email subjects use a different format.
