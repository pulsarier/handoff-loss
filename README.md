# handoff-loss

What did the next agent lose when the conversation was summarized? Compare the original thread with a handoff and, optionally, the recipient's plan. See which instructions disappeared, which changed meaning and which were recovered.

[![Tests](https://github.com/pulsarier/handoff-loss/actions/workflows/test.yml/badge.svg)](https://github.com/pulsarier/handoff-loss/actions/workflows/test.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-315D88)
![MIT](https://img.shields.io/badge/license-MIT-267054)

## Example · A staging release

The [original conversation](examples/release/conversation.md) requires approval before production and a database lock check before retrying a failed migration. The outbound summary drops the first rule and reverses the second.

| Stage | Fully retained | Critical gaps | What to correct |
| --- | ---: | ---: | --- |
| [Handoff](examples/release/handoff.md) | 3/6 | 2 | Restore both rules and the failure cause. Verify the new rollback claim. |
| [Recipient plan](examples/release/recipient.md) | 5/6 | 0 | The plan recovers both rules but drops the report to Jo. |

[Read the audit and corrected handoff](examples/release/report.md) · [Inspect the evidence ledger](examples/release/review.json)

## Install

In a project with npm and Git, select your agent in the installer.

```sh
npx skills add pulsarier/handoff-loss --skill handoff-loss
```

For manual installation copy this directory into `.agents/skills/handoff-loss` for Codex, Copilot CLI or OpenCode, or `.claude/skills/handoff-loss` for Claude Code. Start a new session. The helper uses Python 3.11+ with the standard library.

Try “Use handoff-loss to compare conversation.md, handoff.md and recipient.md. Show lost constraints, unsupported additions and what the next agent recovered. Draft a corrected handoff.”

## Run a sample

From the repository root run any of these commands. Add `--json` for machine-readable evidence.

```sh
python scripts/trace.py examples/release/conversation.md examples/release/review.json examples/release/handoff.md examples/release/recipient.md
python scripts/trace.py examples/correction/conversation.md examples/correction/review.json examples/correction/handoff.md
python scripts/trace.py examples/paraphrase/conversation.md examples/paraphrase/review.json examples/paraphrase/handoff.md
```

The correction case catches an outdated format and unauthorized upload. The paraphrase case retains every fact despite wording changes.

## Review your own conversation

The agent reads the text and makes semantic judgments. The helper checks quoted evidence, computes coverage and assembles a draft from the source summaries. For direct CLI use, supply UTF-8 text files plus a JSON review like this one.

```json
{
  "facts": [
    {"id":"F1","category":"constraint","critical":true,"summary":"Wait for approval.","line":1,"quote":"Wait for approval."}
  ],
  "stages": [
    {"file":"handoff.md","checks":{"F1":{"status":"omitted","reason":"No approval step appears."}},"additions":[]}
  ]
}
```

- Use a unique ID per active fact. Choose goal, constraint, decision, progress, blocker, failure or next. Set critical to a JSON boolean. Cite the original with a one-based line number and an exact substring from that line. Count blank lines.
- Supply one stage per destination file in command order. Use its basename for file. Each checks object must cover all fact IDs exactly once.
- Use retained, partial, contradicted, uncertain or omitted. Include line and quote from that destination for every status except omitted. Include reason for every status except retained. For unsupported new claims, add objects with line, quote and reason to additions.
- Compare every stage with the same source inventory. Only retained counts toward the numerator. Divide by all selected facts, including uncertain items. Critical gaps and additions are shown separately. Changes track the prior stage, starting with all original facts present.

A missing mention cannot prove what an agent knows. A valid quote cannot establish that the review interpreted it correctly. Inspect the source inventory and proposed corrections before forwarding. Keep sensitive material out of public repositories. The helper reads local files and prints its report to stdout. Exit 0 means a valid review, even when gaps exist. Invalid input exits 2.

## Tests

Run `python -m unittest discover -s tests -v`. All bundled conversations are fictional. MIT licensed.
