# Why a command that only prints text failed on a read-only Git mount

**Joshua Jordan · Gen 2 Dynamics (G2D) · December 18, 2026**

The command was `printf %s marker-ok`. A plain shell printed the marker. Codex’s read-only sandbox printed it too. With the same repository and command, the workspace sandbox exited before it printed anything. Bubblewrap had tried to create a directory on a read-only filesystem.

We wanted an engineering agent to inspect a repository without changing it. Keeping the outer mount read-only made the operating system enforce that constraint even if an inner permission profile treated the workspace as writable.

## Two different failure points

An earlier Docker test stopped at namespace creation. Joshua Jordan proposed trying rootless Podman with the same executor image. That let the namespace check pass and exposed a second, independently testable problem. The two environments differed in their security and mount configurations. The comparison does not identify a Docker defect.

For the filesystem experiment, we held the runtime, image, Git commit, mount flags, user and shell command constant. We used a fresh container for each layout. An existing `.git` directory stayed in the repository throughout. We changed which empty metadata directories existed **before** mounting the disposable copy read-only.

## The error followed the missing directory

In the stable Codex CLI 0.179.0 test, the plain shell, nested namespace check and `:read-only` profile passed in all five layouts.

| Directories alongside `.git` | Result under `:workspace` |
| --- | --- |
| None of the three | Exit 1 while creating `.agents` |
| `.agents`, `.codex`, `.aws` | Printed `marker-ok`, exit 0 |
| `.codex`, `.aws` | Exit 1 while creating `.agents` |
| `.agents`, `.aws` | Exit 1 while creating `.codex` |
| `.agents`, `.codex` | Exit 1 while creating `.aws` |

The [workspace defaults](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/protocol/src/permissions.rs#L1070-L1073) protect all four names. The [Linux mount planner](https://github.com/openai/codex/blob/rust-v0.179.0/codex-rs/linux-sandbox/src/bwrap.rs#L1336-L1352) can request an empty read-only mount for missing protected metadata. That mount still needs a target directory. An outer read-only bind mount can prevent its creation.

For inspection, `:read-only` worked directly. When testing `:workspace`, staging the three empty directories with mode `0555` in a disposable copy let the same command start. We never copied real home directories, relaxed the outer mount or modified an existing checkout.

## Contribution and limits

Joshua Jordan, founder and systems architect at Gen 2 Dynamics, set the isolation requirement, proposed the Podman comparison and commissioned the clean-guest reproduction. AI agents implemented the synthetic tests, ran them and reviewed the recorded results separately. G2D’s contribution is the controlled comparison, the three individual omissions and the reusable test scripts.

An earlier [Codex worktree report](https://github.com/openai/codex/issues/43516#issuecomment-5852317530) observed an error move from `.git` to `.agents` inside a protected ancestor. Our case starts with a real Git repository on an externally read-only mount. The tests address command startup. They establish no result about writes from a payload, model behavior or production isolation.

## Upstream report

Submitted to OpenAI Codex maintainers as [issue #69241](https://github.com/openai/codex/issues/69241) on December 18, 2026. The report links the pinned G2D reproduction scripts and qualification evidence. It was open at submission; no accepted upstream correction or maintainer resolution is claimed here.

[Run the experiment](../reproductions/codex-read-only/README.md) · [Qualification evidence](../evidence/README.md#codex-on-read-only-git-mounts) · [Portfolio](../README.md)
