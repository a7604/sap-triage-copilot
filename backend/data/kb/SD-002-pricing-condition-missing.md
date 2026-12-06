---
id: SD-002
module: SD
title: Missing or incorrect pricing condition in sales order
typical_priority: P3
keywords: ["pricing", "price missing", "condition missing", "condition record", "PR00", "VK11", "VK13", "pricing error", "wrong price", "net value zero", "mandatory condition", "price not determined"]
---
## Symptoms
- Sales order item shows zero or wrong price; "pricing error: mandatory condition PR00 is missing".
- Order flagged incomplete for pricing; billing blocked.

## Likely causes
- No valid condition record for the customer/material combination on the pricing date.
- Condition record expired or created for a different sales org or distribution channel.
- Price list or customer group changed in the customer master.

## Diagnosis steps
1. In VA02/VA03 open the item conditions and use "Analysis" to see which access failed.
2. Display existing condition records in VK13 and check validity dates and key fields.

## Resolution steps
1. Pricing team creates or corrects the condition record in VK11.
2. In VA02 update pricing on the item (pricing type B or C as agreed) so the new record is picked up.
3. Re-save the order and check the net value.

## When to escalate
- Pricing procedure or access sequence changes (configuration, V/08).
- Disputes about the commercial price.

## Notes
Never key manual prices to work around a missing record unless sales management approves.
