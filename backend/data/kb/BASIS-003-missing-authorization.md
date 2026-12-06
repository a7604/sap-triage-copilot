---
id: BASIS-003
module: BASIS
title: Missing authorization
typical_priority: P3
keywords: ["authorization", "no authorization", "not authorized", "SU53", "SUIM", "PFCG", "role", "access", "you are not authorized", "missing role", "authorisation"]
---
## Symptoms
- "You are not authorized to use transaction X" or "No authorization for ..." in a transaction.
- "need access to MIGO", "cant open report".

## Likely causes
- User lacks the role that contains the transaction or authorization object values.
- Role expired or assignment ended.

## Diagnosis steps
1. Ask the user to run SU53 right after the failure and attach the screenshot.
2. Check the user's roles in SU01 or SUIM.

## Resolution steps
1. Raise an access request with the failed object from SU53; the role owner approves.
2. Security assigns the existing role; role design changes happen in PFCG via security.

## When to escalate
- Always for new roles or sensitive access (SoD conflicts); support does not grant access itself.

## Notes
SU53 shows the last failed check, so it must be run immediately after the error.
