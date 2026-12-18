# Model Risk Policy

## Model Inventory
Every embedding model, prompt, threshold, and retrieval method used for a memo must be recorded with version, owner, purpose, and evaluation result before use.

## Change Control
A model or prompt change requires benchmark comparison against the current version, review of failures, and rollback plan. Silent replacement is not permitted.

## Drift Monitoring
Monitor retrieval recall, citation precision, unsupported claims, latency, and evidence sufficiency. Regression creates a governance exception.

## Human Accountability
The model recommends and explains. A named human approves, rejects, or modifies every proposed action and remains accountable for the decision.