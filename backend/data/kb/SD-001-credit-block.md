---
id: SD-001
module: SD
title: Sales order blocked by credit check
typical_priority: P2
keywords: ["credit block", "credit limit", "credit check", "VKM1", "VKM3", "blocked SD documents", "credit limit exceeded", "delivery blocked", "order blocked", "FD32", "UKM_BP", "credit management", "Kreditlimit", "Kreditlimit überschritten", "Kreditsperre", "Auftrag gesperrt"]
---
## Symptoms
- Sales order saved but delivery cannot be created; order status shows credit block.
- "order stuck, says credit limit exceeded", "customer order blocked, truck waiting".

## Likely causes
- Customer exposure (open orders + deliveries + receivables) exceeds the credit limit.
- Overdue invoices trigger a dynamic or oldest-open-item check.
- Credit limit expired or never set.

## Diagnosis steps
1. List blocked documents in VKM1 and find the order.
2. Check the customer's credit exposure and limit (FD32 in ECC, UKM_BP in S/4HANA credit management).
3. Check overdue items with AR.

## Resolution steps
1. Credit controller reviews and releases the order in VKM1 (or VKM3).
2. If the limit is too low, the credit controller raises it per credit policy.
3. After release, create the delivery in VL01N.

## When to escalate
- Release requested without credit controller approval.
- Credit check configuration (credit control area, risk category) seems wrong.

## Notes
Support should never release a credit block itself; it is a finance decision.
