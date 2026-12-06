---
id: SD-003
module: SD
title: Incomplete sales order (incompletion log)
typical_priority: P3
keywords: ["incomplete", "incompletion log", "V.02", "document incomplete", "missing data", "VA02", "incomplete order", "cannot deliver", "cannot bill", "required field"]
---
## Symptoms
- Saving a sales order shows "Document is incomplete"; delivery or billing is not possible.
- "order shows incomplete, dont know what is missing".

## Likely causes
- Mandatory fields missing (e.g. Incoterms, payment terms, PO number, shipping point, price).
- Partner functions (ship-to, payer) missing.

## Diagnosis steps
1. List incomplete orders in V.02.
2. Open the order in VA02 and use Edit > Incompletion log to see each missing field.

## Resolution steps
1. From the incompletion log, jump to each field and fill it in VA02.
2. If the data should come from the customer master, ask master data to correct it so new orders are complete.
3. Save; the order status should no longer be incomplete.

## When to escalate
- Fields required by the log look wrong for the business (incompletion procedure configuration).

## Notes
Check the incompletion log first; most "order not delivering" tickets are solved here.
