---
id: FI-004
module: FI
title: Exchange rate missing for currency pair
typical_priority: P2
keywords: ["exchange rate", "OB08", "currency", "enter rate", "rate type M", "translation", "foreign currency", "USD", "EUR", "INR", "kurs", "TCURR"]
---
## Symptoms
- Posting fails with "Enter rate EUR / INR rate type M for 01.12.2026 in the system settings".
- "foreign currency invoice not posting, exchange rate error".

## Likely causes
- Daily rate upload did not run or failed.
- Rate never maintained for the currency pair or rate type.

## Diagnosis steps
1. Note currency pair, rate type and date from the error.
2. Check existing rates in OB08.
3. Check whether the automatic rate upload job failed (SM37).

## Resolution steps
1. The treasury / finance key user maintains the rate in OB08 for the pair, rate type and date.
2. If the upload job failed, rerun it after fixing the cause.
3. Retry the posting.

## When to escalate
- Rate types, translation ratios or exchange rate configuration need changes.

## Notes
Only finance key users should enter rates; they are legal-relevant.
