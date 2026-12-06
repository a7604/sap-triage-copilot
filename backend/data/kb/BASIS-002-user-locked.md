---
id: BASIS-002
module: BASIS
title: User locked or password reset
typical_priority: P3
keywords: ["user locked", "locked", "password", "password reset", "SU01", "too many failed logons", "cant login", "login", "unlock", "initial password", "account locked"]
---
## Symptoms
- Logon fails with "User is locked" or "Password logon no longer possible - too many failed attempts".
- "forgot password", "user locked pls unlock urgent".

## Likely causes
- Too many failed logon attempts.
- User locked by an administrator (leaver, security).
- Validity date of the user expired.

## Diagnosis steps
1. Display the user in SU01: lock status and reason, validity dates.
2. Verify the requester's identity per the service desk process.

## Resolution steps
1. Failed-logon lock: unlock the user in SU01 and set an initial password; the user changes it at next logon.
2. Expired validity: extend only with manager approval.
3. Admin lock: do not unlock; route to security.

## When to escalate
- Admin locks, leavers, or identity cannot be verified.

## Notes
Always verify identity before a password reset.
