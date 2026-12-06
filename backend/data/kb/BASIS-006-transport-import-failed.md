---
id: BASIS-006
module: BASIS
title: Transport import failed
typical_priority: P3
keywords: ["transport", "STMS", "import failed", "return code 8", "RC 8", "TR", "transport request", "SE09", "SE10", "import queue", "transport error"]
---
## Symptoms
- Transport import ends with return code 8 or 12 in STMS.
- "my transport failed in QA", "RC8 on import".

## Likely causes
- Syntax errors or missing dependent objects (another transport not yet imported).
- Wrong import sequence.

## Diagnosis steps
1. Open the import queue in STMS and read the transport log for the failing step.
2. Check the request contents in SE09 / SE10.

## Resolution steps
1. Import the missing dependent transport first, then reimport.
2. Syntax errors go back to the developer for correction in a new transport.

## When to escalate
- Imports into production, or return code 12 (system problem).

## Notes
Production imports follow the change management process.
