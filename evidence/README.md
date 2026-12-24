# Qualification Evidence

Each record identifies the tested subject, boundary, observation and limits. Public artifacts support direct inspection. Crystal, Nexus and K3s entries are editorial summaries of reviewed private records. A reader can inspect the summaries here, while reproducing the underlying results requires the private source and receipts.

| Public subject | Evidence | Supported claim |
| --- | --- | --- |
| Durable Policy Workflow | [Pinned source](https://github.com/JordanG2D/durable-policy-workflow/tree/5b45b36b62f98b12cd91cbbf7315299b40b74551) and [five-job CI run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43368582541) at documentation head `7a963f525452200880826336ac967353e0dc9689` | Recorded tests and Compose smoke passed within the supplied environments |
| AWS deployment | [First run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43336057606), [second run](https://github.com/JordanG2D/durable-policy-workflow/actions/runs/43348718597), [recovery record](https://github.com/JordanG2D/durable-policy-workflow/pull/8) and [alarm capture](https://github.com/JordanG2D/durable-policy-workflow/blob/5b45b36b62f98b12cd91cbbf7315299b40b74551/docs/evidence/aws-run-43348718597-dlq-alarm.jpg) | Live smoke passed. Automated teardown failed. Runtime teardown was verified after manual recovery |
| Platform Automation Lab | [Tested source](https://github.com/JordanG2D/platform-automation-lab/tree/8b89201bea187c4dab8feffc4dd227e1b8a41949), [qualification record](https://github.com/JordanG2D/platform-automation-lab/blob/55bc56697425226e0ba33f9457620f36b8fe32e0/docs/qualification.md) and [run 18](https://github.com/JordanG2D/platform-automation-lab/actions/runs/46696211655) | Four jobs passed; integrated OKD Route, Ansible, authorization, Rundeck and recovery checks passed in hosted lab |
| Codex CLI sandbox | [Test scripts](../reproductions/codex-read-only/README.md) and [five layouts](../projects/codex-read-only-workspace.md#the-error-followed-the-missing-directory) | An empty directory at each protected path allowed a non-writing command to start on a read-only Git mount |
| Codex CLI execution and installer | [Two release comparisons](#codex-cli-qualification) · [Reproduction scripts](../reproductions/codex-cli/README.md) | Six pairs had matching JSON despite different tool outcomes. The reuse check accepted seven directory substitutions. |
| Dreamshift agent loop | [Reproduction](../projects/dreamshift-retry-classification.md#reproduce-the-decision) and [issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) | [Merged fix](https://github.com/dreamshiftdev/dreamshift/commit/a1e79946bc726e1a47bdf4c0285eda00f09bb5b8) and regression test preserve the 75-second retry for 401, 402 and 403 requested tokens in a simulated HTTP 429 response. |
| bind-dyndb-ldap v11.11 | [Test procedure](../projects/bind-dyndb-ldap-replacement.md#reproduce-the-comparison) and [observation CSV](bind-dyndb-ldap-observations.csv) | Cleanup removed a same-name replacement after BIND had committed it |

## Codex on read-only Git mounts

On December 18, 2026, Gen 2 Dynamics ran the published driver and probe in an offline, disposable Linux guest. A separate review matched both script hashes to the guest inputs and checked the recorded results and teardown.

| Check | Recorded observation |
| --- | --- |
| Stable executable | [Codex CLI 0.179.0](https://github.com/openai/codex/releases/tag/rust-v0.179.0), Linux x86_64 musl. The release archive matched the published SHA-256. |
| Guest | Linux 6.8.0-71-generic, rootless Podman 5.7.0, runc 1.4.0, cgroup v2, VFS storage. The VM had two virtual CPUs, 6 GiB RAM and no network adapter. |
| Five containers | Each ran as UID 10001 with a read-only root and Git mount, no effective capabilities, no new privileges, seccomp filtering, 4 GiB memory, zero swap allowance and a 256-process limit. The outer probe reported `runc (unconfined)` under AppArmor. |
| Controls | All 15 passed across five layouts. The plain shell and `:read-only` each printed the marker five times. The independent Bubblewrap namespace check exited successfully five times. |
| Workspace | With only `.git` present, startup failed at `.agents`. With all three additional empty directories present, the command printed the marker. Each of three single omissions moved the failure to the omitted path. |
| Earlier comparisons | CLI 0.178.0-alpha.5 and 0.179.0-alpha.5.1 both failed at `.agents` in the original layout and passed in the fully staged layout. A separate Docker configuration stopped at namespace creation. |
| Verification and cleanup | Twelve offline tests passed with simulated engine calls. Earlier guest setup attempts stopped before the experiment. After correcting guest initialization, the final run removed the test containers and image and powered down cleanly. |

The test used synthetic Git data, an empty disposable home and no credentials or model calls. It measures sandbox startup under these conditions. It cannot establish production confinement or a general difference between container engines. The [reproduction guide](../reproductions/codex-read-only/README.md) specifies the local image requirements. The image and raw guest logs remain private.

| Input | SHA-256 |
| --- | --- |
| `codex-x86_64-unknown-linux-musl.tar.gz` | `8b465d21c85547983e2b4c789f5c05075b746fcff7cd67455b65481c78c93e74` |
| Extracted Codex executable | `edfc602904a8b44824d8741ee1c38574ba880734157e17181de72aa56deac316` |
| Bubblewrap executable | `523da3e7399044be5163aee6f57a77a6bef7454376e28f0a0627920bae1b76b6` |

[Case study and contribution](../projects/codex-read-only-workspace.md#contribution-and-limits)

## Codex CLI qualification

On December 24, 2026, G2D checked the official 0.180.0 and 0.164.0-alpha.11.1 Linux x86_64 musl archives against their published SHA-256 values. The public scripts reproduced the recorded 22 runtime rows and 32 package checks in disposable extractions on Debian 13.7.

| Independent observation | 0.180.0 | 0.164.0-alpha.11.1 |
| --- | ---: | ---: |
| Identical normalized JSON for successful and permission-denied calls | 3/3 pairs | 3/3 pairs |
| Events in each paired run | 8 | 6 |
| Invalid directory substitutions accepted by the 0.180.0 reuse check | 4 | 3 |
| Local regular-file and execute check agreed with each release’s builder | 18/18 | 14/14 |

The loopback service observed the actual arithmetic result or the launch error, then returned the same final text. A separate synthetic test used the Nexus V3 report schema with 0.180.0. The CLI preserved a scripted `completed` or `blocked` response for the same denied launch. No live model or production worker was involved.

**Limits and recovery.** Project instruction loading initially failed when Bubblewrap could not open a route socket before the first request. The empty test project used `project_doc_max_bytes=0` and retained the read-only sandbox. The older CLI rejected the newer web-search flag, so both tests disabled web search through configuration. The initial Unix comparison exercised the reuse check directly. The follow-up below tested installation in disposable directories.

### Unix installer follow-up

After [community feedback](https://github.com/openai/codex/issues/70494#issuecomment-8027273488), we ran the [installer at `1c48bf80`](https://github.com/openai/codex/blob/1c48bf80c58773e3fd012667fa450b66cd5092c0/scripts/install/install.sh) through its own test harness on Linux x86_64. We supplied verified GitHub release archives locally. Each row starts with a working installation, followed by a mode 0700 directory substituted for one path.

| Release | Path | Baseline rerun | Local candidate rerun |
| --- | --- | --- | --- |
| [0.180.0](https://github.com/openai/codex/releases/tag/rust-v0.180.0) | `bin/codex-code-mode-host` | Exit 0, no archive requested, directory retained | One archive requested, executable restored |
| 0.180.0 | `codex` | Exit 0, no archive requested, directory retained | One archive requested, link to `bin/codex` restored |
| [0.131.0](https://github.com/openai/codex/releases/tag/rust-v0.131.0) | `codex-resources/rg` | Exit 0, no archive requested, directory retained | One archive requested, `rg --version` succeeded |

[G2D reported these results on #70494](https://github.com/openai/codex/issues/70494#issuecomment-8040858955). All 28 existing installer and package layout tests passed on both trees. The 0.128.0 legacy archive lacks the required Linux `bwrap` file. Both trees rejected it. The Darwin branch was simulated on Linux. No native macOS, production deployment or upstream acceptance is claimed.

[Case study and attribution](../projects/codex-cli-qualification.md) · [Runtime observations](../reproductions/codex-cli/runtime.csv) · [Installer matrix](../reproductions/codex-cli/layout.csv) · [Comment on #64358](https://github.com/openai/codex/issues/64358#issuecomment-8025165101) · [Issue #70494](https://github.com/openai/codex/issues/70494)

## Dreamshift retry classification

On December 23, 2026, the investigation used [Dreamshift 0.6.5](https://github.com/dreamshiftdev/dreamshift/blob/6f5c59a434e9fbb759115672503011809a2a4053/package.json), Node.js 24.24.0 and Debian 13. A fake HTTP provider supplied responses to the [native loop](https://github.com/dreamshiftdev/dreamshift/blob/6f5c59a434e9fbb759115672503011809a2a4053/server/agentloop.ts#L211-L233). The test passed the resulting status, body and parsed delay to the [same classifier the runner calls](https://github.com/dreamshiftdev/dreamshift/blob/6f5c59a434e9fbb759115672503011809a2a4053/server/runner.ts#L4574-L4590).

| Check | Recorded observation |
| --- | --- |
| Original behavior | With HTTP 429 and a 75-second delay, requested counts of 401 and 403 kept the retry. A count of 402 removed it. Reporting 402 tokens already used had the same effect. |
| Local candidate | Across 12 fixtures, only the two incidental counts of 402 changed. Both regained delays of 75, 75 and 90 seconds over three retries. Actual HTTP 402 and explicit payment errors retained their quota classification. |
| December 23 regression | The added test failed against the original classifier. With the candidate, all 10 selected tests passed. An unrelated localization test required React and was excluded. |

### December 24 recheck

The original patch applied unchanged to [`61bd9ae8`](https://github.com/dreamshiftdev/dreamshift/tree/61bd9ae846e1c8d6f84590ae73814e44cb155292). Both target files matched the December 23 source byte for byte. Replaying all 12 scenarios against that revision reproduced the original results on both the baseline and the candidate.

| Check | Result |
| --- | --- |
| Unmodified source | 67/67 tests passed across `turnfailure`, `acpturnfailure` and `agentloop`. |
| Regression test added without the fix | 10/11 tests passed in `turnfailure.test.ts`. Only the new regression failed. The 402-token response returned `quota` instead of `transient`. |
| Corrected classifier | 68/68 tests passed across the same three files, including localization. The 402-token cases moved from immediate fallback eligibility to fallback only after retries. |
| Repository checks | Type checking, the build, dependency license checks, design checks and the platform parity check passed. Both full-suite runs encountered failures. No clean full-suite result is claimed. |

The next master commit changed teammate messages and their tests. On [that revision](https://github.com/dreamshiftdev/dreamshift/commit/432e7ffa6b7b320f5e20d65a05d15592b135037e), the same regression failed before the correction. With [the same patch](https://github.com/JordanG2D/dreamshift/commit/400a6be50880be5e2ebba0457e97a1f1fba63b90), all 75 focused tests passed in each of default and server mode, including the teammate-message tests. Both runs used the same Linux host.

A separate comparison combined 14 response messages with 11 HTTP statuses and three delay inputs (absent, 75,000 ms and 75,001 ms). Of 462 combinations, only six changed the decision. Those were the two incidental 402 token counts under HTTP 429 at each delay. The text-only classifier kept its original behavior across all 14 messages.

Six failures were checked separately, serially, on the clean baseline and on the revised candidate. Four reproduced on both sides, in the relay watcher, Terminal marker, package signing and machine-image detection tests. Both sign-in cases passed on both sides in isolation. A separate probe showed the environment could listen on localhost TCP but refused Unix socket listeners. This explains the socket error in the baseline run. It does not explain every failure.

### Submission checks for [PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825)

On the [December 24 PR base](https://github.com/dreamshiftdev/dreamshift/commit/78675a932eef30ec9a5ab6664711a928d35ca0f1), adding the test alone produced one failure in 11 tests. The classifier returned `quota` for 402 requested tokens. Applying the correction brought the same file to 11/11 passing.

GitHub’s test merge (`f307e92695ed`) combined that base with [the submitted commit](https://github.com/JordanG2D/dreamshift/commit/400a6be50880be5e2ebba0457e97a1f1fba63b90). In local runs, the same 76 focused tests passed in each of the default and server modes. Type checking and the build passed. Replaying the 12 fixtures changed only the two incidental 402 counts. The earlier full-suite and server smoke runs remained unresolved.

At submission, [CI](https://github.com/dreamshiftdev/dreamshift/actions/runs/51616975648) and the [private data scan](https://github.com/dreamshiftdev/dreamshift/actions/runs/51616975586) required maintainer approval to start. Both workflows later passed on the original submission.

### December 24 review revision

[Dreamshift’s review](https://github.com/dreamshiftdev/dreamshift/pull/7825#pullrequestreview-6498390378) asked for one short test and removal of the two special cases for payment text inside a 429. The [revised commit](https://github.com/JordanG2D/dreamshift/commit/3d96f78ec7a74d3f2c6bf30d3b3aa21c4d65a1fb) keeps the retry decision tied to quota wording. Across 12 synthetic responses, four decisions changed from [upstream `4978535a`](https://github.com/dreamshiftdev/dreamshift/commit/4978535a05a302ebab072479ab122c7bf66ebb42). Two contained 402 tokens requested or used. The other two contained only “Upstream HTTP 402” or “402 Payment Required” under status 429. Those were synthetic controls with no provider trace. All four kept the 75-second first retry. An actual 402 response still took the quota path.

On that upstream revision, the test alone failed for 402 requested tokens. With the fix, 77/77 focused tests passed in each mode on Linux. Type checking, build, platform parity and fixed-wait checks passed. All 28 additional tests for fallback, scheduled retries and streaming passed.

Full local runs on the [unchanged fork base](https://github.com/dreamshiftdev/dreamshift/commit/432e7ffa6b7b320f5e20d65a05d15592b135037e) and revised head both recorded 113 failures, 37 cancellations and 16 skips. The failure diagnostics matched by test name, source location and error category. The pass count rose from 7,960 to 7,961 with the added regression. The comparison found no new local failures. We did not establish the cause of every failure. See [G2D’s reply](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8040643547) and the [current checks](https://github.com/dreamshiftdev/dreamshift/pull/7825/checks).

### Upstream merge on December 24, 2026

Dreamshift [approved the narrowed patch](https://github.com/dreamshiftdev/dreamshift/pull/7825#pullrequestreview-6499204665) on `3d96f78e`. [CI](https://github.com/dreamshiftdev/dreamshift/actions/runs/51630613125) and the [private data scan](https://github.com/dreamshiftdev/dreamshift/actions/runs/51630613249) passed. A concurrent scan was cancelled, temporarily blocking the queue. After [the duplicate was identified](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8041449821), Dreamshift [requeued the same revision](https://github.com/dreamshiftdev/dreamshift/pull/7825#issuecomment-8041645070).

[Commit `a1e79946`](https://github.com/dreamshiftdev/dreamshift/commit/a1e79946bc726e1a47bdf4c0285eda00f09bb5b8) credits `JordanG2D` as the author. It contains the TypeScript change and one regression test. [PR #7825](https://github.com/dreamshiftdev/dreamshift/pull/7825) merged into `master` and closed [issue #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695).

The experiment measured the retry and fallback decisions. No live provider, timed scheduler run or account switch was involved.

[Case study and attribution](../projects/dreamshift-retry-classification.md) · [Upstream report #7695](https://github.com/dreamshiftdev/dreamshift/issues/7695) · [Confirmation and invitation](https://github.com/dreamshiftdev/dreamshift/issues/7695#issuecomment-8026519498)

## bind-dyndb-ldap replacement

On December 24, 2026 (UTC), three runs used the unmodified v11.11 plugin. The fourth added logging at cleanup selection and after commit. The table shows the A records for `alias` in BIND. Time zero is the first dump in which the in-place update to `edit` appeared. Other records could still change.

| Run | At time zero | First follow-up | Second follow-up | After restart |
| --- | --- | --- | --- | --- |
| 1 | New pair | Absent at +1.075 s | Absent at +5.121 s | New pair |
| 2 | Absent | Absent at +1.032 s | Absent at +5.109 s | New pair |
| 3 | Absent | Absent at +1.216 s | Absent at +5.268 s | New pair |
| Instrumented | Old address | Absent at +1.049 s | Absent at +5.210 s | New pair |

In all eight follow-up samples, LDAP held the new pair for both `alias` and `edit`. The zone retained `edit`, the connected replacement `online` and the unchanged `ns`. The deleted name `gone` was absent. The [observation CSV](bind-dyndb-ldap-observations.csv) lists the synthetic addresses. `unsampled` means no LDAP read at that instant. `absent` means the sampled zone lacked the A record.

**Test boundary.** The packaged BIND build stopped at interface initialization in isolation. We built BIND 9.16.50 without automatic route monitoring and used zone dumps with no DNS listener. All 48 C and header files under `src/` in plugin revision `75b13ab330f3016de55839e9009c9b80bd3db1f7` matched the [AlmaLinux release archive](https://sources.almalinux.org/73251b2d57a1be41317bea9da4eb3204c1d808c0) byte for byte. The comparison covers plugin source only. We could not qualify the packaged BIND and plugin together. We did not test the BIND 9.18.33 configuration in #258.

[Case study and attribution](../projects/bind-dyndb-ldap-replacement.md) · [Reproduction steps](../projects/bind-dyndb-ldap-replacement.md#reproduce-the-comparison) · [Existing issue #258](https://codeberg.org/freeipa/bind-dyndb-ldap/issues/258)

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
