---
id: PP-001
module: PP
title: Production order cannot be released due to missing parts
typical_priority: P2
keywords: ["production order", "release", "missing parts", "material availability", "CO02", "CO24", "CO09", "missing material", "order not released", "availability check", "components"]
---
## Symptoms
- Releasing the order in CO02 fails or warns that components are missing.
- "cant release prod order, missing parts", "shop floor waiting".

## Likely causes
- Component stock not available at release (availability check fails).
- Components in wrong storage location or stock type.

## Diagnosis steps
1. In CO02 run the material availability check and view the missing parts list.
2. Check the missing parts overview in CO24.
3. Check component stock in MMBE and availability in CO09.

## Resolution steps
1. Expedite or receive the missing components (purchasing / warehouse), or transfer stock to the right storage location.
2. Rerun the availability check and release the order in CO02.
3. If the business approves releasing with missing parts, the planner decides per policy.

## When to escalate
- Changing the availability check control for production orders (configuration).

## Notes
Releasing with missing parts is a business decision, not a support action.
