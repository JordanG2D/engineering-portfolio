# Joshua Jordan | Engineering Portfolio

Founder and systems architect at Gen 2 Dynamics. My work covers distributed workflows, infrastructure automation, and the qualification of software that needs to recover predictably from failure.

| Project | Engineering focus | Evidence |
| --- | --- | --- |
| [Durable Policy Workflow](projects/durable-policy-workflow.md) | Compare a PostgreSQL transactional outbox with Temporal under the same fault scenarios. | Public source, scenario suite and passing CI |
| [AWS Deployment Qualification](projects/aws-deployment-qualification.md) | Deploy a disposable serverless workflow, test replay and queue failure, and verify teardown. | Public Actions runs, CloudWatch captures and recovery record |
| [Crystal](projects/crystal-qualification.md) | Qualify a recoverable OCI image and a separate manual paper-execution candidate. | 329-test rebuild replay and six targeted packaged regressions |
| [Nexus](projects/nexus-governance.md) | Take a scoped research approval through real provider backtests, review and evidence replay. | Sanitized live execution and offline packet summary |
| [Platform Automation Lab](projects/platform-automation-lab.md) | Qualify an OCI release through OKD, Ansible reconciliation, scoped Rundeck execution and digest recovery. | December 1 integrated qualification, four passing CI jobs |
| [Single-node K3s](projects/single-node-k3s.md) | Distinguish a network block from a failed probe, then verify concurrent Jobs and deterministic replay. | Matched ingress and egress checks, four shards and a byte-identical replay |
| [Codex on read-only Git mounts](projects/codex-read-only-workspace.md) | Trace a failed shell startup to the sandbox’s handling of missing metadata directories. | Controlled Podman comparison, three single-directory checks and a stable CLI test |

Start with [Durable Policy Workflow](projects/durable-policy-workflow.md) for code and tests or [AWS Deployment Qualification](projects/aws-deployment-qualification.md) for a deployment investigation that includes both the passing smoke test and the teardown failure.

[Competency matrix](COMPETENCIES.md) · [Qualification evidence](evidence/README.md) · [Maintenance standards](MAINTENANCE.md) · [Platform Automation Lab commission](commissions/platform-automation-lab.md)

Each case study identifies my contribution, AI-assisted work, the evidence supporting the result, and the limits of that evidence.
