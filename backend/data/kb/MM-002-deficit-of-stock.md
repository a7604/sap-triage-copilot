---
id: MM-002
module: MM
title: Deficit of stock on goods issue or transfer
typical_priority: P3
keywords: ["deficit", "deficit of stock", "M7021", "deficit of SL unrestricted-use", "unrestricted use", "negative stock", "goods issue", "GI fails", "MIGO", "MMBE", "stock not available", "batch", "stock is there", "Fehlmenge", "frei verwendbarem Lagerbestand", "Warenausgang", "Bestand"]
---
## Symptoms
- MIGO goods issue or transfer fails with "Deficit of SL Unrestricted-use 10 PC : <material> <plant> <sloc>" (M7021).
- "system says deficit but stock is physically there", "cant issue material to production, stock error".

## Likely causes
- Goods receipt not posted yet (stock arrived physically, not in the system).
- Stock sits in another storage location, batch, or stock type (quality inspection, blocked).
- Stock already consumed by another posting.

## Diagnosis steps
1. Check stock per plant, storage location, batch and stock type in MMBE.
2. Check recent material documents for the material in MB51.
3. Check open purchase orders or inbound deliveries for a missing goods receipt.

## Resolution steps
1. Missing GR: post the goods receipt in MIGO first, then repeat the goods issue.
2. Stock in another storage location: post a transfer posting in MIGO, then issue.
3. Stock in quality inspection or blocked: QM or the warehouse releases it to unrestricted use (QA32 usage decision, or MIGO transfer posting for blocked stock).
4. Wrong batch: re-enter the batch shown in MMBE.

## When to escalate
- Any request to allow negative stock (plant or storage location configuration).
- System stock differs from the physical count and needs an inventory adjustment.

## Notes
Never suggest enabling negative stock as a quick fix; it is a configuration and audit decision.
