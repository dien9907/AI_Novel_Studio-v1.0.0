# Judge System

`JudgeAgent` produces requirement-satisfaction scores and issues. It does not
control pipeline flow. `JudgeDecisionEngine` deterministically maps the
overall score to `PASS`, `RETRY_SEED`, `REGENERATE_PROMPT`, or `MANUAL_REVIEW`.

Thresholds are configurable through `JudgeThresholds`, with defaults of 90%,
80%, and 60%. This separation ensures an LLM cannot silently override
production decisions.
