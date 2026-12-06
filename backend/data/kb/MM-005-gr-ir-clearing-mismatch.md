---
id: MM-005
module: MM
title: GR/IR clearing account balance mismatch
typical_priority: P3
keywords: ["GR/IR", "GRIR", "GR IR", "clearing account", "MR11", "MB5S", "balance", "open items", "month end", "reconciliation", "goods receipt invoice receipt", "difference"]
---
## Symptoms
- Finance sees old open balances on the GR/IR clearing account at month end.
- "GR/IR not clearing", "balance on GR IR account for closed POs".

## Likely causes
- Goods received but no invoice posted (or the reverse).
- Quantity differences between GR and invoice that will never be settled.
- PO items closed without matching GR and IR.

## Diagnosis steps
1. Run MB5S to list GR/IR balances by PO and vendor.
2. For a sample PO, compare GR and IR quantities and values in the PO history in ME23N.
3. Confirm with purchasing whether more invoices or deliveries are expected.

## Resolution steps
1. Documents still expected: follow up with AP or the vendor; no clearing yet.
2. No further documents expected: run MR11 in test mode, agree the list with Finance, then post the GR/IR clearing.

## When to escalate
- Large or old balances that need write-off approval.
- Balances caused by wrong account determination.

## Notes
MR11 posts to the general ledger; always run it in test mode first.
