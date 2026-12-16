# Qualification Evidence

Each record identifies the tested subject, boundary, observation and limits. Public artifacts support direct inspection. Crystal, Nexus and K3s entries are editorial summaries of reviewed private records. A reader can inspect the summaries here, while reproducing the underlying results requires the private source and receipts.

| Public subject | Evidence | Supported claim |
| --- | --- | --- |
| Durable Policy Workflow | [Pinned source](https://github.com/JordanG2D/durable-policy-workflow/tree/5b45b36b62f98b12cd91cbbf7315299b40b74551) and [five-job CI run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43368582541) at documentation head `7a963f525452200880826336ac967353e0dc9689` | Recorded tests and Compose smoke passed within the supplied environments |
| AWS deployment | [First run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43336057606), [second run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43348718597), [recovery record](https://github.com/JordanG2D/durable-policy-workflow/pull/8) and [alarm capture](https://github.com/JordanG2D/durable-policy-workflow/blob/5b45b36b62f98b12cd91cbbf7315299b40b74551/docs/evidence/aws-run-43348718597-dlq-alarm.jpg) | Live smoke passed. Automated teardown failed. Runtime teardown was verified after manual recovery |
| Platform Automation Lab | [Tested source](https://github.com/JordanG2D/platform-automation-lab/tree/8b89201bea187c4dab8feffc4dd227e1b8a41949), [qualification record](https://github.com/JordanG2D/platform-automation-lab/blob/55bc56697425226e0ba33f9457620f36b8fe32e0/docs/qualification.md) and [run 18](https://github.com/JordanG2D/platform-automation-lab/actions/runs/46696211655) | Four jobs passed; integrated OKD Route, Ansible, authorization, Rundeck and recovery checks passed in hosted lab |

## Single-node K3s

These dated summaries cover linked attempts. The source, raw logs and infrastructure records remain private.

| Check | Recorded observation |
| --- | --- |
| K3s-01 · December 12, 2026 | **PASS WITH CORRECTIONS**. Earlier attempts stopped at swap and node registration checks. Cold startup missed 150 seconds and was never repeated cold. A cached probe passed. The first security specimen was invalid. The corrected specimen reached admission and was denied. |
| Baseline and recovery | Service discovery, replica scaling and same-node volume reuse succeeded. The scoped identity received five expected HTTP 403 responses. A separate observer verified access before and after. A fresh direct administrator login after the final run was not recorded. |
| K3s-02 · December 16, 2026 | **PASS WITH CORRECTIONS**. A duplicated command argument, a rejected Pod priority and a delay between policy validation and enforcement stopped earlier attempts. The corrected sequence checked actual admission before granting access. |
| Network isolation | The timeout-only check missed explicit refusals. With matched controls, 12 allowed attempts returned the expected payload and six denied attempts returned refusals. All seven network Jobs and their Pods were gone in 53.517 seconds against a 110-second limit. |
| Compute and replay | Preflight overwrote a Job digest lookup before the first submission. Review found a second name collision with the sampling function. Renaming both variables preserved the checks. Two runs produced identical shard and aggregate bytes, with at most two Jobs active together. |
| Failure and cleanup | A deliberate exit 42 preserved diagnostics. Incomplete input produced no aggregate Job. The first final cleanup prompt expired before execution. After verifying this, the team resumed with fresh authentication. No workload rerun was needed. |
| Final state | Temporary access, workload objects and the temporary priority class were removed. The namespace and default-deny policy were retained by design. All seven baseline comparisons matched and the service was active. |

[Case study and matched observations](../projects/single-node-k3s.md)

## Platform Automation Lab integrated qualification

| Field | Observation |
| --- | --- |
| Subject | December 1, 2026; run 18 at source `8b89201bea187c4dab8feffc4dd227e1b8a41949` |
| Boundary | Disposable single-node CRC 2.63.0 / OKD 4.22.0-okd-scos.6, Kubernetes v1.35.5, Ansible Core 2.20.5 and Rundeck 5.20.1; separate kind and standalone Rundeck jobs |
| Release identity | Healthy `sha256:d571ab54ce5a81791fe78b5c649f091a2d0d06c6fd115c164db1e39928a05a21`; unhealthy `sha256:ae8f504afe334158538ce8bdd022117ca3888d5279d82e66b547a2ab19bcc79d`; archive checksums and ready pod digest verified |
| Acceptance | Four successful jobs; restricted SCC, TLS policy smoke, second Ansible run zero changes, observer secrets denial, viewer HTTP 403 with no execution, unhealthy rollout deadline and healthy digest restoration, integrated Rundeck success and injected failure |
| Recovery and cleanup | Run 16 integrated Route gate failed before Rundeck startup; corrected in run 18. Namespace absence verified and CRC deletion reported successful; pre-delete status could not query libvirt |
| Retention | Workflow artifacts expire after two days; pinned source and dated qualification record retain result and identities. Rebuilds must record newly generated identities |
| Attribution and limits | Founder authorized; AI-assisted engineering implemented and exercised. No observed founder operation, production or multi-node qualification, or dedicated Proxmox placement |

[Platform Automation Lab case study](../projects/platform-automation-lab.md)

## Crystal packaged qualification

| Field | Observation |
| --- | --- |
| Subject | November 18, 2026 manual paper-execution release candidate, with a separate dormant import receipt |
| Boundary | Packaged runtime reopened from the transport archive. Read-only and unprivileged, loopback only, synthetic broker and state |
| Reproducibility | Two builds produced byte-identical archives. The verifier checked restored content against locked source hashes |
| Qualification | Six targeted regressions passed. The conflicting-order fixture was refused, with both blocks retained and zero fake broker writes |
| Import boundary | Separate receipt recorded a dormant image import. Manual selectors stayed unchanged and no paper session was started |
| Limits | Private artifact and receipts. Scope ends at offline qualification and dormant import |

[Crystal case study](../projects/crystal-qualification.md)

## Crystal reproducible container qualification

| Field | Observation |
| --- | --- |
| Original baseline | 189 selected regression tests passed against the original verified baseline image |
| Expanded candidate | 329 passed, zero skipped. The suite retained all 189 baseline tests and added 77 boundary checks and 63 paired runtime cases |
| Independent recovery | Fresh private checkout and 17 freshly downloaded pinned public artifacts. The recovery followed the locked manual recipe with verified inputs and without creator source or build caches |
| Rebuild identity | OCI image identity, archive bytes and root filesystem inventory hash matched the original candidate |
| Recovery replay | 329 passed, zero skipped. All 987 pytest phase results matched |
| Linux boundary | Recovered root filesystem executed on the same host under network syscall restrictions, read-only source and tools, a sanitized environment and disposable state |
| Limits | The qualification covered the recovered filesystem. OCI engine execution, a deployed service and live provider, account and feed behavior were outside the scope. The private inputs and receipts are retained internally |

[Crystal case study](../projects/crystal-qualification.md#reproducible-container-qualification)

## Nexus live demonstration and offline replay

| Field | Observation |
| --- | --- |
| Subject | One founder-approved October 2026 research workflow with a baseline and candidate using the same submitted compile reference |
| Live boundary | Personally attended run against QuantConnect. Two completed backtests, 13 durable request intents and 13 acknowledgements |
| Review | Founder accepted the integration demonstration and deferred the strategy decision |
| Offline boundary | A fresh local replay produced ten byte-identical packet files and made zero provider calls |
| Limits | Private records. Provider replies did not echo compile identity, and engine and data parity remained unverified |

[Nexus case study](../projects/nexus-governance.md)
