#!/usr/bin/env python3
"""Lane-1 house check: House style rules, mechanically checkable subset (customize to your own style).

Usage: check_house.py <manifest.json>
Manifest key "house": {"max_words": 450, "min_words": 340}  (both optional)
Fixed checks (always run): zero em-dashes, no LLM-tell sentence openers,
no placeholder leftovers ({{...}}, TODO, [TBD]).
Word count = whitespace-split (wc -w equivalent).
"""
import json, re, sys

EM_DASH = "—"
LLM_TELLS = r"(Moreover|Furthermore|Additionally|Notably|Indeed|It is worth noting|Last but not least)"
PAT_TELL = re.compile(rf"(?:^|[.!?:]\s+|\n\s*){LLM_TELLS}\b")
PAT_PLACEHOLDER = re.compile(r"\{\{|\bTODO\b|\[TBD\]")


def main():
    manifest = json.load(open(sys.argv[1]))
    cfg = manifest.get("house")
    if cfg is None:
        print("SKIP house: not in manifest")
        return 0
    text = open(manifest["target"]).read()
    failures = 0

    n = text.count(EM_DASH)
    if n == 0:
        print("PASS house(em-dash): 0 em-dashes")
    else:
        print(f"FAIL house(em-dash): {n} em-dash(es) found (rule: zero)")
        failures += 1

    tells = [m.group(1) for m in PAT_TELL.finditer(text)]
    if not tells:
        print("PASS house(llm-tells): no LLM-tell sentence openers")
    else:
        print(f"FAIL house(llm-tells): sentence(s) open with {sorted(set(tells))}")
        failures += 1

    ph = PAT_PLACEHOLDER.findall(text)
    if not ph:
        print("PASS house(placeholders): no {{...}}/TODO/[TBD] leftovers")
    else:
        print(f"FAIL house(placeholders): found {sorted(set(ph))}")
        failures += 1

    words = len(text.split())
    if "max_words" in cfg:
        if words <= cfg["max_words"]:
            print(f"PASS house(length): {words} words <= {cfg['max_words']}")
        else:
            print(f"FAIL house(length): {words} words > {cfg['max_words']}")
            failures += 1
    if "min_words" in cfg:
        if words >= cfg["min_words"]:
            print(f"PASS house(length-min): {words} words >= {cfg['min_words']}")
        else:
            print(f"FAIL house(length-min): {words} words < {cfg['min_words']}")
            failures += 1

    print(f"house: {failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
