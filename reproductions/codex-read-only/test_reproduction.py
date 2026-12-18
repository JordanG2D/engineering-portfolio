# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Gen 2 Dynamics LLC
"""Offline unit checks. All engine and sandbox calls are simulated."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe
import reproduce as rep


class Checks(unittest.TestCase):
    def setUp(self):
        recording = json.loads((rep.BASE / "recording.json").read_bytes())
        self.pair = {k: dict(v, namespace=recording["earlier_namespace_control"])
                     for k, v in recording["workspace_pair"].items()}

    def test_recording(self):
        self.assertEqual(rep.classify(self.pair), "workspace_effect_observed")

    def test_negative_controls(self):
        for arm in self.pair:
            for key in rep.FIELDS:
                broken = copy.deepcopy(self.pair)
                broken[arm][key] = "other_error"
                self.assertEqual(rep.classify(broken), "inconclusive")
        self.pair["original"]["namespace"] = "namespace_denied"
        self.assertEqual(rep.classify(self.pair), "namespace_obstacle")

    def test_already_works(self):
        self.pair["original"]["workspace"] = "ok"
        self.assertEqual(rep.classify(self.pair), "workspace_effect_absent")

    def test_stderr_requires_exact_match(self):
        msg = b"bwrap: Can't mkdir /work/demo/.agents: Read-only file system\n"
        self.assertEqual(probe.classify(1, b"", msg), "mkdir_agents_erofs")
        self.assertEqual(probe.classify(1, b"", msg + b"extra"), "other_error")
        self.assertEqual(probe.classify(0, b"marker-ok", b"warning"), "output_mismatch")
        self.assertEqual(probe.classify(0, b"other", b""), "output_mismatch")
        self.assertEqual(probe.classify(1, b"marker-ok", msg), "other_error")
        self.assertEqual(probe.classify(1, b"", msg + b"\n"), "other_error")
        self.assertEqual(probe.classify(1, b"", msg, True), "other_error")
        ns = b"bwrap: No permissions to create a new namespace"
        self.assertEqual(probe.classify(1, b"", ns, True), "namespace_denied")
        self.assertEqual(probe.classify(1, b"", ns), "other_error")

    def test_recording_stays_distinct(self):
        import io
        with patch.object(sys, "argv", ["reproduce.py","--replay"]), patch("sys.stdout", new_callable=io.StringIO) as out:
            with patch.object(rep, "local", side_effect=AssertionError):
                self.assertEqual(rep.main(), 0)
        report = json.loads(out.getvalue())
        self.assertEqual(report["mode"], "recording_only")
        self.assertEqual(report["observations"], json.loads((rep.BASE / "recording.json").read_bytes()))

    def test_incomplete_or_extra_fields(self):
        del self.pair["original"]["plain"]
        self.assertEqual(rep.classify(self.pair), "inconclusive")
        self.pair["original"].update(plain="ok",extra="ok")
        self.assertEqual(rep.classify(self.pair), "inconclusive")


    def test_refuse_label_change(self):
        digest = "a" * 64
        for new in ["b" * 64, "unavailable", "invalid"]:
            with self.assertRaises(ValueError):
                rep.checked_label({"apparmor": new}, digest)
        self.assertEqual(rep.checked_label({"apparmor": digest}, digest), digest)

    def test_label_redaction_and_unavailable(self):
        import hashlib
        with patch.object(Path, "read_bytes", return_value=b"test (enforce)\n"):
            self.assertEqual(probe.label_digest(), hashlib.sha256(b"test (enforce)").hexdigest())
        with patch.object(Path, "read_bytes", side_effect=FileNotFoundError()):
            self.assertEqual(probe.label_digest(), "unavailable")
        with patch.object(Path, "read_bytes", side_effect=PermissionError()):
            with self.assertRaises(PermissionError):
                probe.label_digest()

    def test_omissions_require_all_three_exact_failures_and_controls(self):
        arms = dict(self.pair)
        for key, error in rep.OMISSIONS.items():
            arms[key] = dict(self.pair["staged"], workspace=error)
        self.assertEqual(rep.summarize(arms, True), "workspace_effect_observed")
        for key in rep.OMISSIONS:
            missing = dict(arms)
            del missing[key]
            self.assertEqual(rep.summarize(missing, True), "inconclusive")
            for field in rep.FIELDS:
                invalid = copy.deepcopy(arms)
                invalid[key][field] = "other_error"
                self.assertEqual(rep.summarize(invalid, True), "inconclusive")
        self.assertEqual(rep.summarize(dict.fromkeys(arms, self.pair["staged"]), True),
                         "workspace_effect_absent")

    def test_each_protected_name(self):
        for name in ("agents", "codex", "aws"):
            line = f"bwrap: Can't mkdir /work/demo/.{name}: Read-only file system\n".encode()
            self.assertEqual(probe.classify(1, b"", line), f"mkdir_{name}_erofs")
            self.assertEqual(probe.classify(1, b"", line + b"extra"), "other_error")

    def test_image_tags_refused(self):
        with self.assertRaises(ValueError):
            rep.command("docker","example:latest",Path("/tmp/demo"),"staged",Path("/tmp/config"))

    def test_actual_temp_git_fixtures_with_simulated_engines(self):
        original_run = subprocess.run
        for engine in ("podman", "docker"):
            seen = []
            def fake(argv, **kw):
                if argv[0] == "/usr/bin/git":
                    return original_run(argv, **kw)
                if "info" in argv:
                    return subprocess.CompletedProcess(argv, 0, b'{"host":{"security":{"rootless":true}}}')
                for flag in ("--network=none","--pull=never","--read-only","--cap-drop=ALL",
                             "--security-opt=no-new-privileges","--user=10001:10001","--rm"):
                    self.assertIn(flag,argv)
                self.assertFalse(any("privileged" in x or "unconfined" in x for x in argv))
                self.assertEqual(sum("notmpcopyup" in a for a in argv), 2 if engine == "podman" else 0)
                self.assertEqual(argv.count("--volume"),1)
                mount = argv[argv.index("--volume")+1]
                self.assertTrue(mount.endswith(":/work/demo:ro"))
                root = Path(mount.split(":")[0])
                seen.append(root)
                self.assertTrue((root / ".git" / "index").is_file())
                self.assertEqual(argv[-4], "d"*64 if engine == "podman" else "sha256:" + "d"*64)
                self.assertEqual((root / "example.txt").read_text(), "synthetic\n")
                self.assertEqual(root.stat().st_mode & 0o777,0o555)
                for name in probe.EXTRA:
                    self.assertEqual((root / name).is_dir(),argv[-1] not in ("original", "omit-" + name[1:]))
                self.assertEqual(kw["input"],(rep.BASE / "probe.py").read_bytes())
                answer = dict(self.pair.get(argv[-1], self.pair["staged"]), cli="a"*64, bwrap="b"*64, apparmor="c"*64)
                if argv[-1] in rep.OMISSIONS:
                    answer["workspace"] = rep.OMISSIONS[argv[-1]]
                return subprocess.CompletedProcess(argv,0,json.dumps(answer).encode())
            with patch.object(rep.subprocess, "run", fake), patch.object(rep.os,"geteuid",return_value=10001):
                answers, _, label = rep.local(engine, "sha256:" + "d"*64, omissions=True)
            self.assertEqual(label, "c"*64)
            self.assertEqual(rep.summarize(answers, True), "workspace_effect_observed")
            self.assertEqual(len(seen),5)
            self.assertEqual(seen[0],seen[1])
            self.assertFalse(seen[0].exists())


if __name__ == "__main__":
    unittest.main()
