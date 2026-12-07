# ---------------------------------------------------------------------------
# Description   : Validate exact delivery and execution of both pilot scripts
# Context       : Agent Toolkit shared script delivery pilot
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------

# Exercise the shipped loader through a real Python process.
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

# Keep fixture bytes and expected identities independent of the packager.
ROOT = Path(__file__).resolve().parents[2]
BASELINE = ROOT / "skills/_bundles/agent-toolkit-1.3.60.plugin.zip"
CANDIDATE = ROOT / "skills/_bundles/agent-toolkit-1.3.61.plugin.zip"
EXPECTED = {
    "excalidraw-svg": (
        "render_scene.py", 72872,
        "dc6326982e0b85ce597e0cd3a3ad17db9bcd1f4ef90957dff99cbc7bae26a81c",
    ),
    "editorial-style": (
        "editorial_check.py", 34604,
        "607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd",
    ),
}
LOADER_SETUP = """import json, sys
globals().update(json.loads(sys.argv[1]))
"""
SCENE = {
    "type": "excalidraw",
    "elements": [{
        "id": "card", "type": "rectangle", "x": 0, "y": 0, "width": 80,
        "height": 40, "strokeColor": "#1e1e1e", "backgroundColor": "#a5d8ff",
        "fillStyle": "solid",
    }],
    "appState": {},
    "files": {},
}


# Run each corruption and fallback scenario for both exact packaged scripts.
class SharedScriptDeliveryTests(unittest.TestCase):
    """Test the delivery interface rather than importing the verifier's internals."""

    def setUp(self) -> None:
        """Use a fresh local staging directory for each test."""
        temp_parent = os.getenv("SHARED_DELIVERY_TMP")
        temp = tempfile.TemporaryDirectory(dir=temp_parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        specified = os.getenv("SHARED_DELIVERY_CANDIDATE")
        candidate = Path(specified) if specified else CANDIDATE
        if not specified and (not candidate.is_file() or not BASELINE.is_file()):
            self.skipTest("Build the local pilot candidate and retain the accepted ZIP first")
        self.archive = ZipFile(candidate)
        self.addCleanup(self.archive.close)

    def test_package_inventory_and_scope(self) -> None:
        """Rehash every inventory entry and audit the overlay against the accepted ZIP."""
        self.assertIsNone(self.archive.testzip())
        manifest = json.loads(self.archive.read("bundle-manifest.json"))
        inventory = {item["path"]: item["sha256"] for item in manifest["files"]}
        self.assertEqual(len(inventory), len(manifest["files"]))
        for path, digest in inventory.items():
            self.assertEqual(hashlib.sha256(self.archive.read(path)).hexdigest(), digest)
        host_files = {"manifest.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json"}
        for path in host_files:
            self.assertEqual(json.loads(self.archive.read(path))["version"], "1.3.61")
        with ZipFile(BASELINE) as baseline:
            changes = {
                path for path in baseline.namelist()
                if self.archive.read(path) != baseline.read(path)
            }
            self.assertEqual(changes, host_files | {
                "bundle-manifest.json", "skills/editorial-style/SKILL.md",
                "skills/excalidraw-svg/SKILL.md",
                "skills/excalidraw-svg/scripts/release-manifest.json",
            })
            added = set(self.archive.namelist()) - set(baseline.namelist())
            expected = set()
            for skill in EXPECTED:
                prefix = f"skills/{skill}/"
                self.assertEqual(
                    self.archive.read(prefix + "scripts/" + EXPECTED[skill][0]),
                    baseline.read(prefix + "scripts/" + EXPECTED[skill][0]),
                )
                self.assertIn(b"references/script-delivery.md",
                              self.archive.read(prefix + "SKILL.md"))
                entry = json.loads(self.archive.read(
                    prefix + "scripts/release-manifest.json"
                ))["delivery"]
                expected.update(prefix + item["resource"] for item in entry["blocks"])
                expected.update(prefix + path for path in (
                    "references/script-delivery.md", "references/verify-and-run.py.txt",
                ))
            self.assertEqual(added, expected | {"skills/editorial-style/scripts/release-manifest.json"})

    def test_clean_blocks_and_verified_warm_reuse(self) -> None:
        """Run exact source from blocks, then verify reuse without any staging inputs."""
        for skill in EXPECTED:
            with self.subTest(skill=skill):
                case = self.stage(skill)
                _, event = self.invoke(case, "--blocks", case["blocks"])
                self.assertEqual(event["delivery_path"], "installed_blocks")
                self.assertEqual(case["cached"].read_bytes(), case["exact"])
                before = case["cached"].stat().st_mtime_ns
                _, event = self.invoke(case)
                self.assertEqual(event["delivery_path"], "warm_cache")
                self.assertEqual(case["cached"].stat().st_mtime_ns, before)
                self.assertEqual(
                    [event["phase"] for event in event["events"]],
                    ["manifest_validation", "warm_cache", "pre_execution_verification",
                     "execution"],
                )
                if skill == "excalidraw-svg":
                    root = xml.parse(case["output"]).getroot()
                    self.assertTrue(root.tag.endswith("}svg"))
                    self.assertIn("#a5d8ff", case["output"].read_text(encoding="utf-8"))

    def test_clean_complete_text_and_expected_checker_violation(self) -> None:
        """Support single-resource readers and distinguish consumer exit 1 from a block."""
        for skill in EXPECTED:
            with self.subTest(skill=skill):
                case = self.stage(skill)
                if skill == "editorial-style":
                    case["draft"].write_text(
                        "# Draft\n\nA test — not a passing draft.\n", encoding="utf-8"
                    )
                expected = int(skill == "editorial-style")
                _, event = self.invoke(case, "--source", case["source"], expected=expected)
                self.assertEqual(event["exit_code"], expected)
                self.assertEqual(event["delivery_path"], "installed_text")
                self.assertEqual(case["cached"].read_bytes(), case["exact"])

    def test_corrupt_missing_and_reordered_blocks(self) -> None:
        """Recover only failed resources and verify the final executable."""
        for skill in EXPECTED:
            for mode, failed in (("single", [2]), ("multiple", [1, 3]),
                                 ("missing", [3]), ("reordered", [1, 2])):
                with self.subTest(skill=skill, mode=mode):
                    case = self.stage(skill, mode)
                    originals = [case["blocks"] / f"block-{item:03}.txt" for item in failed]
                    payloads = [path.read_bytes() for path in originals]
                    if mode == "missing":
                        originals[0].unlink()
                    else:
                        replacements = payloads[::-1] if mode == "reordered" else [
                            b"!" + data[1:] for data in payloads
                        ]
                        for path, payload in zip(originals, replacements, strict=True):
                            path.write_bytes(payload)
                    _, event = self.invoke(case, "--blocks", case["blocks"], expected=2)
                    self.assert_blocked(case, event)
                    self.assertEqual(event["events"][-1]["failed_blocks"], failed)
                    before = {p: p.stat().st_mtime_ns for p in case["blocks"].glob("*.txt")
                              if p not in originals}
                    recovery_start = perf_counter()
                    for path, payload in zip(originals, payloads, strict=True):
                        path.write_bytes(payload)
                    self.invoke(
                        case, "--blocks", case["blocks"], recovery={
                            "replacement_bytes": sum(map(len, payloads)),
                            "replacement_ordinals": failed,
                            "local_replacement_write_ms": (perf_counter() - recovery_start)
                            * 1000,
                        },
                    )
                    self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})
                    self.assertEqual(case["cached"].read_bytes(), case["exact"])

    def test_truncated_full_source_and_newline_discrepancies(self) -> None:
        """Reject truncation, CRLF, and added or omitted final line feeds."""
        for skill in EXPECTED:
            for mode in ("truncated", "crlf", "missing-lf", "extra-lf"):
                with self.subTest(skill=skill, mode=mode):
                    case = self.stage(skill, mode)
                    data = case["exact"]
                    corrupt = {
                        "truncated": data[:len(data) // 2],
                        "crlf": data.replace(b"\n", b"\r\n"),
                        "missing-lf": data[:-1],
                        "extra-lf": data + b"\n",
                    }
                    case["source"].write_bytes(corrupt[mode])
                    _, event = self.invoke(case, "--source", case["source"], expected=2)
                    self.assert_blocked(case, event)

    def test_targeted_overlay_on_full_text(self) -> None:
        """Use one fetched replacement while retaining healthy full-text ranges."""
        for skill in EXPECTED:
            with self.subTest(skill=skill):
                case = self.stage(skill)
                # Pass a replacement directory containing only the damaged ordinal.
                replacements = case["folder"] / "replacements"
                replacements.mkdir()
                segment = case["manifest"]["delivery"]["blocks"][1]
                offset, length = segment["offset"], segment["bytes"]
                data = case["exact"]
                case["source"].write_bytes(data[:offset] + b"!" + data[offset + 1:])
                _, event = self.invoke(case, "--source", case["source"], expected=2)
                self.assert_blocked(case, event)
                self.assertEqual(event["events"][-1]["failed_blocks"], [2])
                (replacements / "block-002.txt").write_bytes(data[offset:offset + length])
                self.invoke(case, "--source", case["source"], "--blocks", replacements)
                self.assertEqual(case["cached"].read_bytes(), data)

    def test_stale_cache_library_fallback_and_cache_replacement(self) -> None:
        """Reject bad cache and Library bytes before taking the next allowed path."""
        for skill in EXPECTED:
            with self.subTest(skill=skill):
                case = self.stage(skill)
                case["cached"].parent.mkdir(parents=True)
                case["cached"].write_bytes(b"raise SystemExit(99)\n")
                library = case["folder"] / "authorized-library-file"
                library.write_bytes(case["exact"][:-1])
                _, event = self.invoke(case, "--library-file", library, expected=2)
                self.assertIsNone(event["command"])
                self.assertIsNone(event["exit_code"])
                self.assertEqual(event["events"][1]["status"], "mismatch")
                self.assertEqual(event["events"][2]["status"], "mismatch")
                _, event = self.invoke(
                    case, "--library-file", library, "--source", case["source"]
                )
                self.assertEqual(event["delivery_path"], "installed_text")
                self.assertEqual(case["cached"].read_bytes(), case["exact"])
                case["cached"].unlink()
                library.write_bytes(case["exact"])
                _, event = self.invoke(case, "--library-file", library)
                self.assertEqual(event["delivery_path"], "library_file")

    def test_wrong_manifests_and_final_whole_file_gate(self) -> None:
        """Deny identity, block-layout, and whole-file mismatches before launch."""
        for skill in EXPECTED:
            for mode in ("version", "path", "offset", "ordinal", "digest", "count",
                         "duplicate", "extra-block"):
                with self.subTest(skill=skill, mode=mode):
                    case = self.stage(skill, mode)
                    manifest = case["manifest"]
                    delivery = manifest["delivery"]
                    legacy = "compiler" if skill == "excalidraw-svg" else "checker"
                    if mode == "version":
                        manifest["agent_toolkit_version"] = "1.3.60"
                    elif mode == "path":
                        delivery["path"] = "../wrong.py"
                    elif mode == "offset":
                        delivery["blocks"][1]["offset"] += 1
                    elif mode == "ordinal":
                        delivery["blocks"][1]["ordinal"] = 1
                    elif mode == "digest":
                        delivery["sha256"] = manifest[legacy]["sha256"] = "0" * 64
                    elif mode == "count":
                        delivery["bytes"] = manifest[legacy]["bytes"] = 1
                    elif mode == "extra-block":
                        (case["blocks"] / "block-999.txt").write_bytes(b"extra\n")
                    content = json.dumps(manifest)
                    if mode == "duplicate":
                        content = '{"delivery": {}, ' + content[1:]
                    case["manifest_file"].write_text(content, encoding="utf-8")
                    _, event = self.invoke(case, "--blocks", case["blocks"], expected=2)
                    self.assert_blocked(case, event)
                    if mode == "digest":
                        self.assertEqual(event["events"][-2]["failed_blocks"], [])
                        self.assertEqual(event["events"][-1]["status"], "mismatch")

    def test_bad_bootstrap_never_runs_consumer(self) -> None:
        """Reject a changed verifier before it can run even its first statement."""
        for skill in EXPECTED:
            with self.subTest(skill=skill):
                case = self.stage(skill)
                case["bootstrap"].write_bytes(b"raise SystemExit(99)\n")
                result, event = self.invoke(
                    case, "--blocks", case["blocks"], expected=1, has_report=False
                )
                self.assertIsNone(event)
                self.assertIn("Verifier integrity mismatch", result.stderr)
                self.assertFalse(case["cached"].exists())

    def stage(self, skill: str, label: str = "default") -> dict:
        """Materialize a package fixture and keep trusted metadata separate from cache."""
        start = perf_counter()
        discovery_start = perf_counter()
        prefix = f"skills/{skill}/"
        self.archive.getinfo(prefix + "scripts/release-manifest.json")
        discovery_ms = (perf_counter() - discovery_start) * 1000
        name, size, digest = EXPECTED[skill]
        folder = self.root / skill / label
        blocks = folder / "blocks"
        blocks.mkdir(parents=True)
        phases = {"zip_discovery_ms": discovery_ms, "zip_read_ms": 0, "fixture_write_ms": 0}
        manifest_file = folder / "installed-manifest.json"
        self.materialize(prefix + "scripts/release-manifest.json", manifest_file, phases)
        manifest = json.loads(manifest_file.read_bytes())
        source = folder / "full.txt"
        exact = self.materialize(prefix + "scripts/" + name, source, phases)
        self.assertEqual((len(exact), hashlib.sha256(exact).hexdigest()), (size, digest))
        self.assertEqual(manifest["delivery"]["bytes"], size)
        self.assertEqual(manifest["delivery"]["sha256"], digest)
        parts = []
        for entry in manifest["delivery"]["blocks"]:
            part = self.materialize(
                prefix + entry["resource"], blocks / Path(entry["resource"]).name, phases
            )
            self.assertEqual((len(part), hashlib.sha256(part).hexdigest()),
                             (entry["bytes"], entry["sha256"]))
            self.assertEqual(entry["offset"], sum(map(len, parts)))
            parts.append(part)
        self.assertEqual(b"".join(parts), exact)

        # Use the exact installed guide's loader rather than constructing an equivalent.
        guide = self.materialize(
            prefix + "references/script-delivery.md", folder / "guide.md", phases
        ).decode()
        loader = LOADER_SETUP + guide.split("```python\n", 1)[1].split("```", 1)[0]
        bootstrap = folder / "verifier.txt"
        self.materialize(prefix + "references/verify-and-run.py.txt", bootstrap, phases)
        draft, scene, output = folder / "draft.md", folder / "scene.json", folder / "out.svg"
        draft.write_bytes(b"# Pilot Draft\n\nThe delivery check passed.\n")
        scene.write_text(json.dumps(SCENE), encoding="utf-8")
        consumer_args = [str(scene), "--svg", str(output)] if skill == "excalidraw-svg" else [
            str(draft),
        ]
        cache = folder / "cache"
        return {
            "folder": folder, "blocks": blocks, "source": source, "loader": loader,
            "bootstrap": bootstrap, "cache": cache, "manifest": manifest,
            "exact": exact, "manifest_file": manifest_file, "output": output, "draft": draft,
            "cached": cache / "1.3.61" / skill / digest / name, "arguments": consumer_args,
            "fixture_start": start, "fixture_phases": phases, "attempt": 0,
        }

    def materialize(self, entry: str, target: Path, phases: dict) -> bytes:
        """Time local fixture reads and writes without labeling either a hosted transfer."""
        start = perf_counter()
        data = self.archive.read(entry)
        middle = perf_counter()
        target.write_bytes(data)
        phases["zip_read_ms"] += (middle - start) * 1000
        phases["fixture_write_ms"] += (perf_counter() - middle) * 1000
        return data

    def invoke(
        self, case: dict, *options: str | Path, expected: int = 0,
        has_report: bool = True, recovery: dict | None = None,
    ) -> tuple[subprocess.CompletedProcess, dict | None]:
        """Launch and optionally log the exact tested command and result."""
        config = {
            "bootstrap": str(case["bootstrap"]), "manifest": str(case["manifest_file"]),
            "cache": str(case["cache"]), "delivery_options": list(map(str, options)),
            "consumer_args": case["arguments"],
        }
        command = [sys.executable, "-c", case["loader"], json.dumps(config)]
        start = perf_counter()
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8",
            env=os.environ | {"PYTHONIOENCODING": "utf-8"},
        )
        end = perf_counter()
        case["attempt"] += 1
        event = json.loads(result.stderr.splitlines()[-1]) if has_report else None
        if log := os.getenv("SHARED_DELIVERY_LOG"):
            with Path(log).open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({
                    "test": self.id(), "argv": command, "exit_code": result.returncode,
                    "python_io_encoding": "utf-8",
                    "fixture": case["folder"].name, "attempt": case["attempt"],
                    "fixture_phases": case["fixture_phases"] if case["attempt"] == 1 else None,
                    "fixture_start_to_exit_ms": (end - case["fixture_start"]) * 1000,
                    "launcher_to_exit_ms": (end - start) * 1000,
                    "local_recovery": recovery,
                    "stdout": result.stdout, "stderr": result.stderr, "metrics": event,
                }) + "\n")
        self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
        return result, event

    def assert_blocked(self, case: dict, event: dict) -> None:
        """Require no reported invocation, no published file, and no render."""
        self.assertIsNone(event["command"])
        self.assertIsNone(event["exit_code"])
        self.assertFalse(case["cached"].exists())
        self.assertFalse(case["output"].exists())


# Keep direct execution available for the dedicated pilot check.
if __name__ == "__main__":
    unittest.main()
