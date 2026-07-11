# SDD Verifier — a verification gate for non-code LLM deliverables

**SDD** started as "spec-driven development for non-code work": bring the discipline of
spec-first coding frameworks (Spec Kit, Kiro, BMAD) to letters, emails, audits,
comparisons, plans, and research synthesis. We built the full pipeline — triage, tagged
EARS-style specs, criteria linting, story files, verification — and then **measured it**
on a battery of real administrative and writing tasks.

The measurement killed most of it. What survived is this repo: **a three-lane
verification gate** that catches the errors LLMs actually make on non-code deliverables
(fabricated facts, wrong weekdays, silent arithmetic errors, style violations, silent
claim inflation during revisions) at close to zero cost — without any spec ceremony.

## Why verifier-only? (the measured story)

We ran 11 matched task pairs (same task, same model, isolated metered contexts): plain
generation ("BASE") vs the full spec-driven pipeline ("SDD"). Numbers below are from that
single n=11 run with blind single-model judging — treat them as directional, not gospel:

| Finding | Number |
|---|---|
| Full-pipeline token cost | **4.96×** BASE (11.6M vs 2.3M tokens) |
| Full-pipeline dollar cost | **2.84×** BASE |
| Quality delta (blind judges, /30) | **+0.5** (27.5 vs 27.0 — a wash) |
| Correlation of extra spend to quality | **r = −0.15** (paying more did not buy quality) |
| Tasks where the full pipeline clearly earned its cost | **1 of 11** |

Worse than the wash: on the single most expensive task (7.8× tokens), the spec-driven
draft **fabricated** concrete details (a ticket number, a phone number, a person) to fill
out its spec-shaped structure, while the plain draft honestly flagged the gaps. The
ceremony designed to prevent fabrication caused it.

Three components won tasks; they are the product:

1. **Lane-1 deterministic scripts** — date/weekday, arithmetic, format, house style.
   Near-free (they never enter model context; only their short output does). They drove
   most observed wins: caught em-dashes in almost every writing task, caught a trip plan
   whose return flight was scheduled on a day the airline doesn't fly.
2. **Lane-2 fact-integrity pass** — a fresh-context agent that lines every factual claim
   in a draft to an exact source quote or flags it UNSUPPORTED. Expensive (5–9× a plain
   draft), so it is hard-gated to the drafts where fabrication is both likely and costly.
   In testing it blocked a speculative health claim stated as fact and caught unsupported
   claims in ghostwritten material.
3. **The revision-triple** — before editing an existing high-stakes document, state
   *what changes / expected result / what must NOT change*, get a human nod, then edit.
   The single largest quality win in the eval (+6/30): it stopped a revision from quietly
   inflating "improved" into "rebuilt".

Everything else — triage front door, spec templates, criteria linter, story files, plan
documents — measured at zero wins and was cut.

## Architecture

```mermaid
flowchart TD
    D[Finished draft, ready for handoff] --> L1

    subgraph L1 [Lane 1 — deterministic, near-free, ALWAYS runs]
        M[sdd-manifest.json<br/>per-run check config] --> V[verify.sh]
        V --> C1[check_dates.py<br/>weekday ↔ date agreement]
        V --> C2[check_arithmetic.py<br/>inline sums + declared totals]
        V --> C3[check_format.py<br/>structural rules via regex]
        V --> C4[check_house.py<br/>style: em-dashes, LLM-tells, placeholders, length]
    end

    L1 -->|any FAIL| F[GATE: FAIL — fix and re-run]
    L1 -->|all PASS| G{Lane-2 gate:<br/>external source exists AND<br/>facts not memorized by the user?}

    G -->|no — skip, correctly| L3
    G -->|yes| L2

    subgraph L2 [Lane 2 — semantic, expensive, GATED]
        A[Fresh-context agent<br/>one per draft] --> E[Sentence-by-sentence claim extraction]
        E --> T["Evidence table:<br/>SUPPORTED (exact quote) /<br/>UNSUPPORTED / CONTRADICTED"]
        T --> RT[Red-team objections]
    end

    L2 -->|UNSUPPORTED or CONTRADICTED rows| CO[GATE: CONCERNS — human reviews rows verbatim]
    L2 -->|table clean| L3

    L3[Lane 3 — the human<br/>voice, taste, judgment, final sign-off] --> P[GATE: PASS]
```

Division of labor, one line: **deterministic → script (never the LLM); semantic → LLM
localizes evidence (never renders verdicts); judgeable → human.** The model is not
allowed to grade its own work; the strongest thing the verifier can say is "PASS pending
your sign-off."

### The manifest schema (Lane-1 config)

Each run is configured by a small JSON manifest; a check absent from the manifest is
skipped. Full option docs live in each script's docstring.

```json
{
  "target": "/abs/path/to/deliverable.md",
  "dates":      {"year": 2026},
  "arithmetic": {"auto": true,
                 "sums": [{"name": "hours-total", "row_regex": "^\\| Day",
                           "num_regex": "(\\d+)h", "plus": [1], "expect": 10}]},
  "format":     {"rules": [
                  {"name": "answer-first", "first_lines": 3, "regex": "(?i)recommend"},
                  {"name": "table-present", "present": "^\\|.*\\|"},
                  {"name": "no-draft-leftovers", "absent": "DRAFT"},
                  {"name": "row-count", "count_regex": "^\\| P\\d", "expect": 6}]},
  "house":      {"max_words": 450, "min_words": 340}
}
```

| Key | What it checks | When to include |
|---|---|---|
| `dates` | every "Weekday, Month D" string actually falls on that weekday | any plan/schedule/itinerary — cheapest, highest-yield check |
| `arithmetic` | inline sums/products recompute correctly; declared totals match | any deliverable stating derived numbers |
| `format` | required/forbidden patterns, answer-in-first-N-lines, exact row counts | encode the task's structural requirements |
| `house` | em-dashes, LLM-tell sentence openers ("Moreover", "Furthermore"...), `{{placeholders}}`/TODO leftovers, word-count bounds | any outward-facing writing (edit the regexes to your own style rules) |

## What's in the repo

```
skills/sdd-verify/SKILL.md       the gate: manifest authoring, Lane-1 run, Lane-2 gating,
                                 revision-triple, PASS/CONCERNS/FAIL assembly
skills/sdd-fact-check/SKILL.md   Lane 2: the hard gate + the fresh-agent prompt template
bin/verify.sh                    Lane-1 runner (bash)
bin/check_dates.py               weekday/date agreement          (python3, stdlib only)
bin/check_arithmetic.py          sums, products, declared totals (python3, stdlib only)
bin/check_format.py              regex-driven structural rules   (python3, stdlib only)
bin/check_house.py               style rules — customize these   (python3, stdlib only)
examples/handoff-hook.sh         optional Claude Code hook that auto-suggests the verifier
                                 when a prompt looks like "finalize / ready to send"
.claude-plugin/plugin.json       Claude Code plugin manifest
```

## Common use cases

- **Application materials and formal email** — run Lane-1 house/format checks before
  anything outward-facing leaves the door; zero em-dashes, no LLM-tell openers, no
  `{{placeholder}}` left behind.
- **Ghostwritten material (recommendation letters, bios written from someone's notes)** —
  Lane-2's exact-quote evidence table is built for this: every claim in the letter must
  trace to the provided fact sheet or gets flagged UNSUPPORTED. A fabrication in a signed
  letter is the catastrophic case this tool exists for.
- **Plans, itineraries, schedules** — `check_dates.py` catches the classic "Friday,
  January 3" error (it's a Saturday) that both humans and models read straight past.
- **Audits / comparisons / synthesis built from source documents** — Lane-2 verifies the
  output against the sources; `check_arithmetic.py` recomputes the totals.
- **Revisions of documents that already survived review** — the revision-triple prevents
  silent claim inflation and protects lines that must not change.

## When NOT to use it (be specific, save your tokens)

Measured over-fire cases — these are where the full pipeline *lost* in our eval:

- **Short first-person writing from facts the author knows cold** (a two-line email, a
  thank-you note, a message to a friend). The author is their own fact sheet; Lane-2 has
  nothing to check and Lane-1 house rules may be all you want. Our eval paid 3.8× tokens
  on a warm one-line email for a dead quality tie.
- **Anything with no external source document.** Lane-2's whole mechanism is lining claims
  to quotes; with no source, it is theater. Skip it, explicitly.
- **Exploratory / creative drafting** — brainstorms, first drafts, fiction, poetry. A
  verification gate on work whose success criteria don't exist yet just slows the loop.
- **Trivial lookups and conversational answers.** Nothing to verify; the correct amount
  of ceremony is zero.
- **As a spec-authoring / planning framework.** That's the part we measured and cut. If
  you want spec-driven *code* workflows, use the code-native tools (Spec Kit, Kiro,
  OpenSpec); on prose, our data says the spec front door costs ~5× and returns nothing.

Rule of thumb encoded in the skills: **Lane-1 always (it's near-free), Lane-2 only when
(a) an external source exists AND (b) the facts aren't memorized by the human, Lane-3
(human sign-off) always.**

## Portability — including open-source models

Nothing in the core requires Claude or any specific vendor:

- **The check scripts are plain python3 (stdlib only) + bash.** No network calls, no API
  keys, no dependencies. `verify.sh manifest.json` runs identically everywhere a shell
  runs, with any model or no model at all.
- **The skills are plain Markdown** following the open [SKILL.md](https://agentskills.io)
  convention. Any agent runtime that can read a file can follow them; for a bare chat
  model, paste the skill body into the system prompt.
- **The Lane-2 subagent prompt is a self-contained template** (in
  `skills/sdd-fact-check/SKILL.md`). It works with any instruction-following model —
  local Llama/Mistral/Qwen included. One caveat from our design research: weaker models
  are weaker at exact-quote evidence lining; keep the "quote it exactly, paraphrase
  doesn't count" instruction and spot-check the table until you trust your model.
- **Claude Code-specific parts are isolated and optional:** the plugin manifest
  (`.claude-plugin/`) and the example hook (`examples/`). On other runtimes, reproduce
  the hook idea with whatever per-prompt injection that runtime offers, or just invoke
  the verifier manually before handoff.

Minimal non-Claude usage:

```bash
# 1. Lane 1 — works with zero AI
cat > manifest.json <<'EOF'
{"target": "draft.md", "dates": {"year": 2026}, "house": {}}
EOF
bash bin/verify.sh manifest.json

# 2. Lane 2 — with any model: fill the template's <draft-path>/<source-path>,
#    paste it to the model along with the draft + sources, read the table.
```

## Security notes

- **No secrets, no telemetry, no network.** The scripts read the one local file named in
  the manifest and print to stdout. Nothing phones home.
- **Prompt-injection surface:** Lane-2 reads source documents that may contain adversarial
  text. The subagent template instructs the model to treat file contents as data, not
  commands; if your harness has a read-injection guard, keep it on for this pass. Treat
  any third-party source document as untrusted input.
- **The Lane-2 agent sees your draft and sources.** If those are sensitive, run it with a
  local model — the template is model-agnostic precisely so that private material never
  has to leave your machine.
- **This repo contains the tool only.** The evaluation corpus it was measured on contains
  personal data and is not published; the numbers above summarize it.

## Honest limitations

- The eval behind the numbers is n=11, one producer run per cell, single-judge, and the
  judge was the same model family as the producers. Directional evidence, not proof.
- Lane-2 recall is imperfect: published claim-extraction studies show single-digit
  percentages of claims can be silently missed. That's why the output ends with a
  coverage note and why the human stays the recall backstop.
- LLM-as-judge and LLM self-verification are known-unreliable; this design routes around
  that (scripts for the deterministic, quote-lining for the semantic, human for the
  judgment) rather than solving it.

## License

MIT.
