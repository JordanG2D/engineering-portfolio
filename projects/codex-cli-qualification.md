# When a successful Codex turn hides a failed tool

**Joshua Jordan · Gen 2 Dynamics · December 24, 2026**

We asked the Codex CLI to run a calculation. In one run the tool returned `G2D_42`. In another, Linux refused to start the tool host. Both processes exited zero and wrote `Done`. Once we accounted for the random thread ID and temporary home path, the JSON events matched exactly.

That left two questions for an engineer building a CI pipeline. Can a supervisor tell whether a required tool ran? Can the installer tell whether the tools on disk are usable?

| Investigation | Result | Public contribution |
| --- | --- | --- |
| [Code Mode execution](#when-the-host-cannot-start) | The JSON events matched in all six pairs despite different tool outcomes. | [New evidence on #64358](https://github.com/openai/codex/issues/64358#issuecomment-8025165101) |
| [Unix package reuse](#when-a-directory-passes-an-executable-check) | The installer accepted seven directory substitutions. A local change agreed with the builder in all 32 cases. | [Bug report #70494](https://github.com/openai/codex/issues/70494) |

## When the host cannot start

The original reporter, konard, showed in [#64358](https://github.com/openai/codex/issues/64358) that a missing Code Mode host could leave the turn marked complete. We reproduced that behavior, then tested the suggested workaround of watching for the missing-host warning.

In disposable copies of 0.180.0 and 0.164.0-alpha.11.1, we left the matching host in place and changed its permissions from `0755` to `0644`. A loopback service requested one arithmetic cell, recorded its output and always replied `Done`. Holding that reply constant let us compare what the CLI itself exposed, independent of how a model might respond to a failure.

| Observation | Executable host | Execute bits removed |
| --- | --- | --- |
| Tool result received by the service | `G2D_42` | Permission denied, OS error 13 |
| Host error on standard error | None | Permission denied |
| Host unavailable warning in JSON | None | None |
| Process exit and terminal event | `0`, `turn.completed` | `0`, `turn.completed` |

All three pairs on each release matched. The comparison retained every event and unrelated warning. Version 0.180.0 even reported the same `exec` start and completion items on both sides. The alpha omitted those items in both cases. Restoring execute permission restored the result.

The [availability check](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/core/src/code_mode_host.rs#L118-L136) asks whether the path is a file. The permission failure happens later, when the CLI tries to start the host. The [JSON event processor](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/codex-rs/exec/src/event_processor_with_jsonl_output.rs#L431-L471) uses the call ID to mark a tool item complete without reporting the underlying result. We proposed a regression test for a machine-readable host failure at session open.

[Compare the 22 observations](../reproductions/codex-cli/runtime.csv) · [Reproduce the experiment](../reproductions/codex-cli/README.md#runtime-comparison)

## When a directory passes an executable check

A second test asked whether the Unix installer would repair a damaged release. We substituted a searchable directory for one required executable at a time in disposable copies. The CLI still returned the expected version. For these seven helper substitutions, the [installer’s reuse check](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/scripts/install/install.sh#L1195-L1236) accepted every directory. The [package builder](https://github.com/openai/codex/blob/cc8ab2ea5654c15673ca3095fee461c88429a0c3/scripts/codex_package/layout.py#L153-L162) rejected every one.

On Unix, `test -x` on a directory asks whether a process can traverse it. We changed the check in memory to require both a regular file and execute permission. That brought the two checks into agreement across both layouts while preserving valid symlinks and support for an older package without a standalone executor.

The installer already rejected the regular file with lost execute bits from the first experiment. The two findings concern different failure modes. Both official archives arrived intact. That first comparison exercised the reuse check directly.

### What the installer actually repaired

[Andrei’s feedback](https://github.com/openai/codex/issues/70494#issuecomment-8027273488) prompted a second experiment. On Debian 13.7, G2D ran the [full Unix installer](https://github.com/openai/codex/blob/1c48bf80c58773e3fd012667fa450b66cd5092c0/scripts/install/install.sh#L1429-L1461) with real Linux binaries and a local stand-in for the download service. We replaced one installed path at a time with a searchable directory, then requested the same release again.

The installer reported success and requested no archive for three damaged paths. The 0.180.0 Code Mode host and root compatibility link remained directories, as did the 0.131.0 legacy copy of `rg`. A local candidate restored each path, and a repeat run reused the repaired release. The root link and legacy copy sit outside the canonical package builder’s checks.

The tests also caught a risk in a partial correction. With an intact legacy CLI and a stray directory at `bin/codex`, tightening version detection alone led the visible command to that directory. It exited 126. Applying the same rule to command selection preserved the working CLI. [See the before-and-after results](../evidence/README.md#codex-cli-qualification).

[Inspect the 32 conditions](../reproductions/codex-cli/layout.csv) · [Reproduce the validation](../reproductions/codex-cli/README.md#installer-comparison)

## What this means for autonomous workers

For G2D’s Nexus V3, the practical question is whether a downstream job can safely proceed. In a separate, isolated 0.180.0 control, we used the worker’s result schema. When the arithmetic cell failed, the CLI preserved either `completed` or `blocked`, whichever response the fixture supplied. This measured how a structured report travels through the CLI. It tells us nothing about how often a live model would choose either response.

For a future CI/CD pipeline, we recommend two checks. Before admitting a worker, run a small required tool as its service identity and verify the expected value. Before advancing a job, verify its deliverable independently, for example by reading back a published artifact and comparing its digest with one calculated before upload. If the effect is uncertain, reconcile it before retrying.

## Credit and status

Joshua Jordan directed the investigation at Gen 2 Dynamics, reviewed the evidence and authorized both submissions. OpenAI Codex implemented and ran the isolated comparisons, examined the source and assisted with drafting. G2D contributed the permission comparison and independently reported the installer defect.

Both original contributions were submitted on December 24, 2026. Andrei suggested extending the executable checks. G2D qualified the suggestion locally with OpenAI Codex assistance and [posted the repair results and proposed correction](https://github.com/openai/codex/issues/70494#issuecomment-8040858955). The code remains local. The issue tracks upstream disposition.

[Qualification record](../evidence/README.md#codex-cli-qualification) · [Open-source contributions](../README.md#open-source-contributions)
