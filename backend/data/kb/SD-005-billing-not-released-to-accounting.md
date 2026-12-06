---
id: SD-005
module: SD
title: Billing document not released to accounting
typical_priority: P2
keywords: ["billing", "not released to accounting", "VFX3", "VF02", "accounting document", "posting block", "account determination", "VKOA", "invoice not in FI", "billing blocked", "release to accounting"]
---
## Symptoms
- Billing document created in VF01 but no accounting document; status "posting block" or error in accounting.
- "invoice created but not in FI", "billing doc stuck".

## Likely causes
- Account determination error (no revenue account found).
- FI posting period closed (see FI-001).
- Billing type set with a posting block on purpose.
- Missing master data such as cost center or profit center.

## Diagnosis steps
1. List blocked billing documents in VFX3 and read the error log.
2. Display the billing document in VF03 and check the accounting status.

## Resolution steps
1. Fix the root cause shown in the log (e.g. ask Finance to open the period).
2. Release the billing document to accounting from VFX3 (or VF02 > Release to accounting).
3. Confirm the accounting document exists.

## When to escalate
- Account determination (VKOA) changes are needed.
- Many billing documents fail at once.

## Notes
VKOA changes are configuration and need a transport; never change it directly in production.
