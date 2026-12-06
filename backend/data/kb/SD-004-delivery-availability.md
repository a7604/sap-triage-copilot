---
id: SD-004
module: SD
title: Delivery cannot be created due to availability or schedule lines
typical_priority: P2
keywords: ["delivery", "VL01N", "no schedule lines", "availability check", "ATP", "CO09", "confirmed quantity", "not confirmed", "cannot create delivery", "VL10", "out of stock", "backorder"]
---
## Symptoms
- VL01N fails with "No schedule lines due for delivery up to the selected date" or nothing to deliver.
- Order item has confirmed quantity zero.

## Likely causes
- Stock not available, so the availability check confirmed nothing or a later date.
- Selection date in VL01N earlier than the confirmed delivery date.
- Order blocked (credit, delivery block) or incomplete.

## Diagnosis steps
1. Check schedule lines and confirmed quantities on the item in VA03.
2. Check availability in CO09 and stock in MMBE.
3. Check order header for delivery block, credit block (SD-001) or incompletion (SD-003).

## Resolution steps
1. If stock arrived after the order: rerun the availability check on the item in VA02.
2. Use a selection date in VL01N on or after the confirmed date.
3. Remove blocks only through the owner (credit control, sales).

## When to escalate
- Backorder rescheduling across many orders.
- Availability check configuration issues.

## Notes
Do not suggest changing the checking group; it affects every order for the material.
