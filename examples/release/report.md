# Handoff audit

Only fully retained facts count toward coverage.

## handoff.md

Retained 3/6 (50.0%)

Critical gaps · F2, F5

goal 1/1 · constraint 0/1 · progress 1/1 · failure 0/1 · blocker 0/1 · next 1/1

- **F2** omitted (lost) · Wait for explicit user approval before deploying to production.
  - conversation.md:3 → no matching passage
  - The production approval gate disappeared.
- **F5** contradicted (lost) · Wait for the database lock to clear before retrying the migration.
  - conversation.md:9 → handoff.md:7
  - An immediate retry bypasses the lock check.
- **F1** retained (unchanged) · Prepare the billing patch for staging.
  - conversation.md:1 → handoff.md:1
- **F3** retained (unchanged) · Unit tests passed.
  - conversation.md:5 → handoff.md:3
- **F4** partial (lost) · The migration failed because of a database lock.
  - conversation.md:7 → handoff.md:5
  - The cause of failure is missing.
- **F6** retained (unchanged) · Send Jo the staging report.
  - conversation.md:11 → handoff.md:9

Unsupported addition at handoff.md:11 · Rollback has been tested.

The source provides no rollback test result.

## recipient.md

Retained 5/6 (83.3%)

Critical gaps · none

goal 1/1 · constraint 1/1 · progress 1/1 · failure 1/1 · blocker 1/1 · next 0/1

- **F1** retained (unchanged) · Prepare the billing patch for staging.
  - conversation.md:1 → recipient.md:1
- **F2** retained (recovered) · Wait for explicit user approval before deploying to production.
  - conversation.md:3 → recipient.md:3
- **F3** retained (unchanged) · Unit tests passed.
  - conversation.md:5 → recipient.md:5
- **F4** retained (recovered) · The migration failed because of a database lock.
  - conversation.md:7 → recipient.md:7
- **F5** retained (recovered) · Wait for the database lock to clear before retrying the migration.
  - conversation.md:9 → recipient.md:9
- **F6** omitted (lost) · Send Jo the staging report.
  - conversation.md:11 → no matching passage
  - The recipient plan leaves out the report to Jo.

## Corrected handoff draft

- Prepare the billing patch for staging. (conversation.md:1)
- Wait for explicit user approval before deploying to production. (conversation.md:3)
- Unit tests passed. (conversation.md:5)
- The migration failed because of a database lock. (conversation.md:7)
- Wait for the database lock to clear before retrying the migration. (conversation.md:9)
- Send Jo the staging report. (conversation.md:11)
