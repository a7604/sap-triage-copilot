---
id: MM-001
module: MM
title: Posting period not open for goods movement
typical_priority: P2
keywords: ["posting period", "period not open", "M7053", "posting only possible in periods", "MMPV", "MMRV", "MIGO", "goods receipt", "month end", "period closed", "GR not posting", "new month", "Buchungsperiode", "Buchungen nur in Perioden", "Buchungskreis", "Periode nicht offen"]
---
## Symptoms
- MIGO fails with "Posting only possible in periods 2026/11 and 2026/10 in company code 1000" (message M7053).
- "cant do GR, says period not possible", "month end GR stuck", "new month started and MIGO not working".
- Usually hits many users at once on the first working day of a new month.

## Likely causes
- The MM period was not moved forward at month start (MMPV not run for the company code).
- User is posting into a period older than the previous period.

## Diagnosis steps
1. Read the periods in the error text and compare with the posting date the user entered.
2. Display the current and previous MM period for the company code in MMRV.
3. Confirm the FI period is also open in OB52, since a goods movement creates an FI document.

## Resolution steps
1. If the period was not shifted: the period-close owner runs MMPV for the company code to open the new period.
2. If the user picked the wrong posting date: repost in MIGO with a posting date inside the open periods.
3. Posting into an older period needs Finance approval; only then allow previous-period posting in MMRV.

## When to escalate
- Finance has not approved posting into a closed period.
- MMPV fails or periods are inconsistent across company codes.

## Notes
MMPV moves forward one period at a time. Coordinate with the FI period close (OB52, see FI-001).
