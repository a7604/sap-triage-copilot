---
id: MM-007
module: MM
title: Vendor blocked for posting or purchasing
typical_priority: P3
keywords: ["vendor blocked", "supplier blocked", "blocked for posting", "purchasing block", "XK05", "BP", "business partner", "ME21N", "MIRO", "vendor is blocked", "posting block", "central block"]
---
## Symptoms
- ME21N or MIRO error "Vendor X is blocked for posting", or a purchasing block message.
- "cant create PO for this supplier", "invoice entry says vendor blocked".

## Likely causes
- Vendor deliberately blocked by purchasing or Finance (quality, duplicate, compliance).
- Vendor marked for deletion.

## Diagnosis steps
1. Display the vendor (BP in S/4HANA, XK03 in ECC) and check block indicators per company code and purchasing org.
2. Check change history to see who set the block and when.

## Resolution steps
1. Confirm with purchasing or Finance why the vendor is blocked.
2. If the block should go, the master data owner removes it (XK05 in ECC, BP in S/4HANA).
3. If the vendor is a duplicate, use the correct active vendor.

## When to escalate
- The block was set for compliance or fraud reasons.
- The user asks support to unblock without owner approval.

## Notes
Never unblock a vendor on the requester's word alone; blocks are usually intentional.
