---
id: PP-002
module: PP
title: BOM or routing missing for material
typical_priority: P3
keywords: ["BOM", "bill of material", "routing", "CS01", "CS03", "CA01", "CA03", "no BOM", "routing not found", "CO01", "production version", "task list"]
---
## Symptoms
- Creating a production order in CO01 gives "no BOM found" or "routing not found"; order has no components or operations.
- "prod order empty, no components".

## Likely causes
- BOM or routing not created for the plant.
- Validity date or lot size range does not cover the order.
- Production version missing or inconsistent.

## Diagnosis steps
1. Display the BOM in CS03 for material, plant and usage.
2. Display the routing in CA03.
3. Check production versions in the material master (MRP 4 view).

## Resolution steps
1. Engineering / master data creates or extends the BOM (CS01) and routing (CA01).
2. Correct validity dates or lot size ranges.
3. Recreate the order, or re-read master data in CO02 for orders not yet released.

## When to escalate
- Engineering change management decisions.

## Notes
Master data changes should go through the engineering change process.
