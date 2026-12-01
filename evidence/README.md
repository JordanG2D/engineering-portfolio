# Qualification Evidence

Each record identifies the tested subject, boundary, observation and limits. Public artifacts support direct inspection. Crystal and Nexus entries are editorial summaries of reviewed private records. A reader can inspect the summaries here, while reproducing the underlying results requires the private source and receipts.

| Public subject | Evidence | Supported claim |
| --- | --- | --- |
| Durable Policy Workflow | [Pinned source](https://github.com/JordanG2D/durable-policy-workflow/tree/5b45b36b62f98b12cd91cbbf7315299b40b74551) and [five-job CI run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43368582541) at documentation head `7a963f525452200880826336ac967353e0dc9689` | Recorded tests and Compose smoke passed within the supplied environments |
| AWS deployment | [First run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43336057606), [second run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43348718597), [recovery record](https://github.com/JordanG2D/durable-policy-workflow/pull/8) and [alarm capture](https://github.com/JordanG2D/durable-policy-workflow/blob/5b45b36b62f98b12cd91cbbf7315299b40b74551/docs/evidence/aws-run-43348718597-dlq-alarm.jpg) | Live smoke passed. Automated teardown failed. Runtime teardown was verified after manual recovery |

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
