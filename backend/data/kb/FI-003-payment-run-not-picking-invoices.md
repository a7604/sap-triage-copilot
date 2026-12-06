---
id: FI-003
module: FI
title: Payment run F110 not picking invoices
typical_priority: P2
keywords: ["F110", "payment run", "automatic payment", "invoice not paid", "exception list", "payment method", "payment block", "house bank", "due date", "proposal", "vendor not paid", "FBL1N"]
---
## Symptoms
- Vendor invoices are missing from the F110 proposal or appear in the exception list.
- "payment run didnt pay vendor X", "F110 proposal empty".

## Likely causes
- Invoice has a payment block (e.g. from invoice verification, see MM-004).
- Invoice not due by the next run date.
- Payment method missing on vendor or invoice, or not allowed in the run parameters.
- No house bank / amount limits in bank determination.

## Diagnosis steps
1. In F110 open the proposal log and the exception list for the vendor.
2. Check the open items in FBL1N: due date, payment block, payment method.
3. Check run parameters (company code, payment methods, next run date).

## Resolution steps
1. Remove the payment block via the owner (MRBR for invoice verification blocks).
2. Correct the payment method on the vendor master or the invoice.
3. Include the vendor and method in the next run or rerun the proposal.

## When to escalate
- Bank determination or payment method configuration (FBZP) changes.
- Payment medium/file generation errors.

## Notes
Never edit a proposal to force payment without Treasury approval.
