---
id: MM-004
module: MM
title: Invoice blocked for payment due to price or quantity variance
typical_priority: P3
keywords: ["invoice blocked", "blocked for payment", "payment block", "MRBR", "MIRO", "MIR4", "price variance", "quantity variance", "tolerance", "block R", "vendor not paid", "vendor chasing payment"]
---
## Symptoms
- Invoice posted in MIRO but the vendor is not paid; the invoice carries payment block "R" (invoice verification).
- "vendor chasing payment, invoice is blocked", "MIRO warned price variance and now invoice blocked".

## Likely causes
- Invoice price differs from the PO price beyond tolerance.
- Invoiced quantity is higher than the goods received quantity (GR missing or partial).
- Manual payment block set by the AP clerk.

## Diagnosis steps
1. Display the invoice in MIR4 and note the blocking reason per item.
2. Compare PO price and GR quantity in the PO history tab in ME23N.
3. List blocked invoices for the vendor in MRBR.

## Resolution steps
1. Quantity variance: the warehouse posts the missing GR in MIGO; then run MRBR with automatic release to clear the block.
2. Price variance: get buyer approval and release manually in MRBR, or have the buyer correct the PO price.
3. Invoice wrong: request a credit memo from the vendor and post it in MIRO.

## When to escalate
- Any request to change tolerance limits (configuration).
- Repeated blocks for the same vendor that point to a master data problem.

## Notes
Releasing a price block is a business approval, not just a technical step.
