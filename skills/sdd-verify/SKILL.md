---
name: sdd-verify
description: Run the SDD verifier on a finished non-code deliverable (letter, email, comparison, audit, plan, synthesis) before handoff — Lane-1 deterministic scripts (dates, arithmetic, format, house style) + Lane-2 fact-integrity pass, assembled into a PASS/CONCERNS/FAIL gate that the user adjudicates. Use when handing off a deliverable, when asked to "verify" or "check" a draft, or when a handoff hook offers the verify pass.
---

# sdd-verify — the SDD verifier gate

Three lanes: deterministic → script (never the LLM); semantic → LLM localizes (never
verdicts); judgeable → the human.

**The economy of this skill (measured, not guessed — see the repo README):**
- **Lane 1 is the default reflex, not an offer.** It is near-free and deterministic. Run it
  on any outward-facing draft before handoff — do not ask permission, just run it. It is the
  single most reproducible win (caught house-style violations in ~every writing task on a
  strong model).
- **Lane 2 is gated and expensive.** It costs 5–9× the tokens of a plain draft. Run it ONLY
  when the draft carries external-unmemorized facts (see `sdd-fact-check`'s hard gate). On
  self-known first-person writing or anything with no external source, SKIP it — that is not
  a shortcut, it is the correct call.
- **Revisions ride the triple.** Before editing an existing high-stakes doc, state it first:
  **what changes / expected result / what must NOT change** (voice signatures, locked
  sentences, and every carried-forward correction). This is the one front-end guard that
  earned its cost (it stopped silent claim-inflation like "improved"→"rebuilt"). State the
  triple to the user, get their nod, then edit — never touch a protected line silently.

## 1. Author the per-run manifest

Write `<scratchpad>/sdd-manifest.json` from the deliverable's actual constraints (the task
prompt, spec if one exists, house rules). Include only the checks that apply — a check
absent from the manifest is skipped. Schema (full docs in each script's docstring,
`${CLAUDE_PLUGIN_ROOT}/bin/check_*.py`):

```json
{
  "target": "/abs/path/to/deliverable.md",
  "dates": {"year": 2026},
  "arithmetic": {
    "auto": true,
    "sums": [{"name": "...", "row_regex": "...", "num_regex": "(\\d+)h",
              "plus": [1], "expect": 10}]
  },
  "format": {"rules": [
    {"name": "answer-first", "first_lines": 3, "regex": "(?i)recommend"},
    {"name": "table", "present": "^\\|.*\\|"},
    {"name": "no-drafts", "absent": "DRAFT"},
    {"name": "verdicts", "count_regex": "^\\| P\\d", "expect": 6}
  ]},
  "house": {"max_words": 450, "min_words": 340}
}
```

Guidance per check:
- **dates** — include whenever the deliverable contains weekday-labeled dates (plans,
  schedules, itineraries). Cheapest highest-yield check; when in doubt, include it.
- **arithmetic** — `"auto": true` whenever the deliverable states any inline sum/product;
  add declared `sums` for cross-document or table-total consistency claims.
- **format** — encode the deliverable's structural requirements: recommendation/answer in
  the first N lines, required table/section, forbidden leftovers, exact row counts.
- **house** — always include for outward-facing writing (fixed checks: em-dashes,
  LLM-tell openers, placeholders); add length caps only when the task states them.

## 2. Run Lane 1

```
bash ${CLAUDE_PLUGIN_ROOT}/bin/verify.sh <manifest.json>
```

Per-line PASS/FAIL, then `LANE1: PASS|FAIL`. **Any FAIL line = the gate is FAIL** —
deterministic, non-negotiable. Fix the deliverable and re-run; do not argue with a script.

## 3. Run Lane 2 — gated, and only when it earns

Invoke the `sdd-fact-check` skill (fresh-context agent, sentence-by-sentence extraction,
quote-justified evidence table, red-team objections) — but only after its **hard gate**
passes. The discriminator is **external-unmemorized facts**, not deliverable family:
- **Run it** — the draft's facts come from a source the user hasn't memorized: fact sheets,
  listings, eligibility rules, provided notes, ghostwriting from someone else's material.
  One fresh agent per draft.
- **Skip it (do not spawn)** — short first-person writing from facts the user knows cold, OR
  any draft with no external source to check against. Running it here is pure ceremony tax;
  say "Lane 2 skipped — nothing external to check" and move on.

## 4. Assemble the gate

| Verdict | Condition |
|---|---|
| **FAIL** | any Lane-1 script line failed |
| **CONCERNS** | Lane 1 clean, but Lane 2 surfaced UNSUPPORTED/CONTRADICTED rows or red-team objections — present them to the user unedited, never silently swallowed |
| **PASS** | Lane 1 clean + no UNSUPPORTED/CONTRADICTED + **the user signs** (Lane 3: voice, taste, judgment calls are theirs, with Lane-2 evidence pre-localized so they adjudicate in seconds) |

Report format: the `LANE1:` line, then the Lane-2 UNSUPPORTED/CONTRADICTED summary +
objections verbatim, then the gate verdict. PASS is never self-declared — "PASS pending
the user's sign-off" is the strongest the verifier can say. The user is also the recall
backstop: the Lane-2 table is a starting point, not a closed set.
