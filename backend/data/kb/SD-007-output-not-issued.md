---
id: SD-007
module: SD
title: Sales document output (print/email) not issued
typical_priority: P3
keywords: ["output", "print", "invoice not printed", "email not sent", "NACE", "VV31", "VV11", "output type", "SP01", "spool", "order confirmation", "output determination", "BRF+"]
---
## Symptoms
- Order confirmation, delivery note or invoice is not printed or emailed.
- "customer didnt get invoice pdf", "output red in VF02".

## Likely causes
- No output condition record for the customer/output type.
- Output processed with error (printer, email address missing).
- Output set to be sent later (batch) and the job did not run.

## Diagnosis steps
1. Open the document (VA02/VL02N/VF02) > Extras > Output > Header and check status and processing log.
2. Check the spool request in SP01.

## Resolution steps
1. If missing: create the output condition record (VV11 sales, VV21 shipping, VV31 billing).
2. Fix the cause in the log (customer email, printer), then repeat the output from the output screen.

## When to escalate
- Output determination procedure changes (NACE configuration).
- S/4HANA output management (BRF+) issues.

## Notes
In S/4HANA systems using the new output management, output is handled differently; check which framework is active.
