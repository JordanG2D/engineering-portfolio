# Competency Matrix

| Competency | Demonstrated work | Evidence boundary |
| --- | --- | --- |
| Distributed systems | Transactional outbox, lease fencing, stable idempotency keys and Temporal workflow replay | [Public workflow code and CI](projects/durable-policy-workflow.md), synthetic provider effects |
| Infrastructure automation | AWS CDK, GitHub OIDC deployment, migration replay and resource inventory after teardown | [Disposable AWS deployment](projects/aws-deployment-qualification.md), manual cleanup recovery |
| Container engineering | Compose-based integration and packaged Linux runtime verification against synthetic faults | [Public workflow](projects/durable-policy-workflow.md) and [Crystal](projects/crystal-qualification.md), offline candidate qualification |
| Linux engineering | Recovered root filesystem execution, read-only mounts, network syscall restrictions, and pinned dependency verification | [Crystal reproducible container qualification](evidence/README.md#crystal-reproducible-container-qualification) documents project work. Individual Linux administration exercises are tracked separately when personally performed and evidenced. |
| CI/CD | GitHub Actions integration and Compose smoke testing, OIDC-based AWS deployment and digest-linked platform qualification | [Workflow CI](projects/durable-policy-workflow.md) and [AWS deployment](projects/aws-deployment-qualification.md) and [Platform Automation Lab](projects/platform-automation-lab.md) document project work. Individual pipeline operation is credited where personally exercised and evidenced. |
| Reliability and observability | Crash and duplicate handling, native SQS redrive and CloudWatch alarm observation | [Public CI](projects/durable-policy-workflow.md) and [live AWS smoke](projects/aws-deployment-qualification.md) |
| AI workflow governance | Bounded authority, request and response provenance, review disposition and deterministic evidence export | [Nexus](projects/nexus-governance.md), one attended live workflow and offline replay |
| OpenShift (OKD), Ansible and Rundeck | Digest-pinned rollout, TLS Route, restricted SCC, Ansible convergence, scoped job authorization and recovery | [Platform Automation Lab](projects/platform-automation-lab.md), AI-assisted single-node hosted lab qualification; founder hands-on operation and production experience not established |
