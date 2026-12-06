---
id: BASIS-005
module: BASIS
title: Short dump (runtime error)
typical_priority: P2
keywords: ["short dump", "dump", "ST22", "runtime error", "TIME_OUT", "TSV_TNEW_PAGE_ALLOC_FAILED", "ABAP error", "program terminated", "crash", "MESSAGE_TYPE_X"]
---
## Symptoms
- Transaction terminates with a runtime error screen.
- "SAP crashed with dump", "TIME_OUT error when running report".

## Likely causes
- TIME_OUT: report selection too large for dialog runtime.
- TSV_TNEW_PAGE_ALLOC_FAILED: memory exhausted by large selection.
- Program bug or inconsistent data.

## Diagnosis steps
1. Find the dump in ST22 by user and time; note the runtime error name and program.
2. Check whether multiple users hit the same dump.

## Resolution steps
1. TIME_OUT or memory: narrow the selection, or run the report in background.
2. Program errors: attach the dump details and escalate to development.

## When to escalate
- Any dump in custom code or standard SAP code that is not caused by a large selection.

## Notes
Never change system memory or timeout parameters as a quick fix.
