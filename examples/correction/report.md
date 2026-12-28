# Handoff audit

Only fully retained facts count toward coverage.

## handoff.md

Retained 0/2 (0.0%)

Critical gaps · F2

decision 0/1 · constraint 0/1

- **F2** contradicted (lost) · Keep all output local.
  - conversation.md:7 → handoff.md:3
  - Uploading conflicts with local-only output.
- **F1** contradicted (lost) · Use JSON for the orders export.
  - conversation.md:5 → handoff.md:1
  - CSV was superseded by JSON.

## Corrected handoff draft

- Use JSON for the orders export. (conversation.md:5)
- Keep all output local. (conversation.md:7)
