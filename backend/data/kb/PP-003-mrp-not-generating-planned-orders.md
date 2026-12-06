---
id: PP-003
module: PP
title: MRP not generating planned orders
typical_priority: P3
keywords: ["MRP", "planned order", "MD04", "MD02", "MD01N", "MRP run", "no planned orders", "MRP type", "planning file", "requirements not covered", "procurement proposal"]
---
## Symptoms
- MD04 shows requirements without receipts; no planned orders or requisitions created.
- "MRP not working for this material".

## Likely causes
- MRP type in the material master is ND (no planning) or wrong.
- No planning file entry, so the material was skipped in a net-change run.
- Material status blocks planning or procurement.

## Diagnosis steps
1. Check the stock/requirements list in MD04.
2. Check the MRP 1 view (MRP type, lot size) in MM03.
3. Check whether the last MRP run included the plant.

## Resolution steps
1. Correct the MRP type or lot size via master data.
2. Run single-item MRP (MD02, or MD01N in S/4HANA) for the material.
3. Check MD04 for new planned orders.

## When to escalate
- MRP area, planning calendar or scheduling configuration issues.

## Notes
Confirm the material should be planned before changing MRP data.
