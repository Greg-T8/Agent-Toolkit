# ---------------------------------------------------------------------------
# Description   : Verify the installed loader with real pilot package resources
# Context       : Agent Toolkit shared script delivery pilot, Task 04F
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Run the installed loader and genuine consumers or observe their launch gates.
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import warnings
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_BZIP2, ZIP_DEFLATED, ZipFile, ZipInfo

from test_shared_script_delivery import EXPECTED, SCENE

# Keep the reference archives and cache names independent of the installed code.
BUNDLES = Path(__file__).resolve().parents[1] / "_bundles"
PRIOR = BUNDLES / "manifest-04c/agent-toolkit-1.3.62.plugin.zip"
RELEASE = "1.3.63"
CANDIDATE = BUNDLES / f"loader-04f-final/agent-toolkit-{RELEASE}.plugin.zip"
PREFIX = "skills/excalidraw-svg/"
GUIDE = "references/manifest-host.md"
TRUST = "references/release-trust.json"
HOST = "evidence/manifest-host.py.txt"
VERIFIER = "evidence/verify-and-run.py.txt"
SCRIPTS = {skill: f"verified/{skill}/{identity[0]}" for skill, identity in EXPECTED.items()}
MANIFESTS = {skill: f"manifests/{skill}/release-manifest.json" for skill in EXPECTED}
PACKAGE_PATHS = {
    HOST: PREFIX + "references/manifest-host.py.txt",
    VERIFIER: PREFIX + "references/verify-and-run.py.txt",
    **{member: f"skills/{skill}/scripts/{EXPECTED[skill][0]}"
       for skill, member in SCRIPTS.items()},
    **{member: f"skills/{skill}/scripts/release-manifest.json"
       for skill, member in MANIFESTS.items()},
}


# Keep the old fixture suites intact and exercise the 1.3.63 gate independently.
class IndependentLoaderTests(unittest.TestCase):
    """Verify actual package contents and distinguish refusal from verified fallback."""

    def setUp(self) -> None:
        """Read exact installed resources and use private test paths."""
        specified = os.getenv("INDEPENDENT_LOADER_CANDIDATE")
        candidate = Path(specified) if specified else CANDIDATE
        if not specified and not candidate.is_file():
            self.skipTest("Build the 1.3.63 candidate or specify its path")
        self.bundle = ZipFile(candidate)
        self.addCleanup(self.bundle.close)
        temp = tempfile.TemporaryDirectory(dir=os.getenv("MANIFEST_DELIVERY_TMP"))
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.cache = self.root / "cache"
        self.raw = self.bundle.read(PREFIX + TRUST)
        self.payloads = self.read_payloads(self.bundle)
        text = self.bundle.read(PREFIX + GUIDE)
        self.loader = text.split(b"```python\n", 1)[1].split(b"```", 1)[0]
        self.boot = {}
        exec(compile(self.loader, "installed-loader", "exec"), self.boot)
        self.load = self.boot["load_host"]
        self.scene = self.root / "scene.excalidraw"
        self.scene.write_text(json.dumps(SCENE), encoding="utf-8")
        self.draft = self.root / "draft.md"
        self.draft.write_text("# Pilot Draft\n\nThe pilot passed.\n", encoding="utf-8")

    def test_release_scope_and_identities(self) -> None:
        """Check all inventory hashes and compare every preserved prior ZIP entry."""
        self.assertIsNone(self.bundle.testzip())
        self.assertLessEqual(len(self.raw), 2048)
        bundle = json.loads(self.bundle.read("bundle-manifest.json"))
        self.assertEqual(bundle["version"], RELEASE)
        self.assertEqual(len(bundle["skills"]), 12)
        self.assertEqual(len(self.bundle.namelist()), len(set(self.bundle.namelist())))
        records = bundle["manifest_delivery_pilot"]
        self.assertEqual(records["base_sha256"], hashlib.sha256(PRIOR.read_bytes()).hexdigest())
        self.assertEqual(records["loader"], self.identity(self.loader))
        self.assertEqual(records["trust_record"], self.identity(self.raw))
        for row in bundle["files"]:
            self.assertEqual(self.identity(self.bundle.read(row["path"]))["sha256"], row["sha256"])
        host_configs = {"manifest.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"}
        changed = host_configs | {"bundle-manifest.json"}
        for name in host_configs:
            self.assertEqual(json.loads(self.bundle.read(name))["version"], RELEASE)
        with ZipFile(PRIOR) as prior:
            self.assertCountEqual(prior.namelist(), self.bundle.namelist())
            for skill, member in SCRIPTS.items():
                prefix = f"skills/{skill}/"
                for path in (GUIDE, TRUST):
                    self.assertEqual(self.bundle.read(prefix + path), self.bundle.read(PREFIX + path))
                changed.update(prefix + path for path in (
                    GUIDE, TRUST, "scripts/release-manifest.json",
                    "references/manifest-host.py.txt", "references/script-delivery.md",
                ))
                old_manifest = json.loads(prior.read(PACKAGE_PATHS[MANIFESTS[skill]]))
                old_manifest["agent_toolkit_version"] = RELEASE
                self.assertEqual(json.loads(self.payloads[MANIFESTS[skill]]), old_manifest)
                _, size, digest = EXPECTED[skill]
                self.assertEqual(self.identity(self.payloads[member]), {"bytes": size, "sha256": digest})
            self.assertEqual(
                {name for name in prior.namelist() if prior.read(name) != self.bundle.read(name)},
                changed,
            )

    def test_compatible_library_and_warm_outputs(self) -> None:
        """Run both consumers with the current ZIP, then with only verified warm files."""
        archive = self.write_zip("compatible", self.payloads)
        for skill in SCRIPTS:
            events, stdout = self.invoke(skill, archive=archive, label="cold")
            self.assertEqual(events[-1]["delivery_path"], "library_file")
            if skill == "editorial-style":
                self.assertIn("Enforced issues: 0", stdout)
                self.assertIn("advisory): 0", stdout)
        self.assertEqual(self.read_host()["collect"](self.raw, RELEASE, self.cache)[0],
                         self.payloads)
        before = {path: path.stat().st_mtime_ns for path in self.cache.rglob("*") if path.is_file()}
        for skill in SCRIPTS:
            events, _ = self.invoke(skill, label="warm")
            self.assertEqual(events[0]["path"], "local")
            self.assertEqual(events[-1]["delivery_path"], "warm_cache")
        self.assertEqual(before, {path: path.stat().st_mtime_ns for path in before})
        self.assertEqual((self.root / "cold.svg").read_bytes(), (self.root / "warm.svg").read_bytes())
        self.assertIn(b'fill="#a5d8ff"', (self.root / "warm.svg").read_bytes())
        if self.browser:
            self.assertEqual((self.root / "cold.png").read_bytes(),
                             (self.root / "warm.png").read_bytes())
            self.assertTrue((self.root / "warm.png").read_bytes().startswith(b"\x89PNG"))
        for prose, code, finding in (
            ("This test \u2014 not a clean draft.", 1, "Enforced issues: 1"),
            ("The test simply checks one input.", 0, "advisory): 1"),
        ):
            self.draft.write_text(f"# Pilot Draft\n\n{prose}\n", encoding="utf-8")
            _, stdout = self.invoke("editorial-style", expected=code)
            self.assertIn(finding, stdout)

    def test_prior_release_requires_current_metadata(self) -> None:
        """Recover only three matching prior payloads, then create a distinct cache."""
        with ZipFile(PRIOR) as bundle:
            old_record = bundle.read(PREFIX + TRUST)
            previous = self.read_payloads(bundle)
        archive = self.write_zip("prior", previous)
        self.assertEqual({name for name, data in previous.items() if data == self.payloads[name]},
                         {*SCRIPTS.values(), VERIFIER})
        self.assert_blocked(archive, raw=old_record)
        self.assert_blocked(archive)
        installed = self.write_installed({
            name: self.payloads[name] for name in (HOST, *MANIFESTS.values())
        })
        for skill in SCRIPTS:
            events, _ = self.invoke(skill, archive=archive, installed=installed)
            if skill == next(iter(SCRIPTS)):
                self.assertEqual(events[0]["path"], "installed")
            self.assertFalse(any(event.get("member") in MANIFESTS.values()
                                 and event["path"] == "library" and event["status"] == "verified"
                                 for event in events[1]["events"]))
            self.assertEqual(events[-1]["delivery_path"], "library_file")
        host = self.read_host()
        recovered, _ = host["collect"](self.raw, RELEASE, self.cache)
        output = self.root / f"agent-toolkit-{RELEASE}-delivery-cache.zip"
        host["create_cache"](self.raw, RELEASE, recovered, output)
        with ZipFile(output) as migrated:
            self.assertIsNone(migrated.testzip())
            self.assertEqual({name: migrated.read(name) for name in migrated.namelist()},
                             self.payloads)
        with self.assertRaises(FileExistsError):
            host["create_cache"](self.raw, RELEASE, recovered, output)

    def test_installed_text_and_interrupted_staging(self) -> None:
        """Recover from partial cache files and never publish an interrupted cache ZIP."""
        initial = self.cache / "meta" / RELEASE / HOST
        initial.parent.mkdir(parents=True)
        initial.write_bytes(self.payloads[HOST][:40])
        self.assert_blocked(self.root / "missing.zip")
        installed = self.write_installed({
            name: data for name, data in self.payloads.items() if name not in SCRIPTS.values()
        })
        for skill, member in SCRIPTS.items():
            source = self.root / f"{skill}.txt"
            source.write_bytes(self.payloads[member][:-1])
            self.invoke(skill, installed=installed, source=source, expected=2)
            self.assertFalse(self.cache.joinpath(RELEASE, skill, EXPECTED[skill][2],
                                                 EXPECTED[skill][0]).is_file())
            source.write_bytes(self.payloads[member])
            events, _ = self.invoke(skill, installed=installed, source=source)
            self.assertEqual(events[-1]["delivery_path"], "installed_text")
        host = self.read_host()
        values, _ = host["collect"](self.raw, RELEASE, self.cache)
        self.assertEqual(values, self.payloads)
        output = self.root / f"agent-toolkit-{RELEASE}-delivery-cache.zip"
        with patch.object(ZipFile, "writestr", side_effect=OSError("interrupted")):
            with self.assertRaisesRegex(OSError, "interrupted"):
                host["create_cache"](self.raw, RELEASE, values, output)
        self.assertFalse(output.exists())
        host["create_cache"](self.raw, RELEASE, values, output)
        self.assertTrue(output.is_file())

    def test_reject_record_and_helper_before_compile(self) -> None:
        """Show that malformed records and changed helper bytes never reach compile."""
        archive = self.write_zip("good", self.payloads)
        for raw in (
            b"{", b"null", b'{"schema":1,' + self.raw[1:], self.raw + b" ",
            self.raw.replace(b'"schema":1', b'"schema":true'),
            self.raw.replace(b'"release":"1.3.63"', b'"release":"1.3.62"'),
            self.raw.replace(b'"path":"references/manifest-host.py.txt"', b'"path":"../host"'),
            self.raw.replace(b'"version":"1.4.0"', b'"version":"1.5.0"'),
        ):
            with self.subTest(record=raw[:80]):
                self.assert_blocked(archive, raw=raw)
        with patch("builtins.compile") as compiler, self.assertRaises(ValueError):
            self.load(self.raw, "1.3.62", self.cache, archive)
        compiler.assert_not_called()
        good = self.payloads[HOST]
        for number, bad in enumerate((b"!" + good[1:], good[:-1] + b"!",
                                      good + b"raise SystemExit(99)\n")):
            mutant = self.write_zip(f"bad-host-{number}", self.payloads | {HOST: bad})
            self.assert_blocked(mutant)

    def test_archive_gate_and_crc(self) -> None:
        """Refuse unsafe metadata before payload reads and reject CRC/truncation faults."""
        link = ZipInfo(HOST)
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for label, additions, compression in (
            ("unexpected", [("unrelated.txt", b"no")], ZIP_DEFLATED),
            ("traversal", [("../escape", b"no")], ZIP_DEFLATED),
            ("duplicate", [(HOST, self.payloads[HOST])], ZIP_DEFLATED),
            ("case", [(HOST.upper(), b"no")], ZIP_DEFLATED),
            ("symlink", [(link, b"no")], ZIP_DEFLATED),
            ("expanded", [(VERIFIER, b"x" * ((1 << 20) + 1))], ZIP_DEFLATED),
            ("compression", [], ZIP_BZIP2),
        ):
            with self.subTest(case=label):
                archive = self.write_zip(label, {HOST: self.payloads[HOST]}, additions, compression)
                with patch.object(ZipFile, "read") as read:
                    self.assert_blocked(archive)
                read.assert_not_called()
        large = self.root / "oversized.zip"
        large.write_bytes(b" " * ((2 << 20) + 1))
        self.assert_blocked(large)
        expanded = self.write_zip(
            "aggregate", {name: b"x" * (1 << 20) for name in PACKAGE_PATHS},
        )
        with patch.object(ZipFile, "read") as read:
            self.assert_blocked(expanded)
        read.assert_not_called()
        intact = self.write_zip("crc", {HOST: self.payloads[HOST]})
        truncated = self.root / "truncated.zip"
        payload = bytearray(intact.read_bytes())
        truncated.write_bytes(payload[:-12])
        self.assert_blocked(truncated)
        central = payload.index(b"PK\x01\x02")
        payload[central + 16] ^= 1
        intact.write_bytes(payload)
        self.assert_blocked(intact)

    def test_verify_and_compile_same_snapshot(self) -> None:
        """Downgrade a materialized path after authentication without changing executed bytes."""
        installed = self.write_installed({HOST: self.payloads[HOST]})
        path = installed / HOST
        exact = self.payloads[HOST]

        # Replace the candidate just as the interpreter receives the verified bytes.
        def replace_path(data, *args, **kwargs):
            self.assertEqual(data, exact)
            path.write_bytes(b"raise SystemExit(99)\n".ljust(len(exact)))
            return compile_source(data, *args, **kwargs)

        compile_source = compile
        with patch("builtins.compile", side_effect=replace_path):
            host = self.read_host(installed=installed)
        self.assertEqual(host["AUTHENTICATED_HOST"], exact)
        with patch("builtins.compile") as compiler, self.assertRaises(ValueError):
            self.load(self.raw, RELEASE, self.cache, installed=installed)
        compiler.assert_not_called()

    def test_archive_snapshot_reuse_and_replacement(self) -> None:
        """Keep the initially inspected ZIP snapshot if the materialized path changes."""
        archive = self.write_zip("snapshot", self.payloads)
        host = self.read_host(archive=archive)
        archive.write_bytes(b"Archive replaced after helper authentication.")
        values, events = host["collect"](self.raw, RELEASE, self.cache, archive=archive)
        self.assertEqual(values, self.payloads)
        self.assertIn(True, [event.get("loader_snapshot_reused") for event in events])
        self.assert_blocked(archive)

    def test_installed_block_validation(self) -> None:
        """Reject a changed indexed block and recover with the exact installed block."""
        for skill, member in SCRIPTS.items():
            with self.subTest(skill=skill):
                blocks = self.root / f"{skill}-blocks"
                blocks.mkdir()
                manifest = json.loads(self.payloads[MANIFESTS[skill]])
                for entry in manifest["delivery"]["blocks"]:
                    resource = entry["resource"]
                    filename = Path(resource).name
                    (blocks / filename).write_bytes(self.bundle.read(f"skills/{skill}/{resource}"))
                block = blocks / "block-002.txt"
                valid = block.read_bytes()
                block.write_bytes(b"!" + valid[1:])
                library = self.write_zip(skill, self.payloads | {member: b"!"})
                events, _ = self.invoke(skill, archive=library, blocks=blocks, expected=2)
                self.assertEqual(events[-1]["events"][-1]["failed_blocks"], [2])
                block.write_bytes(valid)
                events, _ = self.invoke(skill, archive=library, blocks=blocks)
                self.assertEqual(events[-1]["delivery_path"], "installed_blocks")

    def test_corrupt_manifests_verifier_and_consumers(self) -> None:
        """Stop genuine launches for bad bytes, then permit separately verified inputs."""
        for index, member in enumerate((*MANIFESTS.values(), *SCRIPTS.values(), VERIFIER)):
            targets = [skill for skill in SCRIPTS
                       if member in (MANIFESTS[skill], SCRIPTS[skill], VERIFIER)]
            for skill in targets:
                with self.subTest(member=member, skill=skill):
                    self.cache = self.root / f"case-{index}-{skill}"
                    mutant = b"!" + self.payloads[member][1:]
                    archive = self.write_zip(skill, self.payloads | {member: mutant})
                    self.invoke(skill, archive=archive, expected=2)
                    installed = self.write_installed({member: self.payloads[member]})
                    events, _ = self.invoke(skill, archive=archive, installed=installed)
                    self.assertTrue(any(e["member"] == member and e["path"] == "installed"
                                        and e["status"] == "verified"
                                        for e in events[1]["events"] if "member" in e))
                    installed.joinpath(member).unlink()

    # Keep fixture and logging code independent of the packaged implementation.
    @staticmethod
    def identity(data: bytes) -> dict:
        """Return the measured length and digest."""
        return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

    @staticmethod
    def read_payloads(bundle: ZipFile) -> dict:
        """Read the six known package resources."""
        return {name: bundle.read(path) for name, path in PACKAGE_PATHS.items()}

    def write_installed(self, values: dict) -> Path:
        """Stage named installed bytes outside the private cache."""
        directory = self.root / "installed"
        for name, data in values.items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return directory

    def write_zip(self, label: str, values: dict, extra: list = (),
                  compression: int = ZIP_DEFLATED) -> Path:
        """Create a local fixture, including explicitly tested duplicate entries."""
        path = self.root / (label + ".zip")
        with warnings.catch_warnings(), ZipFile(path, "w", compression=compression) as archive:
            warnings.filterwarnings("ignore", message="Duplicate name:")
            for name, data in [*values.items(), *extra]:
                archive.writestr(name, data)
        return path

    def assert_blocked(self, archive: Path, raw: bytes | None = None) -> None:
        """Assert that the loader cannot submit any code to the compiler."""
        with patch("builtins.compile") as compiler, self.assertRaises(ValueError):
            self.load(self.raw if raw is None else raw, RELEASE, self.cache, archive)
        compiler.assert_not_called()

    def read_host(self, archive: Path | None = None, installed: Path | None = None) -> dict:
        """Run the installed loader while retaining process stderr for test assertions."""
        with redirect_stderr(StringIO()):
            return self.load(self.raw, RELEASE, self.cache, archive, installed)

    @property
    def browser(self) -> str | None:
        """Return the explicitly configured Chromium path."""
        return os.getenv("EXCALIDRAW_SVG_TEST_BROWSER")

    def invoke(
        self, skill: str, archive: Path | None = None, installed: Path | None = None,
        source: Path | None = None, blocks: Path | None = None, label: str = "output",
        expected: int = 0,
    ) -> tuple[list, str]:
        """Run a genuine consumer through the packaged loader and verifier."""
        args = [str(self.draft)]
        if skill == "excalidraw-svg":
            args = [str(self.scene), "--svg", str(self.root / f"{label}.svg")]
            if self.browser and label in ("cold", "warm"):
                args += ["--png", str(self.root / f"{label}.png"), "--browser", self.browser]
        stdout, stderr = StringIO(), StringIO()

        # Capture the real process output; StringIO alone cannot redirect child handles.
        run_process = subprocess.run

        def capture_process(command, **kwargs):
            result = run_process(command, capture_output=True, encoding="utf-8",
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **kwargs)
            stdout.write(result.stdout)
            stderr.write(result.stderr)
            return result

        with redirect_stderr(stderr), redirect_stdout(stdout), patch(
            "subprocess.run", side_effect=capture_process
        ):
            try:
                host = self.load(self.raw, RELEASE, self.cache, archive, installed)
                code = host["launch"](self.raw, RELEASE, skill, self.cache, args,
                                      archive, installed, source, blocks)
            except ValueError as error:
                code = 2
                print(json.dumps({"phase": "host_refusal", "command": None,
                                  "error": str(error)}), file=sys.stderr)
        events = [json.loads(line) for line in stderr.getvalue().splitlines() if line.startswith("{")]
        if log := os.getenv("INDEPENDENT_LOADER_LOG"):
            outputs = {}
            if code == 0 and skill == "excalidraw-svg":
                outputs["svg"] = self.identity((self.root / f"{label}.svg").read_bytes())
                if self.browser and label in ("cold", "warm"):
                    outputs["png"] = self.identity((self.root / f"{label}.png").read_bytes())
            with Path(log).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"case": self.id(), "skill": skill, "label": label,
                                         "exit_code": code, "events": events,
                                         "outputs": outputs, "stdout": stdout.getvalue()}) + "\n")
        self.assertEqual(code, expected, stderr.getvalue() + stdout.getvalue())
        if expected == 2:
            self.assertIsNone(events[-1]["command"])
        else:
            self.assertEqual(events[-1]["exit_code"], expected)
            phases = [event["phase"] for event in events[-1]["events"]]
            self.assertIn("pre_execution_verification", phases)
        return events, stdout.getvalue()


# Allow test discovery or direct execution.
if __name__ == "__main__":
    unittest.main()
