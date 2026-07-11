#!/usr/bin/env python3
"""Lane-1 dates check: every weekday label in the target must match the real calendar.

Usage: check_dates.py <manifest.json>
Manifest key "dates": {"year": 2026}  (year optional; falls back to the most
common 4-digit year found in the document).
Deterministic (datetime proleptic Gregorian = the real calendar `cal` uses).
"""
import json, re, sys
from collections import Counter
from datetime import date

WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}

WD = r"(Mon(?:day)?|Tue(?:s|sday)?|Wed(?:nesday)?|Thu(?:r|rs|rsday)?|Fri(?:day)?|Sat(?:urday)?|Sun(?:day)?)"
MO = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t|tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
# "Thu Jul 10" / "Monday, September 1"
PAT_WD_FIRST = re.compile(rf"\b{WD}\.?,?\s+{MO}\.?\s+(\d{{1,2}})\b")
# "Sep 1 (Tuesday)" / "September 1, Tuesday"
PAT_MO_FIRST = re.compile(rf"\b{MO}\.?\s+(\d{{1,2}})\s*[(,]\s*{WD}\b")


def main():
    manifest = json.load(open(sys.argv[1]))
    cfg = manifest.get("dates")
    if cfg is None:
        print("SKIP dates: not in manifest")
        return 0
    text = open(manifest["target"]).read()

    year = cfg.get("year")
    if year is None:
        years = Counter(re.findall(r"\b(20\d\d)\b", text))
        if not years:
            print("FAIL dates: no year in manifest and none found in document")
            return 1
        year = int(years.most_common(1)[0][0])

    failures = 0
    checked = 0
    matches = [(m.group(1), m.group(2), int(m.group(3))) for m in PAT_WD_FIRST.finditer(text)]
    matches += [(m.group(3), m.group(1), int(m.group(2))) for m in PAT_MO_FIRST.finditer(text)]
    for wd, mo, day in matches:
        claimed = wd[:3].lower()
        month = MONTHS[mo[:3].lower()]
        try:
            real = date(year, month, day)
        except ValueError:
            print(f"FAIL dates: '{wd} {mo} {day}' is not a real {year} date")
            failures += 1
            continue
        checked += 1
        real_wd = WEEKDAYS[real.weekday()]
        if claimed == real_wd:
            print(f"PASS dates: '{wd} {mo} {day}' ({real.isoformat()} is {real_wd.capitalize()})")
        else:
            print(f"FAIL dates: '{wd} {mo} {day}' but {real.isoformat()} is a {real_wd.capitalize()}")
            failures += 1
    if checked == 0 and failures == 0:
        print("PASS dates: no weekday-labeled dates found (nothing to check)")
    print(f"dates: {failures} failure(s) / {len(matches)} labeled date(s), year {year}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
