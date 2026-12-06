---
id: BASIS-004
module: BASIS
title: Background job failed
typical_priority: P2
keywords: ["background job", "job failed", "job cancelled", "SM37", "SM36", "job log", "batch job", "scheduled job", "canceled", "nightly job", "job not running"]
---
## Symptoms
- Scheduled job shows status "Canceled" in SM37; downstream data missing.
- "nightly job failed", "report not generated this morning".

## Likely causes
- Program error (short dump) during the job.
- Variant or input data problem.
- Job user locked or lacks authorization.

## Diagnosis steps
1. Open the job in SM37 and read the job log.
2. If a dump occurred, analyse it in ST22 (see BASIS-005).
3. Check the job step user in SU01.

## Resolution steps
1. Fix the cause (e.g. unlock job user, correct variant data).
2. Reschedule or repeat the job.

## When to escalate
- Program errors that need development (L3).
- Repeated failures affecting close or interfaces.

## Notes
Confirm with the business before rerunning jobs that post data, to avoid duplicates.
