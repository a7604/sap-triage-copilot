---
id: FI-001
module: FI
title: FI posting period closed
typical_priority: P2
keywords: ["posting period", "period not open", "period closed", "OB52", "FB50", "FB60", "FB01", "F-02", "month end", "year end", "fiscal year", "account type", "cannot post", "not open"]
---
## Symptoms
- FB50 / FB60 / MIRO / billing fails with "Posting period 012 2026 is not open" (or similar, naming account type and period).
- "cant post journal, period closed", "year end posting blocked".

## Likely causes
- Finance closed the period as part of month-end or year-end close.
- New period not yet opened for the account type (+, A, D, K, M, S).
- Posting date entered in the wrong period.

## Diagnosis steps
1. Read period, year and account type from the error.
2. Display posting period variant settings in OB52 for the company code's variant.
3. Confirm the intended posting date with the user.

## Resolution steps
1. Wrong date: repost with a date inside an open period.
2. Period must be opened: the Finance period-close owner opens it in OB52 (often with an authorization group so only key users can post).
3. Retry the posting; for logistics postings also check the MM period (MM-001).

## When to escalate
- Opening a closed period without Finance controller approval.
- Year-end carry-forward issues.

## Notes
OB52 changes are usually allowed directly in production but must follow the close calendar and be approved.
