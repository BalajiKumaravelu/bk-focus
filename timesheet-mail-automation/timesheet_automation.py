import calendar
import imaplib
import email
import re
import os
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from email.header import decode_header
from email.message import EmailMessage
from io import BytesIO
from typing import Optional, List

from openpyxl import Workbook

try:
    from PIL import Image
    import pytesseract
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

try:
    import dotenv
    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False


def load_env_file() -> None:
    if DOTENV_AVAILABLE:
        dotenv.load_dotenv()
        return

    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return

    with open(env_path, encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


load_env_file()

IMAP_SERVER = os.getenv("IMAP_SERVER", "imap.gmail.com")
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
MAILBOX = os.getenv("MAILBOX", "INBOX")
SEARCH_CRITERIA = os.getenv("SEARCH_CRITERIA", "ALL")
SEARCH_KEYWORD = os.getenv("SEARCH_KEYWORD", "")
SEARCH_KEYWORD_CASE_SENSITIVE = os.getenv("SEARCH_KEYWORD_CASE_SENSITIVE", "False").strip().lower() in {"1", "true", "yes", "y"}
SEARCH_WINDOW_DAYS = int(os.getenv("SEARCH_WINDOW_DAYS", "30"))
TARGET_YEAR = int(os.getenv("TARGET_YEAR", "2026"))
TARGET_MONTH = int(os.getenv("TARGET_MONTH", "4"))
OUTPUT_FILE = os.getenv("OUTPUT_FILE", f"timesheet_{TARGET_YEAR}_{TARGET_MONTH:02}.xlsx")
DEBUG = os.getenv("DEBUG", "False").strip().lower() in {"1", "true", "yes", "y"}


def build_keyword_search_args(terms: List[str]) -> List[str]:
    if not terms:
        return []
    if len(terms) == 1:
        return ["TEXT", f'"{terms[0]}"']

    args: List[str] = []
    for term in terms[:-1]:
        args.extend(["OR", "TEXT", f'"{term}"'])
    args.extend(["TEXT", f'"{terms[-1]}"'])
    return args


def build_search_args(search_criteria: str, keyword: str, year: int, month: int, window_days: int = 0) -> List[str]:
    if window_days and window_days > 0:
        today = datetime.utcnow().date()
        since = (today - timedelta(days=window_days)).strftime("%d-%b-%Y")
        before = (today + timedelta(days=1)).strftime("%d-%b-%Y")
    else:
        first_day = datetime(year, month, 1)
        next_month = month % 12 + 1
        next_year = year + (1 if month == 12 else 0)
        since = first_day.strftime("%d-%b-%Y")
        before = datetime(next_year, next_month, 1).strftime("%d-%b-%Y")

    criteria = search_criteria.strip().upper() if search_criteria else "ALL"
    if criteria in {"UNSEEN", "SEEN"}:
        criteria = "ALL"
    args: List[str] = []
    if criteria == "ALL":
        args.extend(["SINCE", since, "BEFORE", before])
    else:
        args.extend([criteria, "SINCE", since, "BEFORE", before])
    if keyword:
        terms = [item.strip() for item in re.split(r"[;,]", keyword) if item.strip()]
        args.extend(build_keyword_search_args(terms))
    return args


def subject_matches_keywords(subject: str, terms: List[str], case_sensitive: bool) -> bool:
    if not terms:
        return True
    if case_sensitive:
        return any(term in subject for term in terms)
    normalized = subject.lower()
    return any(term.lower() in normalized for term in terms)

TIMESHEET_PATTERNS = [
    re.compile(
        r"time entry[:\-]?\s*(?P<employee>[^-]+?)\s*-\s*(?P<hours>\d+(?:\.\d+)?)\s*hours\s*from\s*(?P<date_start>\d{1,2}/\d{1,2}/\d{2,4})\s*to\s*(?P<date_end>\d{1,2}/\d{1,2}/\d{2,4})",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?P<employee>[^-]+?)\s*-\s*(?:timesheet|time entry|approval|approval by)\s*(?:we|week)\b.*?(?P<date>[A-Za-z]{3,9}(?:[ /]|\s+)\d{1,2}(?:[ /]|\s*,\s*)\d{4})(?:.*?(?P<hours>\d+(?:\.\d+)?)(?:\s*h(?:ours)?)?)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?P<employee>[^-]+?)\s*Timesheet\s*-\s*Week\s*(?P<date>\d{1,2}/\d{1,2}(?:/\d{2,4})?)(?:.*?(?P<hours>\d+(?:\.\d+)?)(?:\s*h(?:ours)?)?)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:timesheet|time entry|approval|approval by)\b.*?(?P<date>[A-Za-z]{3,9}(?:[ /]|\s+)\d{1,2}(?:[ /]|\s*,\s*)\d{4})(?:.*?(?P<hours>\d+(?:\.\d+)?)(?:\s*h(?:ours)?)?)?",
        re.IGNORECASE,
    ),
    re.compile(r"(?P<date>\d{4}-\d{2}-\d{2})\s*(?P<hours>\d+(?:\.\d+)?)h(?:\s*(?P<project>.*))?", re.IGNORECASE),
    re.compile(r"(?P<date>\d{1,2}/\d{1,2}(?:/\d{2,4})?)\s*(?P<hours>\d+(?:\.\d+)?)h(?:\s*(?P<project>.*))?", re.IGNORECASE),
    re.compile(r"(?P<date>[A-Za-z]{3,9}[ /]\d{1,2}[ /]\d{4})", re.IGNORECASE),
    re.compile(r"timesheet[:\-]?\s*(?P<date>\d{4}-\d{2}-\d{2})\s*(?P<hours>\d+(?:\.\d+)?)", re.IGNORECASE),
    re.compile(r"timesheet[:\-]?\s*(?P<date>\d{1,2}/\d{1,2}(?:/\d{2,4})?)\s*(?P<hours>\d+(?:\.\d+)?)", re.IGNORECASE),
]

@dataclass
class TimesheetEntry:
    date: Optional[str] = None
    date_start: Optional[str] = None
    date_end: Optional[str] = None
    hours: float = 0.0
    employee: Optional[str] = None
    project: Optional[str] = None
    customer: Optional[str] = None
    daily_hours: Optional[str] = None
    source_subject: Optional[str] = None
    received_date: Optional[str] = None
    source: Optional[str] = None

DAY_HOUR_PATTERN = re.compile(
    r"\b(?P<day>mon(?:day)?|tue(?:sday)?|wed(?:nesday)?|thu(?:rsday)?|fri(?:day)?|sat(?:urday)?|sun(?:day)?)\.?\s*[:\-]?\s*(?P<hours>\d+(?:\.\d+)?)(?:\s*h(?:ours)?)?\b",
    re.IGNORECASE,
)

PROJECT_PATTERN = re.compile(
    r"\b(?:project|proj|work)\s*(?:name)?\s*[:\-]?\s*(?P<project>[^,;\n\r]+?)(?=\s*(?:customer|client|account|timesheet|mon|tue|wed|thu|fri|sat|sun|$))",
    re.IGNORECASE,
)

CUSTOMER_PATTERN = re.compile(
    r"\b(?:customer|client|account)\s*(?:name)?\s*[:\-]?\s*(?P<customer>[^,;\n\r]+?)(?=\s*(?:project|client|account|timesheet|mon|tue|wed|thu|fri|sat|sun|$))",
    re.IGNORECASE,
)


def parse_date(value: str) -> Optional[datetime]:
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%b/%d/%Y", "%B/%d/%Y", "%b %d %Y", "%B %d %Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def extract_daywise_hours(text: str) -> tuple[Optional[str], float]:
    if not text:
        return None, 0.0
    day_hours = []
    total = 0.0
    for match in DAY_HOUR_PATTERN.finditer(text):
        day = match.group("day").capitalize()
        hours = float(match.group("hours"))
        total += hours
        day_hours.append(f"{day}:{hours}")
    if not day_hours:
        return None, 0.0
    return "; ".join(day_hours), total


def extract_first_date(text: str) -> Optional[str]:
    if not text:
        return None
    date_patterns = [
        r"(?P<date>\d{4}-\d{2}-\d{2})",
        r"(?P<date>\d{1,2}/\d{1,2}/\d{2,4})",
        r"(?P<date>[A-Za-z]{3,9} \d{1,2},? \d{4})",
    ]
    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group("date")
    return None


def extract_employee(text: str) -> Optional[str]:
    if not text:
        return None
    normalized = normalize_subject(text)

    employee_patterns = [
        r"^(?:employee|name|submitted by|by)\s*[:\-]?\s*(?P<employee>[A-Za-z][A-Za-z .&'\\-]+?)(?=\s+(?:Project|Customer|Client|Account|Timesheet|Mon|Tue|Wed|Thu|Fri|Sat|Sun|$))",
        r"\b(?:submitted by|by)\s+(?P<employee>[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})\b",
        r"^(?P<employee>[^-:]+?)\s*[-:]\s*(?:timesheet|time entry|approval|weekly|week)\b",
        r"^Timesheet for\s+(?P<employee>.+?)(?:\s+for|\s+\d|$)",
        r"^(?P<employee>.+?)\s+Timesheet\b",
        r"\bfor\s+(?P<employee>[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})\b",
        r"^(?P<employee>[A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,4})\b",
    ]
    for pattern in employee_patterns:
        match = re.search(pattern, normalized, re.IGNORECASE)
        if match:
            employee = match.group("employee").strip(" -:")
            employee = re.sub(r"^(?:employee|name|submitted by|by)\s*[:\-]\s*", "", employee, flags=re.IGNORECASE).strip()
            if employee:
                return employee
    return None


def extract_project_customer(text: str) -> tuple[Optional[str], Optional[str]]:
    project = None
    customer = None
    project_match = PROJECT_PATTERN.search(text)
    if project_match:
        project = project_match.group("project").strip()
    customer_match = CUSTOMER_PATTERN.search(text)
    if customer_match:
        customer = customer_match.group("customer").strip()

    if not project:
        # fallback: look for generic expressions like "Project Alpha" without a colon or customer anchor
        fallback = re.search(r"\bProject\b\s*(?P<project>[A-Za-z0-9 &_-]+?)(?=\s+(?:Customer|Client|Account|$))", text, re.IGNORECASE)
        if fallback:
            project = fallback.group("project").strip()
    if not customer:
        fallback_cust = re.search(r"\b(?:Customer|Client|Account)\b\s*(?P<customer>[A-Za-z0-9 &_-]+?)(?=\s+(?:Project|$))", text, re.IGNORECASE)
        if fallback_cust:
            customer = fallback_cust.group("customer").strip()

    return project, customer


def enrich_timesheet_entry(entry: TimesheetEntry, text: str) -> TimesheetEntry:
    if not entry or not text:
        return entry
    normalized = normalize_subject(text)
    if not entry.employee:
        entry.employee = extract_employee(normalized)

    project, customer = extract_project_customer(normalized)
    if project and not entry.project:
        entry.project = project
    if customer and not entry.customer:
        entry.customer = customer

    daily_hours, total_hours = extract_daywise_hours(normalized)
    if daily_hours:
        entry.daily_hours = daily_hours
        if entry.hours == 0.0:
            entry.hours = total_hours
    return entry


def entry_in_month(entry: TimesheetEntry, year: int, month: int) -> bool:
    if entry.date_start and entry.date_end:
        start = parse_date(entry.date_start)
        end = parse_date(entry.date_end)
        if not start or not end:
            return False
        first_day = datetime(year, month, 1)
        last_day = datetime(year, month, calendar.monthrange(year, month)[1])
        return start <= last_day and end >= first_day

    if entry.date:
        dt = parse_date(entry.date)
        return bool(dt and dt.year == year and dt.month == month)

    if entry.received_date:
        try:
            received_dt = datetime.fromisoformat(entry.received_date)
        except ValueError:
            try:
                received_dt = email.utils.parsedate_to_datetime(entry.received_date)
            except Exception:
                received_dt = None
        if received_dt:
            return received_dt.year == year and received_dt.month == month

    return False


def entry_in_search_window(entry: TimesheetEntry, year: int, month: int, window_days: int) -> bool:
    if window_days and window_days > 0:
        cutoff_date = datetime.utcnow().date() - timedelta(days=window_days)
        if entry.date:
            dt = parse_date(entry.date)
            if dt:
                return dt.date() >= cutoff_date
        if entry.date_start and entry.date_end:
            start = parse_date(entry.date_start)
            end = parse_date(entry.date_end)
            if start and end:
                return end.date() >= cutoff_date
        if entry.received_date:
            try:
                received_dt = datetime.fromisoformat(entry.received_date)
            except ValueError:
                try:
                    received_dt = email.utils.parsedate_to_datetime(entry.received_date)
                except Exception:
                    received_dt = None
            if received_dt:
                return received_dt.date() >= cutoff_date
        return False

    return entry_in_month(entry, year, month)


def week_label_for_entry(entry: TimesheetEntry) -> str:
    if entry.date_start and entry.date_end:
        start = parse_date(entry.date_start)
        end = parse_date(entry.date_end)
        if start and end:
            return f"{start.strftime('%Y-%m-%d')} to {end.strftime('%Y-%m-%d')}"
    if entry.date:
        dt = parse_date(entry.date)
        if dt:
            week_start = dt - timedelta(days=dt.weekday())
            week_end = week_start + timedelta(days=6)
            return f"{week_start.strftime('%Y-%m-%d')} to {week_end.strftime('%Y-%m-%d')}"
    return "Unknown"


def sanitize_text(text: str) -> str:
    if not text:
        return ""
    cleaned = text.replace("\r\n", "\n").replace("\r", "\n")
    cleaned = re.sub(r"[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]+", " ", cleaned)
    cleaned = re.sub(r"[ \t]+", " ", cleaned)
    return cleaned.strip()


def normalize_subject(subject: str) -> str:
    cleaned = re.sub(r"^(RE:|FW:|FWD:|PR:)\s*", "", subject, flags=re.IGNORECASE)
    return sanitize_text(cleaned)


def infer_hours_from_subject(subject: str, has_explicit_hours: bool) -> float:
    if has_explicit_hours:
        return 0.0
    normalized = subject.lower()
    if "timesheet" in normalized and re.search(r"\b(?:we|week)\b", normalized):
        return 40.0
    return 0.0


def parse_timesheet_subject(subject: str) -> Optional[TimesheetEntry]:
    if not subject:
        return None

    normalized = normalize_subject(subject)
    for pattern in TIMESHEET_PATTERNS:
        match = pattern.search(normalized)
        if not match:
            continue

        if match.groupdict().get("date_start"):
            employee = match.group("employee").strip() if match.group("employee") else None
            if not employee:
                employee = extract_employee(normalized)
            project, customer = extract_project_customer(normalized)
            daily_hours, total_day_hours = extract_daywise_hours(normalized)
            hours = float(match.group("hours")) if match.group("hours") else total_day_hours or 0.0
            return TimesheetEntry(
                date=None,
                date_start=match.group("date_start"),
                date_end=match.group("date_end"),
                hours=hours,
                employee=employee,
                project=project,
                customer=customer,
                daily_hours=daily_hours,
                source_subject=subject,
            )

        date = match.group("date")
        has_explicit_hours = bool(match.groupdict().get("hours"))
        try:
            hours = float(match.group("hours")) if has_explicit_hours else infer_hours_from_subject(normalized, False)
        except (TypeError, ValueError):
            hours = infer_hours_from_subject(normalized, False)

        project = match.groupdict().get("project")
        employee = match.groupdict().get("employee")
        customer = None
        if employee:
            employee = employee.strip()
        if not employee:
            employee = extract_employee(normalized)
        if project:
            project = project.strip()
            if project.lower().startswith("project"):
                project = project[len("project"):].strip(" :-")
            customer_in_project = re.search(r"\b(?:customer|client|account)\b\s*(?P<customer>.+)$", project, re.IGNORECASE)
            if customer_in_project:
                extracted_customer = customer_in_project.group("customer").strip(" :-")
                if extracted_customer:
                    customer = extracted_customer
                project = re.sub(r"\b(?:customer|client|account)\b\s*.+$", "", project, flags=re.IGNORECASE).strip(" :-")

        text_project, text_customer = extract_project_customer(normalized)
        if not project and text_project:
            project = text_project
        if not customer and text_customer:
            customer = text_customer

        daily_hours, total_day_hours = extract_daywise_hours(normalized)
        if daily_hours and hours == 0.0:
            hours = total_day_hours

        return TimesheetEntry(
            date=date,
            hours=hours,
            project=project,
            customer=customer,
            daily_hours=daily_hours,
            employee=employee,
            source_subject=subject,
        )

    daily_hours, total_day_hours = extract_daywise_hours(normalized)
    if daily_hours:
        project, customer = extract_project_customer(normalized)
        employee = extract_employee(normalized)
        date = extract_first_date(normalized)
        return TimesheetEntry(
            date=date,
            hours=total_day_hours,
            project=project,
            customer=customer,
            daily_hours=daily_hours,
            employee=employee,
            source_subject=subject,
        )

    return None


def save_entries_to_excel(
    entries: List[TimesheetEntry],
    output_path: str,
    summary_data: dict,
    monthly_totals: dict,
) -> None:
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Details"
    worksheet.append([
        "Employee",
        "Week",
        "Date Start",
        "Date End",
        "Single Date",
        "Hours",
        "Project",
        "Customer",
        "Daily Hours",
        "Received Date",
        "Source",
        "Subject",
    ])

    for entry in entries:
        worksheet.append([
            sanitize_text(entry.employee or ""),
            sanitize_text(week_label_for_entry(entry)),
            sanitize_text(entry.date_start or ""),
            sanitize_text(entry.date_end or ""),
            sanitize_text(entry.date or ""),
            entry.hours,
            sanitize_text(entry.project or ""),
            sanitize_text(entry.customer or ""),
            sanitize_text(entry.daily_hours or ""),
            sanitize_text(entry.received_date or ""),
            sanitize_text(entry.source or ""),
            sanitize_text(entry.source_subject or ""),
        ])

    summary_sheet = workbook.create_sheet("Summary")
    summary_sheet.append(["Employee", "Week", "Hours"])
    for employee in sorted(summary_data):
        weeks = summary_data[employee]
        for week in sorted(weeks, key=lambda w: datetime.strptime(w.split(' ')[0], "%Y-%m-%d")):
            summary_sheet.append([employee, week, weeks[week]])
        summary_sheet.append([employee, "Monthly Total", monthly_totals[employee]])
        summary_sheet.append(["", "", ""])

    workbook.save(output_path)


def connect_imap(server: str, email_address: str, password: str) -> imaplib.IMAP4_SSL:
    if not email_address or not password:
        raise ValueError("EMAIL_ADDRESS and EMAIL_PASSWORD must be set in environment variables.")

    connection = imaplib.IMAP4_SSL(server)
    try:
        connection.login(email_address, password)
    except imaplib.IMAP4.error as exc:
        raise ValueError(
            "IMAP authentication failed. "
            "Check EMAIL_ADDRESS and EMAIL_PASSWORD in .env. "
            "For Gmail, enable IMAP and use an app password if your account uses 2FA."
        ) from exc
    return connection


def extract_text_from_image_parts(message: EmailMessage) -> str:
    if not OCR_AVAILABLE:
        return ""

    texts: List[str] = []
    for part in message.walk():
        if part.get_content_maintype() != "image":
            continue
        data = part.get_payload(decode=True)
        if not data:
            continue
        try:
            img = Image.open(BytesIO(data))
            text = pytesseract.image_to_string(img)
            if text:
                texts.append(text)
        except Exception:
            continue
    return " ".join(texts).strip()


def extract_text_from_message(message: EmailMessage) -> str:
    texts: List[str] = []
    for part in message.walk():
        if part.get_content_maintype() == "multipart":
            continue
        content_disposition = part.get("Content-Disposition", "") or ""
        if content_disposition.strip().lower().startswith("attachment"):
            continue
        payload = part.get_payload(decode=True)
        if not payload:
            continue
        try:
            text = payload.decode(part.get_content_charset() or "utf-8", errors="replace")
        except Exception:
            continue
        if part.get_content_type() == "text/html":
            text = re.sub(r"<script.*?>.*?</script>", "", text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r"<style.*?>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
            text = re.sub(r"<[^>]+>", " ", text)
        if text:
            texts.append(sanitize_text(text))
    return sanitize_text("\n".join(t for t in texts if t))


def decode_header_value(value: str) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    decoded = []
    for chunk, encoding in parts:
        if isinstance(chunk, bytes):
            decoded.append(chunk.decode(encoding or "utf-8", errors="ignore"))
        else:
            decoded.append(chunk)
    return sanitize_text("".join(decoded))


SKIP_SUBJECT_PATTERNS = [
    re.compile(r"request to submit timesheet", re.IGNORECASE),
    re.compile(r"reminder: monthly timesheet due", re.IGNORECASE),
    re.compile(r"assistnow weekly timesheet .* available", re.IGNORECASE),
    re.compile(r"action required: weekly timesheet data", re.IGNORECASE),
    re.compile(r"timesheet approval for the week ending", re.IGNORECASE),
    re.compile(r"hoa timesheet", re.IGNORECASE),
]

SKIP_BODY_PATTERNS = [
    re.compile(r"action required: weekly timesheet data", re.IGNORECASE),
    re.compile(r"assistnow weekly timesheet .* available", re.IGNORECASE),
    re.compile(r"request to submit timesheet", re.IGNORECASE),
]

def skip_message(subject: str, body: str) -> bool:
    if subject and any(pattern.search(subject) for pattern in SKIP_SUBJECT_PATTERNS):
        return True
    if body and any(pattern.search(body) for pattern in SKIP_BODY_PATTERNS):
        return True
    return False


def fetch_matching_messages(connection: imaplib.IMAP4_SSL, mailbox: str, search_criteria: str, keyword: str, year: int, month: int, window_days: int) -> List[tuple[str, Optional[str], str, str]]:
    connection.select(mailbox)
    search_args = build_search_args(search_criteria, keyword, year, month, window_days)
    status, data = connection.search(None, *search_args)
    if status != "OK":
        raise RuntimeError(f"IMAP search failed: {data}")

    message_ids = data[0].split()
    if DEBUG:
        print(f"DEBUG: message IDs returned by IMAP search: {message_ids}")
    subjects = []
    for msg_id in message_ids:
        status, msg_data = connection.fetch(msg_id, "(RFC822)")
        if status != "OK":
            if DEBUG:
                print(f"DEBUG: failed to fetch message {msg_id}: {status}")
            continue
        raw_email = msg_data[0][1]
        email_message = email.message_from_bytes(raw_email)
        subject = decode_header_value(email_message.get("Subject", ""))
        if DEBUG:
            print(f"DEBUG: fetched subject: {repr(subject)}")
        received = email_message.get("Date", "")
        received_date = None
        if received:
            try:
                received_date = email.utils.parsedate_to_datetime(received).isoformat()
            except Exception:
                received_date = received
        body_text = extract_text_from_message(email_message)
        if DEBUG and body_text:
            snippet = body_text[:200].replace("\n", " ")
            print(f"DEBUG: fetched body text snippet: {repr(snippet)}")
        if skip_message(subject, body_text):
            if DEBUG:
                print(f"DEBUG: skipping notification email subject={repr(subject)}")
            continue
        ocr_text = extract_text_from_image_parts(email_message)
        subjects.append((subject, received_date, body_text, ocr_text))
    return subjects


def main() -> None:
    print("Connecting to IMAP server...")
    print(f"Loaded config: IMAP_SERVER={IMAP_SERVER}, EMAIL_ADDRESS={EMAIL_ADDRESS}, EMAIL_PASSWORD={'set' if EMAIL_PASSWORD else 'missing'}")
    if SEARCH_CRITERIA.strip().upper() in {"UNSEEN", "SEEN"}:
        print(f"Warning: SEARCH_CRITERIA={SEARCH_CRITERIA} filters emails by read state and may exclude already read April mail.")
    if SEARCH_KEYWORD:
        print(f"Searching by keyword: {SEARCH_KEYWORD}")
        if SEARCH_KEYWORD_CASE_SENSITIVE:
            print("Keyword matching is case-sensitive.")
    try:
        connection = connect_imap(IMAP_SERVER, EMAIL_ADDRESS, EMAIL_PASSWORD)
    except ValueError as err:
        print(err)
        return

    effective_search_criteria = SEARCH_CRITERIA
    if SEARCH_CRITERIA.strip().upper() in {"UNSEEN", "SEEN"}:
        effective_search_criteria = "ALL"
        print("Note: UNSEEN/SEEN has been overridden to ALL so both read and unread mail are searched.")
    search_args = build_search_args(effective_search_criteria, SEARCH_KEYWORD, TARGET_YEAR, TARGET_MONTH, SEARCH_WINDOW_DAYS)
    print(f"Selecting mailbox '{MAILBOX}' and searching for '{' '.join(search_args)}'...")
    if DEBUG:
        print("DEBUG mode enabled: fetched subjects and message IDs will be printed.")
    subjects = fetch_matching_messages(connection, MAILBOX, effective_search_criteria, SEARCH_KEYWORD, TARGET_YEAR, TARGET_MONTH, SEARCH_WINDOW_DAYS)
    print(f"Found {len(subjects)} messages.")

    entries = []
    for subject, received_date, body_text, ocr_text in subjects:
        entry = parse_timesheet_subject(subject)
        if entry and body_text:
            entry = enrich_timesheet_entry(entry, body_text)
        if not entry and body_text:
            entry = parse_timesheet_subject(body_text)
            if entry:
                entry.source = "body"
        if entry and ocr_text:
            entry = enrich_timesheet_entry(entry, ocr_text)
        if not entry and ocr_text:
            entry = parse_timesheet_subject(ocr_text)
            if entry:
                entry.source = "ocr"
        if DEBUG or "prash" in subject.lower():
            print(f"DEBUG: subject={repr(subject)}, parsed={entry}")
        if entry:
            entry.received_date = received_date
            if not entry.source:
                entry.source = "subject"
            entries.append(entry)
            if entry.date_start and entry.date_end:
                print(f"Parsed: employee={entry.employee or 'N/A'}, hours={entry.hours}, date_range={entry.date_start} to {entry.date_end}, project={entry.project or 'N/A'}, customer={entry.customer or 'N/A'}, source={entry.source}")
            else:
                print(f"Parsed: date={entry.date}, hours={entry.hours}, project={entry.project or 'N/A'}, customer={entry.customer or 'N/A'}, daily_hours={entry.daily_hours or 'N/A'}, employee={entry.employee or 'N/A'}, source={entry.source}")
        else:
            print(f"Skipped subject: {subject}")

    filtered_entries = [entry for entry in entries if entry_in_search_window(entry, TARGET_YEAR, TARGET_MONTH, SEARCH_WINDOW_DAYS)]
    if filtered_entries:
        summary_data: dict[str, dict[str, float]] = defaultdict(lambda: defaultdict(float))
        monthly_totals: dict[str, float] = defaultdict(float)
        for entry in filtered_entries:
            employee = entry.employee or "Unknown"
            week_label = week_label_for_entry(entry)
            summary_data[employee][week_label] += entry.hours
            monthly_totals[employee] += entry.hours

        save_entries_to_excel(filtered_entries, OUTPUT_FILE, summary_data, monthly_totals)
        print(f"\nTimesheet summary for {TARGET_YEAR}-{TARGET_MONTH:02}:")
        for employee in sorted(summary_data):
            print(f"\nEmployee: {employee}")
            for week in sorted(summary_data[employee], key=lambda w: datetime.strptime(w.split(' ')[0], "%Y-%m-%d")):
                print(f"  Week {week}: {summary_data[employee][week]}h")
            print(f"  Monthly total: {monthly_totals[employee]}h")
        print(f"\nSaved {len(filtered_entries)} entries to {OUTPUT_FILE}")
    else:
        print(f"No valid timesheet entries were found for {TARGET_YEAR}-{TARGET_MONTH:02}.")

    connection.logout()


if __name__ == "__main__":
    main()
