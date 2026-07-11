#!/usr/bin/env python3
"""Lane-1 arithmetic check: stated totals must equal their component sums.

Usage: check_arithmetic.py <manifest.json>
Manifest key "arithmetic":
{
  "auto": true,            # scan prose for explicit "a + b = c" / "c (a x b)" claims
  "sums": [                # declared cross-document consistency sums
    {"name": "track-hours-vs-budget",
     "row_regex": "^\\| \\*\\*[A-C]\\.",   # lines to pull components from
     "num_regex": "(\\d+)h",               # one capture group = the component number
     "plus": [1],                          # literal extra addends
     "expect": 10}                         # required total
  ]
}
"""
import json, re, sys

NUM = r"[$€]?(\d[\d,]*(?:\.\d+)?)"
# "5h weekdays + 2h Sat + 3h Sun = 10h" / "$855 + $110 = $965"
TERM = rf"{NUM}\s*[a-zA-Z%]{{0,3}}(?:\s+[A-Za-z()#/-]+){{0,2}}"
PAT_SUM = re.compile(rf"{TERM}(?:\s*\+\s*{TERM})+\s*=\s*{NUM}")
# "€6,420 (12 × 535)"
PAT_PROD = re.compile(rf"{NUM}\s*\(\s*{NUM}\s*[×x*]\s*{NUM}\s*\)")


def num(s):
    return float(s.replace(",", ""))


def main():
    manifest = json.load(open(sys.argv[1]))
    cfg = manifest.get("arithmetic")
    if cfg is None:
        print("SKIP arithmetic: not in manifest")
        return 0
    text = open(manifest["target"]).read()
    failures = 0
    checked = 0

    if cfg.get("auto"):
        for m in PAT_SUM.finditer(text):
            expr = re.sub(r"\s+", " ", m.group(0))
            parts = [num(n) for n in re.findall(NUM, m.group(0))]
            terms, total = parts[:-1], parts[-1]
            checked += 1
            if abs(sum(terms) - total) < 1e-9:
                print(f"PASS arithmetic(auto): '{expr}'")
            else:
                print(f"FAIL arithmetic(auto): '{expr}' (sum is {sum(terms):g}, not {total:g})")
                failures += 1
        for m in PAT_PROD.finditer(text):
            expr = re.sub(r"\s+", " ", m.group(0))
            total, a, b = num(m.group(1)), num(m.group(2)), num(m.group(3))
            checked += 1
            if abs(a * b - total) < 1e-9:
                print(f"PASS arithmetic(auto): '{expr}'")
            else:
                print(f"FAIL arithmetic(auto): '{expr}' ({a:g} x {b:g} is {a*b:g}, not {total:g})")
                failures += 1

    for s in cfg.get("sums", []):
        parts = []
        for line in text.splitlines():
            if re.search(s["row_regex"], line):
                parts += [num(n) for n in re.findall(s["num_regex"], line)]
        total = sum(parts) + sum(s.get("plus", []))
        checked += 1
        detail = " + ".join(f"{p:g}" for p in parts + [float(x) for x in s.get("plus", [])])
        if not parts:
            print(f"FAIL arithmetic({s['name']}): no components matched row_regex/num_regex")
            failures += 1
        elif abs(total - s["expect"]) < 1e-9:
            print(f"PASS arithmetic({s['name']}): {detail} = {s['expect']}")
        else:
            print(f"FAIL arithmetic({s['name']}): {detail} = {total:g}, expected {s['expect']}")
            failures += 1

    if checked == 0:
        print("PASS arithmetic: nothing to check")
    print(f"arithmetic: {failures} failure(s) / {checked} claim(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
