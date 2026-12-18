# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Gen 2 Dynamics LLC
"""Compare read-only Git layouts in fresh offline containers using one existing trusted local image."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
DEST = "/work/demo"
IMAGE_ID = re.compile(r"sha256:[0-9a-f]{64}")
EXTRA = (".agents", ".codex", ".aws")
OMISSIONS = {"omit-" + name[1:]: "mkdir_" + name[1:] + "_erofs" for name in EXTRA}
CATEGORIES = set(OMISSIONS.values()) | {"ok", "output_mismatch", "namespace_denied", "other_error"}
FIELDS = {"plain", "namespace", "workspace", "readonly"}


def classify(arms):
    if set(arms) != {"original", "staged"}:
        return "inconclusive"
    a, b = arms["original"], arms["staged"]
    if any(set(x) != FIELDS or not set(x.values()) <= CATEGORIES for x in (a, b)):
        return "inconclusive"
    if any(x["plain"] != "ok" for x in (a, b)):
        return "inconclusive"
    if any(x["namespace"] == "namespace_denied" for x in (a, b)):
        return "namespace_obstacle"
    if any(x[k] != "ok" for x in (a, b) for k in ("namespace", "readonly")):
        return "inconclusive"
    if a["workspace"] == "mkdir_agents_erofs" and b["workspace"] == "ok":
        return "workspace_effect_observed"
    if a["workspace"] == b["workspace"] == "ok":
        return "workspace_effect_absent"
    return "inconclusive"


def command(engine, image, work, arm, config):
    if not IMAGE_ID.fullmatch(image) or engine not in ("docker", "podman"):
        raise ValueError("choose a supported engine and a local image config digest")
    extra = ["--remote=false", "--runtime=runc"] if engine == "podman" else ["--host=unix:///var/run/docker.sock", "--config", str(config)]
    opts = ["--http-proxy=false", "--read-only-tmpfs=false", "--no-hosts", "--timeout=60"] if engine == "podman" else []
    tmpflag = ",notmpcopyup" if engine == "podman" else ""
    owner = "U" if engine == "podman" else "uid=10001,gid=10001"
    if engine == "podman":
        image = image.removeprefix("sha256:")
    return ["/usr/bin/" + engine, *extra, "run", "--rm", "-i", "--pull=never", "--network=none",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=10001:10001",
            "--read-only", "--no-healthcheck", "--log-driver=none", "--memory=4g", "--memory-swap=4g",
            "--cpus=2", "--pids-limit=256", "--workdir", DEST, *opts,
            "--tmpfs", "/tmp:rw,nosuid,nodev,mode=1777,size=128m" + tmpflag,
            "--tmpfs", "/home/worker:rw,nosuid,nodev,mode=0700,size=128m," + owner + tmpflag,
            "--volume", str(work) + ":" + DEST + ":ro",
            "-e", "HOME=/home/worker", "-e", "CODEX_HOME=/home/worker/.codex",
            "--entrypoint=/usr/bin/python3", image, "-IB", "-", arm]


def checked_label(item, previous):
    value = item.pop("apparmor")
    if value != "unavailable" and not re.fullmatch("[a-f0-9]{64}", value):
        raise ValueError("invalid label digest")
    if previous is not None and value != previous:
        raise ValueError("probe label changed")
    return value


def summarize(arms, omissions):
    if not omissions:
        return classify(arms)
    if set(arms) != {"original", "staged", *OMISSIONS}:
        return "inconclusive"
    verdict = classify({k: arms[k] for k in ("original", "staged")})
    if verdict == "namespace_obstacle":
        return verdict
    if verdict not in ("workspace_effect_observed", "workspace_effect_absent"):
        return "inconclusive"
    for arm, error in OMISSIONS.items():
        expected = error if verdict == "workspace_effect_observed" else "ok"
        if arms[arm] != dict(plain="ok", namespace="ok", readonly="ok", workspace=expected):
            return "inconclusive"
    return verdict


def local(engine, image, omissions=False):
    if os.geteuid() == 0 or not IMAGE_ID.fullmatch(image):
        raise ValueError("non-root operator and a full image config digest required")
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "XDG_RUNTIME_DIR",
                                     "DBUS_SESSION_BUS_ADDRESS") if k in os.environ}
    env.update(PATH="/usr/sbin:/usr/bin:/sbin:/bin", LC_ALL="C", GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL="/dev/null")
    if engine == "podman":
        value = subprocess.check_output(["/usr/bin/podman", "--remote=false", "info", "--format", "json"],
                                        env=env, stderr=subprocess.PIPE, timeout=15)
        if json.loads(value)["host"]["security"]["rootless"] is not True:
            raise ValueError("rootless Podman required")
    result = {}
    label = None
    with tempfile.TemporaryDirectory(dir="/tmp") as temp:
        work = Path(temp) / "mission"
        config = Path(temp) / "empty-config"
        config.mkdir()
        work.mkdir()
        subprocess.run(["/usr/bin/git", "init", "-q", "--template=", "--", str(work)], check=True,
                       env=env, cwd=temp, capture_output=True, timeout=10)
        (work / "example.txt").write_bytes(b"synthetic\n")
        git = ["/usr/bin/git", "-C", str(work), "-c", "user.name=Demo",
               "-c", "user.email=demo@example.invalid", "-c", "core.hooksPath=/dev/null"]
        for args in (["add", "--", "example.txt"], ["commit", "--no-gpg-sign", "-qm", "Synthetic base"]):
            subprocess.run([*git, *args], check=True, env=dict(env, GIT_AUTHOR_DATE="2025-01-01T00:00:00Z",
                           GIT_COMMITTER_DATE="2025-01-01T00:00:00Z"), cwd=temp, capture_output=True, timeout=10)
        for path in work.rglob("*"):
            path.chmod(0o555 if path.is_dir() else 0o444)
        layouts = ["original", "staged"]
        if omissions:
            layouts.extend(OMISSIONS)
        for arm in layouts:
            work.chmod(0o755)
            for name in EXTRA:
                directory = work / name
                if directory.is_dir():
                    directory.rmdir()
                if arm != "original" and arm != "omit-" + name[1:]:
                    directory.mkdir()
                    directory.chmod(0o555)
            work.chmod(0o555)
            proc = subprocess.run(command(engine, image, work, arm, config), env=env,
                                  input=(BASE / "probe.py").read_bytes(), cwd=temp, capture_output=True,
                                  timeout=70, check=True)
            item = json.loads(proc.stdout)
            label = checked_label(item, label)
            if set(item) != FIELDS | {"cli", "bwrap"} or not {item[k] for k in FIELDS} <= CATEGORIES:
                raise ValueError("unexpected response")
            versions = {k: item.pop(k) for k in ("cli", "bwrap")}
            if not all(re.fullmatch("[a-f0-9]{64}", v) for v in versions.values()):
                raise ValueError("invalid digest")
            if arm == "original":
                original = versions
            if versions != original:
                raise ValueError("changed executables")
            result[arm] = item
    return result, original, label


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--replay", action="store_true", help="check sanitized recording only")
    group.add_argument("--engine", choices=("podman", "docker"))
    parser.add_argument("--image", help="local sha256:... image config ID, never a registry tag")
    parser.add_argument("--omissions", action="store_true", help="also leave each protected directory out in turn")
    args = parser.parse_args()
    if args.replay:
        if args.image or args.omissions:
            parser.error("replay does not take an image or run omissions")
        saved = json.loads((BASE / "recording.json").read_bytes())
        arms = {arm: {**entry, "namespace": saved["earlier_namespace_control"]}
                for arm, entry in saved["workspace_pair"].items()}
        output = {"mode": "recording_only", "observations": saved}
    else:
        if not args.image:
            parser.error("supply --image")
        arms, versions, label = local(args.engine, args.image, args.omissions)
        output = {"mode": "local", "engine": args.engine, "executables": versions,
                  "probe_apparmor_sha256": label, "image_config": args.image, "observations": arms}
    verdict = summarize(arms, args.omissions)
    print(json.dumps(dict(output, result=verdict), indent=2, sort_keys=True))
    return 0 if verdict.startswith("workspace_effect_") else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        sys.exit("Inconclusive. Check the local tools, trusted image and runtime policy. No automatic retry.")
