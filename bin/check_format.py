#!/usr/bin/env python3
"""Lane-1 format check: required structure is present, in the required place.

Usage: check_format.py <manifest.json>
Manifest key "format": {"rules": [...]}, each rule one of:
  {"name": "answer-first", "first_lines": 3, "regex": "(?i)recommend"}   # must match within first N lines
  {"name": "table", "present": "^\\|.*\\|"}                              # some line must match
  {"name": "no-drafts", "absent": "DRAFT"}                               # no line may match
  {"name": "verdicts", "count_regex": "^\\| P\\d", "expect": 6}          # matching-line count == expect
"""
import json, re, sys


def main():
    manifest = json.load(open(sys.argv[1]))
    cfg = manifest.get("format")
    if cfg is None:
        print("SKIP format: not in manifest")
        return 0
    lines = open(manifest["target"]).read().splitlines()
    failures = 0

    for r in cfg.get("rules", []):
        name = r["name"]
        if "first_lines" in r:
            n = r["first_lines"]
            hit = next((i + 1 for i, l in enumerate(lines[:n]) if re.search(r["regex"], l)), None)
            if hit:
                print(f"PASS format({name}): /{r['regex']}/ found at line {hit} (within first {n})")
            else:
                where = next((i + 1 for i, l in enumerate(lines) if re.search(r["regex"], l)), None)
                loc = f"first match at line {where}" if where else "no match anywhere"
                print(f"FAIL format({name}): /{r['regex']}/ not in first {n} lines ({loc})")
                failures += 1
        elif "present" in r:
            if any(re.search(r["present"], l) for l in lines):
                print(f"PASS format({name}): /{r['present']}/ present")
            else:
                print(f"FAIL format({name}): /{r['present']}/ not found")
                failures += 1
        elif "absent" in r:
            hits = [i + 1 for i, l in enumerate(lines) if re.search(r["absent"], l)]
            if hits:
                print(f"FAIL format({name}): /{r['absent']}/ found at line(s) {hits}")
                failures += 1
            else:
                print(f"PASS format({name}): /{r['absent']}/ absent")
        elif "count_regex" in r:
            n = sum(1 for l in lines if re.search(r["count_regex"], l))
            if n == r["expect"]:
                print(f"PASS format({name}): {n} matching line(s), expected {r['expect']}")
            else:
                print(f"FAIL format({name}): {n} matching line(s), expected {r['expect']}")
                failures += 1
        else:
            print(f"FAIL format({name}): rule has no known type key")
            failures += 1

    print(f"format: {failures} failure(s) / {len(cfg.get('rules', []))} rule(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
