---
id: FI-005
module: FI
title: G/L account or cost center blocked for posting
typical_priority: P3
keywords: ["blocked for posting", "account blocked", "G/L account", "GL account", "cost center blocked", "FS00", "KS02", "KS03", "lock indicator", "cost center", "posting not allowed"]
---
## Symptoms
- Posting fails with "Account X is blocked for posting" or "Cost center X is blocked against direct postings".
- "cannot book expense to this cost center".

## Likely causes
- G/L account blocked by Finance (account replaced or retired).
- Cost center lock indicators set, or cost center validity period ended.

## Diagnosis steps
1. Display the G/L account in FS00 (company code level, block indicators).
2. Display the cost center in KS03: lock indicators and validity dates.

## Resolution steps
1. Confirm with the controller which account or cost center should be used.
2. Repost with the correct account or cost center.
3. If the block is a mistake, the controller removes it in FS00 or KS02.

## When to escalate
- The user asks support to unblock without controller approval.

## Notes
Blocks usually reflect a deliberate org change; suggest the replacement account first.
