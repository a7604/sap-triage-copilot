---
id: MM-008
module: MM
title: No source of supply found / purchasing info record missing
typical_priority: P3
keywords: ["no source of supply", "source of supply", "info record", "purchasing info record", "ME11", "ME13", "source list", "ME01", "ME57", "net price", "PR not converted", "purchase requisition"]
---
## Symptoms
- Purchase requisition cannot be converted to a PO: "no source of supply found".
- PO created without a price, or "net price must be greater than 0".

## Likely causes
- No purchasing info record for material + vendor + purchasing org.
- Source list mandatory for the plant but missing.
- Contract or scheduling agreement expired.

## Diagnosis steps
1. Check info records for the material in ME13.
2. Check the source list in ME03.
3. Check existing contracts for the material.

## Resolution steps
1. The buyer creates the info record in ME11 (vendor, purchasing org, price).
2. Maintain the source list in ME01 if it is mandatory.
3. Assign sources to open requisitions in ME57, then convert them to POs.

## When to escalate
- Vendor selection or price needs a commercial decision.
- Source determination configuration looks wrong.

## Notes
Outdated info record prices cause invoice price variances later (see MM-004).
