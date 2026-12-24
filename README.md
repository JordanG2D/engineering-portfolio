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

## Open-source contributions

External-project contributions are tracked separately from G2D's own public engineering projects. Each entry identifies what we contributed, the evidence, and the upstream disposition.

| External project | G2D contribution | Evidence and upstream status |
| --- | --- | --- |
| [Dreamshift](https://github.com/dreamshiftdev/dreamshift) | Reported a bug that made the agent mistake a token count of 402 for exhausted quota. Contributed a TypeScript fix and regression test that preserve the provider’s retry delay. | **[PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825) merged December 24, 2026** · [Commit `a1e79946`](https://github.com/dreamshiftdev/dreamshift/commit/a1e79946bc726e1a47bdf4c0285eda00f09bb5b8) · [Issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) · [Case study and reproduction](projects/dreamshift-retry-classification.md) · [Test results](evidence/README.md#dreamshift-retry-classification) |
| [OpenAI Codex](https://github.com/openai/codex) | Reproduced a Linux `:workspace` sandbox startup failure on an externally read-only Git mount. Isolated the effect of each missing protected directory and reproduced it in a separate clean guest. | [Case study](projects/codex-read-only-workspace.md) · [Reproduction scripts](reproductions/codex-read-only/README.md) · [Qualification evidence](evidence/README.md#codex-on-read-only-git-mounts) · [Upstream issue #69241](https://github.com/openai/codex/issues/69241) (reported December 18, 2026; open at publication, see the issue for current status) |
| [OpenAI Codex CLI](https://github.com/openai/codex) | Showed that success and a failed tool launch could produce identical JSON events. Reproduced false installation success and verified repair on two Codex releases for Linux using a local correction. | [Case study](projects/codex-cli-qualification.md) · [Tests and results](reproductions/codex-cli/README.md) · [Evidence on #64358](https://github.com/openai/codex/issues/64358#issuecomment-8025165101) · [Bug report #70494](https://github.com/openai/codex/issues/70494) · [Installer follow-up](https://github.com/openai/codex/issues/70494#issuecomment-8040858955) (December 24, 2026) |
| [bind-dyndb-ldap](https://codeberg.org/freeipa/bind-dyndb-ldap) | Reproduced DNS record loss in 3/3 runs. Traced how cleanup for an old LDAP entry deleted its replacement 68 ms after BIND committed it. | [Case study and reproduction](projects/bind-dyndb-ldap-replacement.md) · [Qualification evidence](evidence/README.md#bind-dyndb-ldap-replacement) · Emailed Fedora package maintainers December 24, 2026 about [existing issue #258](https://codeberg.org/freeipa/bind-dyndb-ldap/issues/258) |

Investigation credited to Joshua Jordan and Gen 2 Dynamics, with AI-assisted implementation and verification. A submitted finding is not an accepted upstream fix.

## Licensing and reuse

This portfolio has no repository-wide open-source license. Portfolio presentation, case studies, recordings and G2D branding retain their existing copyright and are not granted a blanket reuse license.

- Published source in linked repositories is governed by each repository's own stated license, for example the [Durable Policy Workflow MIT license](https://github.com/JordanG2D/durable-policy-workflow/blob/main/LICENSE). Public visibility alone does not establish an open-source license.
- The Codex reproduction kit's [MIT license](reproductions/codex-read-only/LICENSE) applies only to the three Python test scripts identified in its [reproduction guide](reproductions/codex-read-only/README.md).

[Competency matrix](COMPETENCIES.md) · [Qualification evidence](evidence/README.md) · [Maintenance standards](MAINTENANCE.md) · [Platform Automation Lab commission](commissions/platform-automation-lab.md)

Each case study identifies my contribution, AI-assisted work, the evidence supporting the result, and the limits of that evidence.
