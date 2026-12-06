---
id: MM-003
module: MM
title: Goods receipt blocked because purchase order is not released
typical_priority: P3
keywords: ["PO not released", "purchase order not released", "release strategy", "release", "approval", "ME29N", "ME28", "MIGO", "goods receipt", "not yet released", "PO blocked", "cannot receive", "truck at gate"]
---
## Symptoms
- MIGO goods receipt fails because the purchase order is not yet released.
- "truck at gate but cant do GR against PO", "PO stuck in approval".

## Likely causes
- PO is subject to a release strategy and the approver has not released it.
- PO was changed (e.g. value increase) after release and the release was reset.

## Diagnosis steps
1. Display the PO in ME23N and open the "Release strategy" tab to see the pending release code.
2. Check recent header changes on the PO (Environment > Header changes).

## Resolution steps
1. Ask the approver holding the pending release code to release the PO in ME29N (single) or ME28 (collective).
2. Once released, post the goods receipt in MIGO.
3. If the goods are urgent, the warehouse records the delivery outside SAP and posts the GR as soon as the PO is released.

## When to escalate
- Approver unknown, release strategy looks wrong, or the user asks to bypass the release.
- Release codes or strategies need changing (configuration).

## Notes
Do not advise removing the release strategy; it is an internal control.
