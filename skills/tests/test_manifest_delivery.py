# ---------------------------------------------------------------------------
# Description   : Test the Task 04C trust boundary and genuine packaged consumers
# Context       : Agent Toolkit shared script delivery pilot
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Exercise first text recovery and poisoned warm cache handling
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Use actual package resources and an independent local fixture archive.
import hashlib
import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
import warnings
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from time import perf_counter
from unittest.mock import patch
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from test_shared_script_delivery import EXPECTED, SCENE

# Pin the test release independently of the builder.
BUNDLES = Path(__file__).resolve().parents[1] / "_bundles"
PRIOR = BUNDLES / "agent-toolkit-1.3.61.plugin.zip"
CANDIDATE = BUNDLES / "manifest-04c/agent-toolkit-1.3.62.plugin.zip"
RELEASE = "1.3.62"
VERIFIER = "evidence/verify-and-run.py.txt"
HOST = "evidence/manifest-host.py.txt"
TRUST = "skills/excalidraw-svg/references/release-trust.json"
VERIFIER_HASH = "dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e"

# Call the same bootstrap used by the installed guide and report all subprocesses.
RUNNER = """
import json, sys
from pathlib import Path
inputs = json.loads(sys.argv[1])
raw = Path(inputs['record']).read_bytes()
root = Path(inputs['root'])
archive = Path(inputs['archive']) if inputs['archive'] else None
installed = Path(inputs['installed']) if inputs['installed'] else None
try:
    host = load_host(raw, inputs['release'], root, archive, installed)
    values, events = host['collect'](raw, inputs['release'], root, archive, installed)
    print(json.dumps({'phase': 'host_selection', 'events': events}), file=sys.stderr)
    exit_code = host['run_verified'](
        raw, inputs['release'], inputs['skill'], root, values, inputs['args'],
        source=Path(inputs['source']) if inputs['source'] else None,
        blocks=Path(inputs['blocks']) if inputs['blocks'] else None,
    )
except ValueError as error:
    print(json.dumps({'phase': 'host_refusal', 'command': None, 'exit_code': None,
                      'error': str(error)}), file=sys.stderr)
    raise SystemExit(2)
raise SystemExit(exit_code)
"""


# Exercise exact package resources, not a local reimplementation of their check.
class ManifestDeliveryTests(unittest.TestCase):
    """Keep missing evidence distinct from an intentional local cache miss."""

    def setUp(self) -> None:
        """Read the installed resources from the candidate and create a fresh root."""
        specified = os.getenv("MANIFEST_DELIVERY_CANDIDATE")
        candidate = Path(specified) if specified else CANDIDATE
        if not specified and (not candidate.is_file() or not PRIOR.is_file()):
            self.skipTest("Build the 1.3.62 candidate and retain the verified 1.3.61 ZIP")
        self.bundle = ZipFile(candidate)
        self.addCleanup(self.bundle.close)
        temp = tempfile.TemporaryDirectory(dir=os.getenv("MANIFEST_DELIVERY_TMP"))
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.raw = self.bundle.read(TRUST)
        self.trust = self.root / "installed.json"
        self.trust.write_bytes(self.raw)
        page = self.bundle.read(
            "skills/excalidraw-svg/references/manifest-host.md"
        ).decode("utf-8")
        self.bootstrap = page.split("```python\n", 1)[1].split("```", 1)[0]
        self.boot = {"__name__": "installed_bootstrap"}
        exec(compile(self.bootstrap, "installed-bootstrap", "exec"), self.boot)
        self.files = self.boot["inventory"](self.raw, RELEASE)
        self.payloads = {
            member: self.bundle.read(self.package_path(item))
            for member, item in self.files.items()
        }

    def test_distribution_scope_and_identity(self) -> None:
        """Compare every old entry and verify the complete new file inventory."""
        self.assertLessEqual(len(self.raw), 2048)
        self.assertEqual(
            self.raw, self.bundle.read("skills/editorial-style/references/release-trust.json")
        )
        self.assertIsNone(self.bundle.testzip())
        inventory = json.loads(self.bundle.read("bundle-manifest.json"))
        self.assertEqual(inventory["version"], RELEASE)
        self.assertEqual(len(inventory["skills"]), 12)
        manifest_entries = {row["path"] for row in inventory["files"]}
        self.assertEqual(len(manifest_entries), len(inventory["files"]))
        for row in inventory["files"]:
            self.assertEqual(self.digest(self.bundle.read(row["path"])), row["sha256"])
        host = {"manifest.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
        for member in host:
            self.assertEqual(json.loads(self.bundle.read(member))["version"], RELEASE)
        changed = host | {"bundle-manifest.json"}
        added = set()
        with ZipFile(PRIOR) as old:
            for skill, (name, size, digest) in EXPECTED.items():
                prefix = f"skills/{skill}/"
                program = self.bundle.read(prefix + "scripts/" + name)
                self.assertEqual((len(program), self.digest(program)), (size, digest))
                self.assertEqual(program, old.read(prefix + "scripts/" + name))
                mpath = prefix + "scripts/release-manifest.json"
                previous = json.loads(old.read(mpath))
                previous["agent_toolkit_version"] = RELEASE
                self.assertEqual(json.loads(self.bundle.read(mpath)), previous)
                changed.update({mpath, prefix + "references/script-delivery.md"})
                added.update(prefix + "references/" + path for path in (
                    "release-trust.json", "manifest-host.md", "manifest-host.py.txt",
                ))
                self.assertEqual(
                    self.digest(self.bundle.read(prefix + "references/verify-and-run.py.txt")),
                    VERIFIER_HASH,
                )
            self.assertEqual(set(self.bundle.namelist()) - set(old.namelist()), added)
            self.assertEqual(
                {name for name in old.namelist() if old.read(name) != self.bundle.read(name)},
                changed,
            )

    def test_first_miss_cache_creation_and_fresh_warm_execution(self) -> None:
        """Generate a minimal verified cache and execute both genuine consumers twice."""
        stage = self.write_installed({
            name: data for name, data in self.payloads.items()
            if not name.startswith("verified/")
        })
        empty = self.root / "first"
        with self.assertRaisesRegex(ValueError, "no authenticated host helper"):
            self.boot["load_host"](self.raw, RELEASE, empty)
        with redirect_stderr(StringIO()):
            host = self.boot["load_host"](self.raw, RELEASE, empty, installed=stage)
        unavailable = self.root / "unavailable.zip"
        _, events = host["collect"](self.raw, RELEASE, empty, installed=stage)
        self.assertIn("not_materialized", [event["status"] for event in events])
        draft = self.root / "draft.md"
        draft.write_text("# Pilot Draft\n\nThe pilot passed.\n", encoding="utf-8")
        scene = self.root / "scene.excalidraw"
        scene.write_text(json.dumps(SCENE), encoding="utf-8")
        for skill, args in (
            ("editorial-style", [str(draft)]),
            ("excalidraw-svg", [str(scene), "--svg", str(self.root / "first.svg")]),
        ):
            source = self.root / f"{skill}-source.txt"
            source.write_bytes(self.payloads[host["script_member"](skill)])
            logs, _ = self.launch(
                skill, empty, args, archive=unavailable, installed=stage, source=source,
            )
            self.assertEqual(logs[-1]["delivery_path"], "installed_text")
            self.assertTrue(any(
                event.get("path") == "library_inspection" and event["status"] == "rejected"
                for event in logs[1]["events"]
            ))
        values, _ = host["collect"](self.raw, RELEASE, empty)
        self.assertEqual(values, self.payloads)
        output = self.root / f"agent-toolkit-{RELEASE}-delivery-cache.zip"
        host["create_cache"](self.raw, RELEASE, values, output)
        with ZipFile(output) as cache:
            self.assertEqual(set(cache.namelist()), set(self.files))
            self.assertIsNone(cache.testzip())
        (self.root / "rebuild").mkdir()
        other = self.root / "rebuild" / output.name
        host["create_cache"](self.raw, RELEASE, values, other)
        self.assertEqual(output.read_bytes(), other.read_bytes())
        with self.assertRaises(FileExistsError):
            host["create_cache"](self.raw, RELEASE, values, other)

        # Compare clean and warm diagram output with the same backend and fixture.
        fresh = self.root / "fresh"
        browser = os.getenv("EXCALIDRAW_SVG_TEST_BROWSER")
        for label in ("cold", "warm"):
            argv = [str(scene), "--svg", str(self.root / f"{label}.svg")]
            if browser:
                argv += ["--png", str(self.root / f"{label}.png"), "--browser", browser]
            logs, _ = self.launch(
                "excalidraw-svg", fresh, argv, archive=output if label == "cold" else None
            )
            self.assertEqual(logs[0]["path"], "library" if label == "cold" else "local")
            self.assertEqual(
                logs[-1]["delivery_path"], "library_file" if label == "cold" else "warm_cache"
            )
            if label == "cold":
                before = {p: p.stat().st_mtime_ns for p in fresh.rglob("*") if p.is_file()}
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
        self.assertEqual((self.root / "cold.svg").read_bytes(), (self.root / "warm.svg").read_bytes())
        self.assertIn(b'fill="#a5d8ff"', (self.root / "cold.svg").read_bytes())
        if browser:
            self.assertEqual((self.root / "cold.png").read_bytes(),
                             (self.root / "warm.png").read_bytes())
        compiler_manifest = self.payloads["manifests/excalidraw-svg/release-manifest.json"]
        compiler_hash = EXPECTED["excalidraw-svg"][2]
        sidecar = fresh / RELEASE / "excalidraw-svg" / compiler_hash / "release-manifest.json"
        self.assertEqual(sidecar.read_bytes(), compiler_manifest)

        # Check clean, enforced, and advisory exits without rerouting the checker.
        for label, text, code, counts in (
            ("cold", "The pilot passed.", 0, ("Enforced issues: 0", "advisory): 0")),
            ("warm", "The pilot passed.", 0, ("Enforced issues: 0", "advisory): 0")),
            ("enforced", "This test — not a clean draft.", 1, ("Enforced issues: 1",)),
            ("advisory", "The test simply checks one input.", 0, ("advisory): 1",)),
        ):
            draft.write_text(f"# Pilot Draft\n\n{text}\n", encoding="utf-8")
            logs, stdout = self.launch(
                "editorial-style", fresh, [str(draft)], archive=output if label == "cold" else None,
                expected=code,
            )
            self.assertEqual(logs[-1]["exit_code"], code)
            self.assertEqual(logs[-1]["delivery_path"],
                             "library_file" if label == "cold" else "warm_cache")
            for count in counts:
                self.assertIn(count, stdout)

    def test_warm_sidecar_and_neighbor_are_not_authorities(self) -> None:
        """Repair a poisoned sidecar but refuse executable neighbors before launching."""
        archive = self.write_zip(self.payloads, "warm-candidate.zip")
        root = self.root / "cache"
        skill = "excalidraw-svg"
        scene = self.root / "scene.excalidraw"
        scene.write_text(json.dumps(SCENE), encoding="utf-8")
        args = [str(scene), "--svg", str(self.root / "diagram.svg")]
        self.launch(skill, root, args, archive=archive)
        sidecar = root / RELEASE / skill / EXPECTED[skill][2] / "release-manifest.json"
        sidecar.write_bytes(b'{"stale":true}')
        self.launch(skill, root, args)
        meta = f"manifests/{skill}/release-manifest.json"
        self.assertEqual(sidecar.read_bytes(), self.payloads[meta])
        (root / "meta" / RELEASE / meta).write_bytes(b'{"stale":true}')
        logs, _ = self.launch(skill, root, args, expected=2)
        self.assertIsNone(logs[-1]["command"])
        self.launch(skill, root, args, archive=archive)
        (sidecar.parent / "json.py").write_text("raise SystemExit(99)\n", encoding="utf-8")
        logs, _ = self.launch(skill, root, args, expected=2)
        self.assertIn("unexpected files beside the consumer", logs[-1]["error"])
        self.assertIsNone(logs[-1]["command"])

    def test_stale_missing_and_altered_manifest_fallback(self) -> None:
        """Reject any noncurrent full manifest, even if the source digest is correct."""
        source = dict(self.payloads)
        installed = self.write_installed(source)
        for skill in EXPECTED:
            name = f"manifests/{skill}/release-manifest.json"
            current = json.loads(source[name])
            for mode in ("missing", "count", "digest", "block", "stale", "skill", "keys"):
                with self.subTest(skill=skill, corruption=mode):
                    values = dict(source)
                    mutant = json.loads(source[name])
                    if mode == "missing":
                        values.pop(name)
                    elif mode == "count":
                        values[name] = source[name] + b" "
                    elif mode == "keys":
                        values[name] = b'{"skill_version":"0.0.0",' + source[name][1:]
                    else:
                        if mode == "digest":
                            mutant["delivery"]["sha256"] = "0" * 64
                        elif mode == "block":
                            mutant["delivery"]["blocks"][0]["sha256"] = "0" * 64
                        elif mode == "stale":
                            mutant["agent_toolkit_version"] = "1.3.61"
                        else:
                            mutant["skill_version"] = "0.0.0"
                        values[name] = (json.dumps(mutant, indent=2) + "\n").encode()
                    archive = self.write_zip(values, f"{skill}-{mode}.zip")
                    root = self.root / "probe"
                    with redirect_stderr(StringIO()):
                        host = self.boot["load_host"](self.raw, RELEASE, root, archive)
                    results, events = host["collect"](self.raw, RELEASE, root, archive)
                    self.assertNotIn(name, results)
                    with self.assertRaisesRegex(ValueError, "missing or unverified"):
                        host["run_verified"](self.raw, RELEASE, skill, root, results, [])
                    results, events = host["collect"](
                        self.raw, RELEASE, root, archive, installed
                    )
                    self.assertEqual(json.loads(results[name]), current)
                    self.assertTrue(any(
                        e.get("member") == name and e.get("path") == "installed"
                        and e["status"] == "verified" for e in events
                    ))

    def test_upgrade_reuses_only_prior_eligible_executables(self) -> None:
        """Use actual 1.3.61 manifests and require independently pinned current ones."""
        with ZipFile(PRIOR) as prior:
            values = {
                member: prior.read(self.package_path(item))
                for member, item in self.files.items() if member != HOST
            }
        old = self.write_zip(values, "previous-release.zip")
        root = self.root / "upgrade"
        installed = self.write_installed({HOST: self.payloads[HOST]} | {
            name: data for name, data in self.payloads.items() if name.startswith("manifests/")
        })
        with self.assertRaisesRegex(ValueError, "no authenticated host helper"):
            self.boot["load_host"](self.raw, RELEASE, root, old)
        with redirect_stderr(StringIO()):
            host = self.boot["load_host"](self.raw, RELEASE, root, old, installed)
        found, events = host["collect"](self.raw, RELEASE, root, old, installed)
        self.assertEqual(found, self.payloads)
        for skill in EXPECTED:
            self.assertIn((f"manifests/{skill}/release-manifest.json", "installed"),
                          {(e.get("member"), e.get("path")) for e in events
                           if e["status"] == "verified"})
            self.assertIn((host["script_member"](skill), "library"),
                          {(e.get("member"), e.get("path")) for e in events
                           if e["status"] == "verified"})
        draft, scene = self.root / "draft.md", self.root / "scene.excalidraw"
        draft.write_text("# Pilot Draft\n\nThe pilot passed.\n", encoding="utf-8")
        scene.write_text(json.dumps(SCENE), encoding="utf-8")
        for skill, args in (
            ("editorial-style", [str(draft)]),
            ("excalidraw-svg", [str(scene), "--svg", str(self.root / "upgraded.svg")]),
        ):
            logs, _ = self.launch(skill, root, args, archive=old, installed=installed)
            self.assertEqual(logs[-1]["delivery_path"], "library_file")

    def test_bad_verifier_helper_and_trust_stop_before_loading(self) -> None:
        """Reject modified code and malformed or ambiguous release authorities."""
        values = dict(self.payloads)
        values[HOST] = b"raise SystemExit(99)\n".ljust(len(values[HOST]))
        archive = self.write_zip(values, "bad-host.zip")
        with self.assertRaisesRegex(ValueError, "no authenticated host helper"):
            self.boot["load_host"](self.raw, RELEASE, self.root, archive)
        values[HOST] = self.payloads[HOST]
        values[VERIFIER] = b"raise SystemExit(99)\n".ljust(len(values[VERIFIER]))
        bad_verifier = self.write_zip(values, "bad-verifier.zip")
        for skill in EXPECTED:
            logs, _ = self.launch(skill, self.root, [], archive=bad_verifier, expected=2)
            self.assertEqual(logs[-1]["phase"], "host_refusal")
            self.assertIsNone(logs[-1]["command"])
        for raw in (
            b"{", b"null", b'{"schema": 1,' + self.raw[1:],
            self.raw.replace(b'"bytes":10709', b'"bytes":10709,"bytes":10709'),
            self.raw.replace(b'"schema":1', b'"schema":true'),
            self.raw.replace(b'"release":"1.3.62"', b'"release":"1.3.61"'),
            self.raw.replace(b'"bytes":10709', b'"bytes":-1'),
            self.raw.replace(
                b'"skills/excalidraw-svg/scripts/render_scene.py"', b'"../unsafe.py"'
            ),
            self.raw.replace(b'"version":"1.4.0"', b'"version":"1.2.1"'),
            self.raw + b" " * 2048,
        ):
            with self.subTest(record=raw[:80]), self.assertRaises(ValueError):
                self.boot["load_host"](raw, RELEASE, self.root, archive)

    def test_unsafe_zip_and_restricted_member_reads(self) -> None:
        """Reject malicious metadata before loading any cache code or data."""
        installed = self.write_installed(self.payloads)
        with redirect_stderr(StringIO()):
            host = self.boot["load_host"](self.raw, RELEASE, self.root, installed=installed)
        symlink = ZipInfo("link")
        symlink.create_system = 3
        symlink.external_attr = (stat.S_IFLNK | 0o777) << 16
        # Bypass ZipInfo's Windows name normalization when assembling this fixture.
        backslash = ZipInfo("a/b")
        backslash.filename = "a\\b"
        extra = [
            [("../escape", b"x")], [("/absolute", b"x")], [("C:/drive", b"x")],
            [(backslash, b"x")], [(HOST, b"duplicate")], [(HOST.upper(), b"collision")],
            [("ambiguous", b"x"), ("ambiguous/child", b"x")],
            [(symlink, b"../../outside")], [("oversize", b"x" * (1024 * 1024 + 1))],
            [(f"member-{i}", b"x") for i in range(257)],
            [(f"expanded-{i}", b"x" * (1024 * 1024)) for i in range(5)],
        ]
        for i, additions in enumerate(extra):
            with self.subTest(case=i):
                archive = self.write_zip(self.payloads, f"unsafe-{i}.zip", additions)
                with self.assertRaisesRegex(ValueError, "no authenticated host helper"):
                    self.boot["load_host"](self.raw, RELEASE, self.root, archive)
                found, events = host["collect"](self.raw, RELEASE, self.root, archive)
                self.assertEqual(set(found), {HOST})
                self.assertTrue(any(e["status"] == "rejected" for e in events))
        packed = self.root / "oversize-zip.zip"
        with ZipFile(packed, "x") as oversized:
            oversized.writestr("too-large", b"0" * (2 * 1024 * 1024))
        with self.assertRaisesRegex(ValueError, "no authenticated host helper"):
            self.boot["load_host"](self.raw, RELEASE, self.root, packed)
        archive = self.write_zip(self.payloads | {"unrelated.txt": b"do not read"}, "safe.zip")
        original = ZipFile.read
        read_names = []

        # Verify which member streams were read, not only which files were written.
        def tracked(source: ZipFile, member, *args, **kwargs) -> bytes:
            read_names.append(member if isinstance(member, str) else member.filename)
            return original(source, member, *args, **kwargs)

        with patch.object(ZipFile, "read", tracked), redirect_stderr(StringIO()):
            host = self.boot["load_host"](self.raw, RELEASE, self.root, archive)
            found, _ = host["collect"](self.raw, RELEASE, self.root, archive)
        self.assertEqual(found, self.payloads)
        self.assertCountEqual(read_names, self.files.keys())

    def test_installed_block_repair_with_corrupt_library_executable(self) -> None:
        """Fail closed on a bad block and recover only the changed ordinal."""
        for skill, (filename, _, _) in EXPECTED.items():
            with self.subTest(skill=skill):
                values = dict(self.payloads)
                member = f"verified/{skill}/{filename}"
                values[member] = b"!" + values[member][1:]
                archive = self.write_zip(values, f"{skill}-bad-script.zip")
                root = self.root / skill
                blocks = self.root / f"{skill}-blocks"
                blocks.mkdir()
                manifest = json.loads(values[f"manifests/{skill}/release-manifest.json"])
                for entry in manifest["delivery"]["blocks"]:
                    path = entry["resource"]
                    (blocks / Path(path).name).write_bytes(self.bundle.read(f"skills/{skill}/{path}"))
                block = blocks / "block-002.txt"
                exact = block.read_bytes()
                block.write_bytes(b"!" + exact[1:])
                fixture = self.root / "input"
                fixture.write_text(
                    json.dumps(SCENE) if skill == "excalidraw-svg" else "# Clean Draft\n",
                    encoding="utf-8",
                )
                args = [str(fixture)]
                if skill == "excalidraw-svg":
                    args += ["--svg", str(self.root / "block.svg")]
                logs, _ = self.launch(skill, root, args, archive=archive, blocks=blocks, expected=2)
                self.assertIsNone(logs[-1]["command"])
                self.assertEqual(logs[-1]["events"][-1]["failed_blocks"], [2])
                block.write_bytes(exact)
                logs, _ = self.launch(skill, root, args, archive=archive, blocks=blocks)
                self.assertEqual(logs[-1]["delivery_path"], "installed_blocks")
                checks = [e for e in logs[-1]["events"]
                          if e["phase"] == "pre_execution_verification"]
                self.assertEqual(checks[0]["sha256"], EXPECTED[skill][2])

    def package_path(self, item: dict) -> str:
        """Translate the shared relative resource path for independent ZIP reads."""
        path = item["path"]
        return path if path.startswith("skills/") else f"skills/excalidraw-svg/{path}"

    def digest(self, data: bytes) -> str:
        """Compute a file hash independently of the packaged code."""
        return hashlib.sha256(data).hexdigest()

    def write_installed(self, values: dict) -> Path:
        """Stage exact resources separately from any cache."""
        directory = self.root / "installed"
        for name, data in values.items():
            path = directory / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return directory

    def write_zip(self, values: dict, name: str, extra: list | None = None) -> Path:
        """Construct deterministic ZIP fixtures including intentionally invalid metadata."""
        path = self.root / name
        with ZipFile(path, "x", compression=ZIP_DEFLATED) as archive:
            for member, data in list(values.items()) + (extra or []):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    archive.writestr(member, data)
        return path

    def launch(
        self, skill: str, root: Path, args: list, archive: Path | None = None,
        installed: Path | None = None, blocks: Path | None = None, expected: int = 0,
        source: Path | None = None,
    ) -> tuple[list, str]:
        """Run the installed bootstrap and capture the exact outer and inner commands."""
        config = {
            "record": str(self.trust), "release": RELEASE, "root": str(root), "skill": skill,
            "archive": str(archive) if archive else None, "args": args,
            "installed": str(installed) if installed else None,
            "blocks": str(blocks) if blocks else None,
            "source": str(source) if source else None,
        }
        command = [sys.executable, "-c", self.bootstrap + RUNNER, json.dumps(config)]
        start = perf_counter()
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8",
            env=os.environ | {"PYTHONIOENCODING": "utf-8"},
        )
        if log := os.getenv("MANIFEST_DELIVERY_LOG"):
            with Path(log).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({
                    "case": self.id(), "argv": command, "exit_code": result.returncode,
                    "stdout": result.stdout, "stderr": result.stderr,
                    "elapsed_ms": (perf_counter() - start) * 1000,
                }) + "\n")
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        records = [
            json.loads(line) for line in result.stderr.splitlines() if line.startswith("{")
        ]
        return records, result.stdout


# Allow unittest discovery or direct execution.
if __name__ == "__main__":
    unittest.main()
