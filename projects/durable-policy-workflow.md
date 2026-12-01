# Durable Policy Workflow

The project models policy issuance from quote request to document delivery. Its engineering question was whether two orchestration designs could preserve the same workflow invariants through retries, duplicate delivery and process loss.

## Architecture

The hand-built Node.js and TypeScript implementation commits state and an outbox event in a single PostgreSQL transaction. Competing workers lease due events with `FOR UPDATE SKIP LOCKED` and recheck lease ownership and expected state before committing a transition. Stable idempotency keys let a retry recover a previously recorded provider effect. The Temporal implementation records orchestration progress in workflow history and uses retryable activities with the same effect-level idempotency keys. Both use synthetic providers, shared domain logic, and a common parity suite. Docker Compose runs both stacks, and CI exercises the smoke paths and test suites.

The central tradeoff is where recovery state lives. The outbox implementation makes leases and state transitions visible in PostgreSQL and leaves that machinery with the application. Temporal supplies durable orchestration and workflow replay while the application retains responsibility for activity idempotency and deterministic workflow code.

## Qualification

The public CI run recorded five successful jobs, including PostgreSQL integration and fault-injection tests, Temporal parity and replay against two server configurations, and Docker Compose smoke tests for both stacks. The documented fault cases include a worker killed after a synthetic charge, a delayed payment response, and duplicate events. Assertions cover final state and the absence of duplicate effects in the synthetic ledgers. The guarantees depend on the tested provider idempotency contract. Production payment handling, API hardening and scale qualification remain outside the demonstration.

## Contribution

Joshua set requirements, design constraints and the evidence bar. The upstream project credits Claude Code agents with implementation, including the Temporal port. The shared suite and CI provide the implementation evidence.

[Source and reproduction instructions](https://github.com/JordanG2D/durable-policy-workflow/tree/5b45b36b62f98b12cd91cbbf7315299b40b74551) · [Shared scenario suite](https://github.com/JordanG2D/durable-policy-workflow/blob/5b45b36b62f98b12cd91cbbf7315299b40b74551/packages/parity/src/suite.ts) · [Passing CI run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43368582541)
