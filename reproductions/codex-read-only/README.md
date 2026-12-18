# Reproduce Codex startup on a read-only Git mount

**Gen 2 Dynamics · Joshua Jordan · [Case study](../../projects/codex-read-only-workspace.md)**

The test creates a temporary one-file Git repository. It runs a marker command under two Codex profiles and checks a plain shell and a separate Bubblewrap namespace request. Every container sees the same read-only bind at `/work/demo`. No model, account, API key or live checkout is needed.

## Offline checks

Run from this directory with Python 3.11+ and Git at `/usr/bin/git`.

```sh
python3 -IB test_reproduction.py -v
python3 -IB reproduce.py --replay
```

The tests simulate the engines and use real temporary Git fixtures. Replay classifies a sanitized recording of the earlier two-layout experiment on synthetic data. Its namespace control was recorded separately. Only output with `"mode": "local"` comes from a new container experiment.

## Run the full comparison

Use a disposable Linux amd64 environment with local rootless Podman, runc, subordinate UID/GID mappings and delegated CPU, memory and PID controllers. Check that the outer policy permits nested user and network namespaces. If it blocks them, record that result and stop. Leave the policy intact.

Supply a trusted local image with these contents. The driver never builds or pulls an image.

- An actual Codex executable at `/usr/local/bin/codex`, Bubblewrap at `/usr/bin/bwrap`, libcap and the libraries required by both executables.
- Python 3.11+ at `/usr/bin/python3`, `/bin/bash`, `/usr/bin/true`, C.UTF-8 and a worker account with UID and GID 10001.
- Empty `/home/worker` and `/work/demo` directories and a `/tmp` mount point. Start with a clean image and runtime configuration free of credentials, injected host volumes, custom hooks and engine sockets.

Set `IMAGE_ID` to the **local image configuration ID**, including the `sha256:` prefix and all 64 lowercase hex digits. An OCI manifest digest or tag will not work. Use a regular user.

```sh
python3 -IB reproduce.py --engine podman --image "${IMAGE_ID:?set the local image configuration ID}" --omissions
```

Without `--omissions`, the driver compares the original repository with the fully staged one. With the flag it adds three fresh containers, each missing one of the three directories. The driver supplies the probe over stdin. It records fixed categories and hashes instead of arbitrary shell output. The `docker` option targets a local daemon and was only simulated for this published driver. Access to a Docker daemon may confer host privileges.

## Interpret the JSON

| Verdict | Meaning |
| --- | --- |
| `workspace_effect_observed` | Controls passed. The original workspace profile failed at `.agents`, and the staged profile passed. With omissions enabled, each partial layout also failed at the exact omitted directory. |
| `workspace_effect_absent` | All selected layouts passed, including the workspace commands. |
| `namespace_obstacle` | A namespace control in the initial pair reported a permission denial. The directory comparison cannot establish the cause. |
| `inconclusive` or driver error | A check, signature or prerequisite differed. Record the conditions before interpreting the result. |

Exit 0 covers either conclusive result. Exit 2 covers an inconclusive comparison or usage error. Exit 1 covers a driver failure. The AppArmor digest describes the outer probe only. A missing attribute is reported as `unavailable`. Store the kernel, engine, tool versions and effective policy alongside the output. If a timeout interrupts the driver, independently confirm removal of its containers.

The test leaves actual user data alone. It makes no assertion about the safety of processing untrusted code. The image and private engineering environment are excluded from this repository.

## Attribution and license

Copyright © 2026 Gen 2 Dynamics LLC. The [MIT license](LICENSE) applies only to `reproduce.py`, `probe.py` and `test_reproduction.py` in this directory. The recording, documentation, case study, rest of the portfolio, private executor and third-party tools are outside that grant. Please credit **Joshua Jordan and Gen 2 Dynamics** when citing the experiment.
