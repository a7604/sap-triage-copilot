---
id: BASIS-001
module: BASIS
title: IDoc in error status
typical_priority: P2
keywords: ["IDoc", "idoc error", "status 51", "status 56", "WE02", "WE05", "BD87", "EDI", "interface", "inbound", "outbound", "ORDERS", "INVOIC", "not posted", "application document not posted"]
---
## Symptoms
- Orders, invoices or master data from an interface do not arrive; IDocs in status 51 (application document not posted) or 56.
- "EDI orders missing", "interface failing since morning".

## Likely causes
- Business data error inside the IDoc (missing customer/material, closed period, blocked account).
- Partner profile missing or wrong (status 56).

## Diagnosis steps
1. Find the IDocs in WE02 / WE05 by message type and date.
2. Read the status records for the exact error message.
3. Check whether many IDocs fail with the same error.

## Resolution steps
1. Fix the underlying business error (e.g. extend the material, open the period).
2. Reprocess the IDocs in BD87.
3. Confirm the documents were created.

## When to escalate
- Partner profile or interface configuration changes.
- Mass failures, middleware issues, or need to edit IDoc data.

## Notes
Editing IDoc content directly is risky and audit-sensitive; prefer fixing master data and reprocessing.
