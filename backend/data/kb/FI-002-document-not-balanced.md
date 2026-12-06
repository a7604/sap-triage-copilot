---
id: FI-002
module: FI
title: Accounting document not balanced
typical_priority: P3
keywords: ["balance in transaction currency", "not balanced", "debit credit", "document not balanced", "FB50", "F-02", "FB01", "difference", "balance not zero", "journal entry", "rounding"]
---
## Symptoms
- Posting fails with "Balance in transaction currency" and a small or large difference amount.
- "JE not posting, says balance", "debit and credit not same".

## Likely causes
- User entered debit and credit totals that do not match.
- Tax amount not calculated (tax code set but "calculate tax" not ticked).
- Rounding differences with foreign currency.

## Diagnosis steps
1. Display the document overview in the entry screen and compare debit and credit totals.
2. Check tax lines and whether "Calculate tax" is selected.
3. For foreign currency, check exchange rate and local currency amounts.

## Resolution steps
1. Correct the line amounts so the total balance is zero.
2. Tick "Calculate tax" or enter the tax amount manually as per policy.
3. Post or park the document for approval.

## When to escalate
- Imbalances coming from interfaces or automatic postings (not manual entry).

## Notes
For uploads (e.g. LSMW, custom programs), fix the source file rather than editing in SAP.
