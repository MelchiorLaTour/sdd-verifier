#!/bin/bash
# handoff-hook.sh — example Claude Code UserPromptSubmit hook for SDD discovery.
#
# Fires when a prompt looks like a deliverable handoff ("finalize it", "ready to
# send", "before I submit") and reminds the model to run Lane-1 by default and
# offer Lane-2 only when the fact-check gate applies. Adapt the regex and wording
# to your own workflow; wire it in settings.json under hooks.UserPromptSubmit.
#
# This file is an EXAMPLE, not part of the plugin install — discovery mechanisms
# are harness-specific. On other agent runtimes, reproduce the idea however that
# runtime injects per-prompt context.
input=$(cat)
prompt=$(printf '%s' "$input" | jq -r '.prompt // empty' 2>/dev/null)

if printf '%s' "$prompt" | grep -qiE 'final(ize|ise|ized|ised)?\b.*(version|draft|doc|it)|ready to (send|submit|ship|hand)|before I (send|submit)|(send|submit|ship) (it|this|the|my)\b|hand(-| )?(it |this )?off|last (pass|check|look) (on|at|before)'; then
  ctx='DELIVERABLE HANDOFF DETECTED (maybe) — if this turn hands off a finished outward-facing deliverable: (1) run the Lane-1 deterministic checks by DEFAULT (sdd-verify — house-style, dates, arithmetic/tally, format) — near-free, do not ask, just run them; (2) run the Lane-2 fact-integrity pass ONLY if the deliverable is built from external, unmemorized facts (audit, comparison from a source, synthesis, ghostwriting) — it is the expensive pass, so offer it in one line and skip it on self-known first-person writing. Not a handoff → skip.'
  printf '%s' "$ctx" | jq -Rs '{hookSpecificOutput:{hookEventName:"UserPromptSubmit",additionalContext:.}}'
fi
