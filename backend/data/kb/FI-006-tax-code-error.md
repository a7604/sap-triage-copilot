---
id: FI-006
module: FI
title: Tax code error in posting
typical_priority: P3
keywords: ["tax code", "tax", "FTXP", "GST", "VAT", "tax code not defined", "tax jurisdiction", "tax amount", "wrong tax", "MIRO tax", "invoice tax"]
---
## Symptoms
- Posting fails with a tax code error (tax code not defined for country, tax amount check failed, or tax code not allowed for account).
- "GST code error in MIRO", "VAT wrong on invoice".

## Likely causes
- Wrong tax code selected for the transaction.
- Tax code not valid for the company code's country.
- G/L account requires a specific tax category.

## Diagnosis steps
1. Note the tax code and message text.
2. Display the tax code definition in FTXP (display only).
3. Check the G/L account tax category in FS00.

## Resolution steps
1. Use the correct tax code per the company's tax matrix and repost.
2. If the tax amount differs from the invoice, check "Calculate tax" and rounding.

## When to escalate
- New tax codes or rate changes are needed (configuration + tax department).
- Statutory reporting impact.

## Notes
Tax configuration is legally sensitive; never create tax codes in production as a quick fix.
