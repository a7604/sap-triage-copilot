---
id: SD-006
module: SD
title: Customer not extended to sales area
typical_priority: P3
keywords: ["customer not created", "sales area", "sales organization", "distribution channel", "division", "XD01", "VD01", "BP", "customer master", "not defined for sales area", "VA01"]
---
## Symptoms
- VA01 error that the customer has not been created for the sales organization / distribution channel / division.
- "new customer cant create order".

## Likely causes
- Customer exists for one sales area only.
- Sales area data was not maintained during onboarding.

## Diagnosis steps
1. Display the customer (BP in S/4HANA, XD03 / VD03 in ECC) and check maintained sales areas.

## Resolution steps
1. Master data team extends the customer to the required sales area (BP in S/4HANA, XD01 / VD01 in ECC), copying from an existing sales area.
2. Retry the order in VA01.

## When to escalate
- The sales area itself does not exist or is not set up (configuration).
- Credit or tax data unclear.

## Notes
Check partner functions (sold-to, ship-to, bill-to, payer) when extending.
