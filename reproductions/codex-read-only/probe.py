# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Gen 2 Dynamics LLC
"""Run by reproduce.py inside a disposable container. Emits only fixed categories."""
import hashlib
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys

ROOT = Path("/work/demo")
CODEX = "/usr/local/bin/codex"
BWRAP = "/usr/bin/bwrap"
EXTRA = (".agents", ".codex", ".aws")
SHELL = ["/bin/bash", "--noprofile", "--norc", "-c", "printf %s marker-ok"]


def require(condition):
    if not condition:
        raise RuntimeError("precondition")


def preflight(layout):
    status = dict(row.split(":", 1) for row in Path("/proc/self/status").read_text().splitlines())
    require(os.getuid() == os.getgid() == 10001 and Path.cwd() == ROOT)
    require(int(status["NoNewPrivs"]) == 1 and int(status["Seccomp"]) == 2)
    require(all(int(status[key], 16) == 0 for key in ("CapBnd", "CapPrm", "CapEff", "CapAmb")))
    require([n for _, n in socket.if_nameindex()] == ["lo"])
    require(all(os.statvfs(p).f_flag & os.ST_RDONLY for p in ("/", ROOT)))
    require(not any(k in os.environ for k in ("CODEX_API_KEY", "OPENAI_API_KEY", "SSH_AUTH_SOCK")))
    require(not any(Path(s).exists() for s in ("/var/run/docker.sock", "/run/podman/podman.sock")))
    require((ROOT / ".git").is_dir() and (ROOT / "example.txt").read_bytes() == b"synthetic\n")
    for name in EXTRA:
        path = ROOT / name
        require(not path.is_symlink())
        if layout != "original" and layout != "omit-" + name[1:]:
            require(path.is_dir() and not any(path.iterdir()) and not os.access(path, os.W_OK))
        else:
            require(not path.exists())
    require(os.access(CODEX, os.X_OK) and os.access(BWRAP, os.X_OK))
    Path("/home/worker/.codex").mkdir(mode=0o700, exist_ok=True)


def classify(code, out, err, namespace=False):
    if code == 0:
        return "ok" if out == (b"" if namespace else b"marker-ok") and not err else "output_mismatch"
    reason = err.lower()
    if out or code != 1:
        return "other_error"
    if namespace and b"no permissions to create a new namespace" in reason:
        return "namespace_denied"
    for name in EXTRA:
        expected = f"bwrap: can't mkdir /work/demo/{name}: read-only file system".encode()
        if not namespace and reason in (expected, expected + b"\n"):
            return f"mkdir_{name[1:]}_erofs"
    return "other_error"


def attempt(argv, namespace=False):
    proc = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=10,
                          env={"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": "/home/worker",
                               "CODEX_HOME": "/home/worker/.codex", "LC_ALL": "C.UTF-8"})
    return classify(proc.returncode, proc.stdout, proc.stderr, namespace)


def label_digest():
    # Only the outer probe process. A nested sandbox may change profiles.
    try:
        label = Path("/proc/self/attr/apparmor/current").read_bytes().strip()
    except FileNotFoundError:
        return "unavailable"
    require(label)
    return hashlib.sha256(label).hexdigest()


def run(layout):
    preflight(layout)
    result = {"apparmor": label_digest()}
    for name, path in (("cli", CODEX), ("bwrap", BWRAP)):
        with open(path, "rb") as stream:
            result[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    result["plain"] = attempt(SHELL)
    result["namespace"] = attempt([BWRAP, "--unshare-user", "--unshare-net", "--ro-bind",
                                   "/", "/", "/usr/bin/true"], namespace=True)
    for key, profile in (("workspace", ":workspace"), ("readonly", ":read-only")):
        result[key] = attempt([CODEX, "sandbox", "--permission-profile", profile, "--", *SHELL])
    preflight(layout)
    require(result["apparmor"] == label_digest())
    return result


if __name__ == "__main__":
    signal.alarm(48)
    try:
        require(len(sys.argv) == 2 and sys.argv[1] in ("original", "staged", *("omit-" + n[1:] for n in EXTRA)))
        print(json.dumps(run(sys.argv[1]), sort_keys=True))
    except Exception:
        sys.exit("probe unavailable")
