---
id: MM-006
module: MM
title: Material not extended to plant or storage location
typical_priority: P3
keywords: ["material not maintained", "not maintained in plant", "storage location not maintained", "extend material", "MM01", "MMSC", "MM03", "plant view", "material master", "does not exist in plant", "new plant"]
---
## Symptoms
- PO creation, MIGO or a sales order fails with "Material X not maintained in plant Y" or "... in storage location".
- "new plant cant use this material", "material missing for sloc 0002".

## Likely causes
- Material master created for one plant only.
- Required views (purchasing, MRP, storage, accounting) not maintained for the plant.
- Storage location not assigned to the material.

## Diagnosis steps
1. Display the material in MM03 for the plant and storage location in the error.
2. Check which organizational levels and views exist.

## Resolution steps
1. The master data team extends the material to the plant in MM01, using an existing plant as reference.
2. Missing storage location only: extend it with MMSC or MM01.
3. Repeat the original transaction.

## When to escalate
- The user lacks master data authorization; route to the master data team.
- Valuation or accounting data unclear (needs Finance input).

## Notes
Some plants create storage location data automatically on first goods receipt, so behaviour can differ by plant.
