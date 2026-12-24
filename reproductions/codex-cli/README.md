# Reproduce the Codex CLI comparisons

[Case study](../../projects/codex-cli-qualification.md) · [Qualification record](../../evidence/README.md#codex-cli-qualification) · [Runtime comment](https://github.com/openai/codex/issues/64358#issuecomment-8025165101) · [Installer report](https://github.com/openai/codex/issues/70494)

These two Python scripts use disposable copies of the official Linux x86_64 musl packages. They run as an unprivileged user and do not install anything. The runtime script executes a real CLI against a loopback service that requests one arithmetic cell. No model account or API key is needed.

## Inputs

Use an isolated Linux x86_64 environment with Python 3.11 or newer, GNU tar, zstd, a POSIX shell, executable temporary storage and loopback sockets. We used Debian 13.7, Python 3.12.16, dash and a 022 umask. Do not run as root or with Python assertions disabled.

For each release, download `codex-package-x86_64-unknown-linux-musl.tar.zst` from the linked GitHub release and give the local copy the name below. The scripts check SHA-256 before extraction.

| Release | Local archive | Source for installer comparison |
| --- | --- | --- |
| [0.180.0](https://github.com/openai/codex/releases/tag/rust-v0.180.0) | `stable.tar.zst` | [Stable scripts at cc8ab2ea](https://github.com/openai/codex/tree/cc8ab2ea5654c15673ca3095fee461c88429a0c3/scripts) |
| [0.164.0-alpha.11.1](https://github.com/openai/codex/releases/tag/rust-v0.164.0-alpha.11.1) | `alpha.tar.zst` | [Alpha scripts at 6905eced](https://github.com/openai/codex/tree/6905ecede7816e91373e9eabda3f6b0368fc747b/scripts) |

Use this directory as the working directory. The commands write fresh observations to separate CSV files. Keep the checked-in CSVs as references.

## Runtime comparison

```sh
python3 -IB runtime.py stable.tar.zst alpha.tar.zst > observed-runtime.csv
diff -u runtime.csv observed-runtime.csv
```

[The script](runtime.py) checks three executable and non-executable pairs per release. It also tests a missing host, a directory at the host path, optional mode with a missing or non-executable host, and restoration. Each invocation uses a fresh home, a read-only sandbox, disabled web search and an empty working directory. The fixture returns the same final word after receiving the tool output. It never invokes the direct tools offered in the fallback control.

In [the 22 recorded rows](runtime.csv), match `intact-1` with `denied-1` within the same release, then compare the other pairs. `observed_tool_result` comes from the tool output sent back to the fixture. `host_warning` tracks only the specific unavailable-host warning. The comparison checks the full parsed event sequences, in order, after removing the thread ID and replacing the temporary home path. The digest column hashes the sorted-key JSON serialization and also normalizes the extraction path in missing-host warnings.

The assertion for identical streams is deliberate. It verifies the reported behavior on the pinned releases. Machine-specific warnings can change a digest across environments. If a comparison differs, inspect the affected control before interpreting the result.

## Installer comparison

For each pinned source tree above, place `install/install.sh`, `codex_package/layout.py` and `codex_package/targets.py` under `stable/scripts/` or `alpha/scripts/`, preserving the relative paths. The script checks their digests. No full build is required.

```sh
python3 -IB layout.py stable/scripts stable.tar.zst alpha/scripts alpha.tar.zst > observed-layout.csv
diff -u layout.csv observed-layout.csv
```

[The script](layout.py) isolates the version and completeness functions from the stable Unix installer. It runs the CLI version check and each release’s native package validator. A local copy of the shell condition requires both `-f` and `-x`. This script stops at the predicate.

For the [follow-up](../../evidence/README.md#codex-cli-qualification), G2D used [the installer’s own offline fixture](https://github.com/openai/codex/blob/1c48bf80c58773e3fd012667fa450b66cd5092c0/scripts/install/test_install_sh.py#L1092-L1305). To check for the same failure, install a pinned release in a fresh temporary home with the fixture’s fake download service. Replace only the selected link or file with a searchable directory. Clear the request log, repeat the same release, and check the archive request count and resulting path type alongside the exit status. For a repaired installation, repeat once more to check that no additional archive is needed. Use only disposable copies.

In [the 32 recorded rows](layout.csv), filter for `condition=directory`. In each such row the builder rejected the path, the original installer accepted it, and the modified condition rejected it. Every other row agreed. A zero exit means the script reproduced these observations. For a smaller example using a shell stub, see [#70494](https://github.com/openai/codex/issues/70494).

The test scripts and summaries are separate from the older read-only mount reproduction. Its scoped license remains unchanged.
