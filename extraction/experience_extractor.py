"""
experience_extractor.py - Accurate professional experience calculation.

Core improvements over naive approach:
  1. Merges overlapping date ranges (prevents double-counting concurrent roles).
  2. Handles 15+ date formats including "to", "till", "'YY" abbreviations.
  3. Explicit mention parsing with "X months" support.
  4. Education-year filter — rejects year-only ranges that look like degree years
     (e.g. "2018-2022" in an education section).
  5. Strict sanity caps on both single-range duration and total.
"""

import re
from datetime import datetime
from dateutil.relativedelta import relativedelta


# ─── Constants ────────────────────────────────────────────────────────────────
_MAX_SINGLE_RANGE_YEARS = 15   # cap for a single job (unlikely > 15 yrs)
_MAX_TOTAL_YEARS = 45
_MIN_CAREER_YEAR = 1990        # anything before 1990 is likely education/copyright

_MONTH_MAP = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    # Expanded: full names
    "january": 1, "february": 2, "march": 3, "april": 4,
    "june": 6, "july": 7, "august": 8, "september": 9,
    "october": 10, "november": 11, "december": 12,
}

_PRESENT_WORDS = {"present", "current", "now", "till date", "ongoing", "today", "date"}

# ── Build a flexible month pattern ────────────────────────────────────────────
_MONTH_PAT = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
    r"\.?"
)

_YEAR_PAT = r"(?:19[89]\d|20[0-3]\d)"          # 1980-2039
_YEAR_SHORT_PAT = r"'?\d{2}"                    # '20 or 20 (2-digit year)
_SEP_PAT = r"\s*(?:[-–—]|to|till|through|until)\s*"   # separators
_PRESENT_PAT = r"(?:present|current|now|till\s+date|ongoing|today)"

# ── Full date range regex (month optional, year required) ──────────────────
_DATE_RANGE_RE = re.compile(
    r"(?:" + _MONTH_PAT + r"[,\s]*)?"          # optional start month
    r"(" + _YEAR_PAT + r")"                     # start year (group 1)
    r"\s*" + _SEP_PAT +
    r"(?:" + _MONTH_PAT + r"[,\s]*)?"          # optional end month
    r"(" + _YEAR_PAT + r"|" + _PRESENT_PAT + r")",  # end year or "present" (group 2)
    re.IGNORECASE,
)

# ── Month+Year range (more precise): "Jan 2020 – Mar 2023" ────────────────
_MONTH_YEAR_RANGE_RE = re.compile(
    r"(" + _MONTH_PAT + r")\s*[,]?\s*(" + _YEAR_PAT + r")"    # start mon+year (g1,g2)
    r"\s*" + _SEP_PAT +
    r"(" + _MONTH_PAT + r"|" + _PRESENT_PAT + r")"              # end month or present (g3)
    r"(?:\s*[,]?\s*(" + _YEAR_PAT + r"))?",                     # optional end year (g4)
    re.IGNORECASE,
)

# ── Explicit "X years [and Y months] of experience" ───────────────────────
_EXPLICIT_YEARS_RE = re.compile(
    r"\b(\d{1,2})\+?\s*(?:years?|yrs?)(?:\s+and\s+(\d{1,2})\s+months?)?"
    r"(?:\s+of)?(?:\s+(?:professional\s+|work\s+|industry\s+)?experience)?\b",
    re.IGNORECASE,
)

# ── Explicit "X months experience" ────────────────────────────────────────
_EXPLICIT_MONTHS_RE = re.compile(
    r"\b(\d{1,2})\s+months?\s+(?:of\s+)?(?:professional\s+)?experience\b",
    re.IGNORECASE,
)

# ── Education year-only ranges to EXCLUDE ("2018 - 2022" typical degree) ──
# Only exclude if both years are within a 6-year span (typical degree duration)
_EDU_YEAR_RANGE_RE = re.compile(
    r"\b(" + _YEAR_PAT + r")\s*[-–—]\s*(" + _YEAR_PAT + r")\b",
    re.IGNORECASE,
)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _parse_month(s: str) -> int:
    if not s:
        return 1
    key = s.strip().rstrip(".").lower()[:9]
    return _MONTH_MAP.get(key, 1)


def _parse_year(s: str) -> int:
    s = s.strip().lstrip("'")
    y = int(s)
    if y < 100:   # 2-digit: 20 -> 2020, 95 -> 1995
        current_year = datetime.now().year
        y = 2000 + y if y <= current_year % 100 + 5 else 1900 + y
    return y


def _to_dt(year: int, month: int = 1) -> datetime:
    return datetime(year, max(1, min(month, 12)), 1)


def _range_months(start_dt: datetime, end_dt: datetime) -> int:
    if end_dt <= start_dt:
        return 0
    delta = relativedelta(end_dt, start_dt)
    return min(delta.years * 12 + delta.months, _MAX_SINGLE_RANGE_YEARS * 12)


def _merge_intervals(intervals: list) -> list:
    """
    Merges overlapping [start_dt, end_dt] intervals to avoid double-counting.
    e.g. [(2020-01, 2022-06), (2021-03, 2023-09)] → [(2020-01, 2023-09)]
    """
    if not intervals:
        return []
    intervals.sort(key=lambda x: x[0])
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        if start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


# ─── Education date filter ─────────────────────────────────────────────────

def _looks_like_edu_year_only(start_year: int, end_year: int) -> bool:
    """
    Returns True if a year-only range looks like an education entry
    (e.g. 2018-2022, span ≤ 6 years) and has no month info.
    These should be excluded from experience calculation.
    """
    span = end_year - start_year
    return 2 <= span <= 6   # typical bachelor/master duration


# ─── Main extractor ───────────────────────────────────────────────────────────

def extract_experience(text: str, is_education_section: bool = False) -> float:
    """
    Returns total professional experience in years (float, 1 decimal).

    Strategy priority:
      1. Explicit "X years [Y months] of experience" mentions → most reliable
      2. Explicit "X months of experience" mentions → convert to years
      3. Date range analysis with overlap merging → accurate timeline
    """
    if not text or not text.strip():
        return 0.0

    now = datetime.now()

    # ── Strategy 1 & 2: Explicit mentions ─────────────────────────────────
    best_explicit_months = 0

    for m in _EXPLICIT_YEARS_RE.finditer(text):
        years = int(m.group(1))
        months = int(m.group(2)) if m.group(2) else 0
        total = years * 12 + months
        if 0 < total <= _MAX_TOTAL_YEARS * 12:
            best_explicit_months = max(best_explicit_months, total)

    for m in _EXPLICIT_MONTHS_RE.finditer(text):
        months = int(m.group(1))
        if 0 < months < 24:  # sanity: explicit month count should be < 2 years
            best_explicit_months = max(best_explicit_months, months)

    if best_explicit_months > 0:
        return round(min(best_explicit_months / 12, _MAX_TOTAL_YEARS), 1)

    # ── Strategy 3: Date range analysis ───────────────────────────────────
    intervals = []

    # Pass A: Month+Year ranges (most precise) — "Jan 2020 – Mar 2023"
    for m in _MONTH_YEAR_RANGE_RE.finditer(text):
        start_mon_str, start_yr_str, end_part, end_yr_str = m.groups()

        try:
            start_year = int(start_yr_str)
            start_month = _parse_month(start_mon_str)

            if end_part.lower().strip() in _PRESENT_WORDS or \
               re.match(_PRESENT_PAT, end_part.strip(), re.IGNORECASE):
                end_year = now.year
                end_month = now.month
            else:
                end_month = _parse_month(end_part)
                end_year = int(end_yr_str) if end_yr_str else start_year + 1

            if start_year < _MIN_CAREER_YEAR or end_year < _MIN_CAREER_YEAR:
                continue
            if start_year > now.year or end_year > now.year + 1:
                continue

            start_dt = _to_dt(start_year, start_month)
            end_dt = _to_dt(end_year, end_month)

            if end_dt > start_dt:
                intervals.append((start_dt, min(end_dt, _to_dt(now.year, now.month))))

        except (ValueError, TypeError):
            continue

    # Pass B: Year-only or year+present ranges — "2019 - Present", "2021 - 2024"
    used_positions = {m.start() for m in _MONTH_YEAR_RANGE_RE.finditer(text)}

    for m in _DATE_RANGE_RE.finditer(text):
        # Skip if already handled by the month+year pass (avoid double-counting)
        if m.start() in used_positions:
            continue

        start_yr_str, end_part = m.group(1), m.group(2)

        try:
            start_year = int(start_yr_str)

            if re.match(_PRESENT_PAT, end_part.strip(), re.IGNORECASE):
                end_year = now.year
                end_month = now.month
            else:
                end_year = int(end_part)
                end_month = 6  # assume mid-year for year-only ranges

            if start_year < _MIN_CAREER_YEAR or end_year < _MIN_CAREER_YEAR:
                continue
            if start_year > now.year or end_year > now.year + 1:
                continue
            if end_year < start_year:
                continue

            # Filter education-style year-only ranges
            if _looks_like_edu_year_only(start_year, end_year):
                continue

            start_dt = _to_dt(start_year, 1)
            end_dt = _to_dt(end_year, end_month)

            if end_dt > start_dt:
                intervals.append((start_dt, min(end_dt, _to_dt(now.year, now.month))))

        except (ValueError, TypeError):
            continue

    if not intervals:
        return 0.0

    # ── Merge overlapping intervals to prevent double-counting ─────────────
    merged = _merge_intervals(intervals)

    total_months = sum(_range_months(s, e) for s, e in merged)
    total_years = round(min(total_months / 12, _MAX_TOTAL_YEARS), 1)

    return total_years
