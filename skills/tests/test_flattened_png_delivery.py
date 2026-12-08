# ---------------------------------------------------------------------------
# Description   : Validate packaged publication rendering and release migration
# Context       : Agent Toolkit shared script delivery pilot, Task 05
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Cover two-consumer migration and candidate inventory
# ---------------------------------------------------------------------------

# Exercise the installed loader, authenticated helper, and unchanged verifier.
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from test_excalidraw_svg_flatten import BROWSER, digest, fixture, inventory, rgba
from test_excalidraw_svg_images import recover_scene
import test_independent_loader
from test_independent_loader import GUIDE, HOST, MANIFESTS, PREFIX, SCRIPTS, TRUST, VERIFIER

# Keep the release-specific fixture selection out of historical regressions.
RELEASE = "1.3.64"
CANDIDATE = os.environ.get("FLATTEN_CANDIDATE")
BASELINE = os.environ.get("FLATTEN_BASELINE")
COMPILER = SCRIPTS["excalidraw-svg"]
CHECKER = SCRIPTS["editorial-style"]
CONFIGS = {"manifest.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}


@unittest.skipUnless(CANDIDATE and BASELINE, "Set FLATTEN_CANDIDATE and FLATTEN_BASELINE")
class FlattenedDeliveryTests(unittest.TestCase):
    """Verify release-specific changes without weakening authentication."""

    def setUp(self):
        self.before = ZipFile(BASELINE)
        self.after = ZipFile(CANDIDATE)
        self.addCleanup(self.before.close)
        self.addCleanup(self.after.close)
        self.old = test_independent_loader.IndependentLoaderTests.read_payloads(self.before)
        self.current = test_independent_loader.IndependentLoaderTests.read_payloads(self.after)
        self.raw = self.after.read(PREFIX + TRUST)
        self.loader = self.extract_loader(self.after)
        self.boot = {}
        exec(compile(self.loader, "installed-1.3.64-loader", "exec"), self.boot)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.scene, _, _ = fixture(self.root)
        self.draft = self.root / "draft.md"
        self.draft.write_bytes(b"# Publication review\n\nThe sample is synthetic.\n")
        self.logs = []

    def tearDown(self):
        if directory := os.getenv("FLATTEN_EVIDENCE"):
            output = Path(directory) / f"{self._testMethodName}.json"
            output.write_text(json.dumps(self.logs, indent=2) + "\n", encoding="utf-8")

    @staticmethod
    def extract_loader(archive):
        return archive.read(PREFIX + GUIDE).split(b"```python\n", 1)[1].split(b"```", 1)[0]

    def test_overlay_inventory_and_unchanged_resources(self):
        """Check exact new bytes, release pins, and unaffected Full and Lite resources."""
        self.assertIsNone(self.after.testzip())
        old_names, new_names = set(self.before.namelist()), set(self.after.namelist())
        self.assertEqual(len(new_names), len(self.after.namelist()))
        bundle = json.loads(self.after.read("bundle-manifest.json"))
        self.assertEqual(bundle["version"], RELEASE)
        self.assertEqual(len(bundle["skills"]), 12)
        self.assertEqual(bundle["flattened_png_candidate"]["base_sha256"],
                         digest(Path(BASELINE).read_bytes()))
        for item in bundle["files"]:
            self.assertEqual(digest(self.after.read(item["path"])), item["sha256"])
        for path in CONFIGS:
            self.assertEqual(json.loads(self.after.read(path))["version"], RELEASE)

        # Ensure the accepted verifier, checker, Full, Lite, and recap are byte-exact.
        exempt = CONFIGS | {"bundle-manifest.json", PREFIX + "SKILL.md",
                            PREFIX + "scripts/render_scene.py"}
        for skill in SCRIPTS:
            prefix = f"skills/{skill}/"
            exempt.update(prefix + path for path in (
                GUIDE, TRUST, "references/script-delivery.md",
                "references/manifest-host.py.txt", "scripts/release-manifest.json",
            ))
            for path in (GUIDE, TRUST):
                self.assertEqual(self.after.read(prefix + path), self.after.read(PREFIX + path))
        blocks = {name for name in old_names | new_names
                  if name.startswith(PREFIX + "scripts/delivery/")}
        self.assertEqual(old_names - exempt - blocks, new_names - exempt - blocks)
        for name in sorted(old_names - exempt - blocks):
            self.assertEqual(self.before.read(name), self.after.read(name), name)
        self.assertEqual(self.old[VERIFIER], self.current[VERIFIER])
        self.assertEqual(self.old[CHECKER], self.current[CHECKER])
        self.assertNotEqual(self.old[COMPILER], self.current[COMPILER])
        self.assertEqual(self.current[HOST], self.old[HOST].replace(
            b'("1.4.0", "render_scene.py")', b'("1.5.0", "render_scene.py")', 1,
        ))
        expected_loader = self.extract_loader(self.before).replace(
            b'RELEASE = "1.3.63"', b'RELEASE = "1.3.64"', 1,
        ).replace(digest(self.before.read(PREFIX + TRUST)).encode(), digest(self.raw).encode())
        self.assertEqual(self.loader, expected_loader)
        checker_manifest = json.loads(self.old[MANIFESTS["editorial-style"]])
        checker_manifest["agent_toolkit_version"] = RELEASE
        self.assertEqual(json.loads(self.current[MANIFESTS["editorial-style"]]), checker_manifest)
        manifest = json.loads(self.current[MANIFESTS["excalidraw-svg"]])
        self.assertEqual(manifest["skill_version"], "1.5.0")
        self.assertEqual(manifest["delivery"]["sha256"], digest(self.current[COMPILER]))
        self.assertEqual(manifest["compiler"]["sha256"], digest(self.current[COMPILER]))
        self.assertEqual(
            b"".join(self.after.read(PREFIX + row["resource"])
                     for row in manifest["delivery"]["blocks"]),
            self.current[COMPILER],
        )

    def test_stale_compiler_blocks_migration_and_current_blocks_restore_it(self):
        """Authenticate reused bytes, reject the old compiler, and rebuild the new cache."""
        prior_cache = self.write_zip("prior-163", self.old)
        root = self.root / "migration"
        installed = self.write_installed({
            name: self.current[name] for name in (HOST, *MANIFESTS.values())
        })
        with self.assertRaises(ValueError):
            self.boot["load_host"](self.before.read(PREFIX + TRUST), RELEASE, root, prior_cache)
        with self.assertRaises(ValueError):
            self.boot["load_host"](self.raw, RELEASE, root, prior_cache)

        # Authenticate current manifests, then run the real checker via prior exact bytes.
        checked = self.launch(
            "editorial-style", [str(self.draft)], root, prior_cache, installed,
        )
        self.assertEqual(checked["exit"], 0, checked)
        selected = self.selection(checked)
        self.assertIn((CHECKER, "library", "verified"), selected)
        self.assertIn((VERIFIER, "library", "verified"), selected)
        for member in MANIFESTS.values():
            self.assertNotIn((member, "library", "verified"), selected)
        target = self.root / "migrated.png"
        args = self.compiler_args(target, "cairosvg", "--flatten-png")
        refused = self.launch("excalidraw-svg", args, root, prior_cache, installed)
        self.assertEqual(refused["exit"], 2, refused)
        self.assertIsNone(refused["events"][-1]["command"])
        self.assertNotIn((COMPILER, "library", "verified"), self.selection(refused))
        self.assertFalse(target.exists())

        # Reject a same-size corrupted indexed block before running the real fallback.
        blocks = self.root / "blocks"
        blocks.mkdir()
        manifest = json.loads(self.current[MANIFESTS["excalidraw-svg"]])
        for row in manifest["delivery"]["blocks"]:
            path = row["resource"]
            (blocks / Path(path).name).write_bytes(self.after.read(PREFIX + path))
        block = blocks / "block-002.txt"
        exact = block.read_bytes()
        block.write_bytes(bytes([exact[0] ^ 1]) + exact[1:])
        refused = self.launch("excalidraw-svg", args, root, prior_cache, installed, blocks)
        self.assertEqual(refused["exit"], 2, refused)
        self.assertIsNone(refused["events"][-1]["command"])
        self.assertFalse(target.exists())
        block.write_bytes(exact)
        recovered = self.launch("excalidraw-svg", args, root, prior_cache, installed, blocks)
        self.assertEqual(recovered["exit"], 0, recovered)
        self.assertEqual(recovered["events"][-1]["delivery_path"], "installed_blocks")
        inventory(target.read_bytes())

        # Create a distinct six-member archive and authenticate it in a fresh root.
        host = self.boot["load_host"](self.raw, RELEASE, root)
        values, _ = host["collect"](self.raw, RELEASE, root)
        self.assertEqual(values, self.current)
        cache = self.root / f"agent-toolkit-{RELEASE}-delivery-cache.zip"
        host["create_cache"](self.raw, RELEASE, values, cache)
        with ZipFile(cache) as archive:
            self.assertEqual(set(archive.namelist()), set(self.current))
            self.assertTrue(all(archive.read(name) == data for name, data in self.current.items()))
        repeat = self.root / "from-new-cache.png"
        result = self.launch(
            "excalidraw-svg", self.compiler_args(repeat, "cairosvg", "--flatten-png"),
            self.root / "fresh", cache,
        )
        self.assertEqual(result["exit"], 0, result)
        self.assertEqual(repeat.read_bytes(), target.read_bytes())

    def test_corrupt_current_archive_and_warm_recovery(self):
        """Reject equal-length corruption and verify cold/warm rendering on each backend."""
        corrupt = self.current | {COMPILER: b"!" + self.current[COMPILER][1:]}
        archive = self.write_zip("corrupt-current", corrupt)
        target = self.root / "blocked.png"
        result = self.launch(
            "excalidraw-svg", self.compiler_args(target, "cairosvg", "--flatten-png"),
            self.root / "corrupt", archive,
        )
        self.assertEqual(result["exit"], 2, result)
        self.assertIn((COMPILER, "library", "mismatch"), self.selection(result))
        self.assertIsNone(result["events"][-1]["command"])
        self.assertFalse(target.exists())

        # Use new clean Library bytes once; warm outputs need no archive argument.
        current = self.write_zip("current", self.current)
        for backend in ("cairosvg", "chromium") if BROWSER else ("cairosvg",):
            with self.subTest(backend=backend):
                root = self.root / backend
                editable, flat, warm = (self.root / f"{backend}-{mode}.png"
                                        for mode in ("editable", "flat", "warm"))
                for target, mode, available in (
                    (editable, "--embed-scene", current),
                    (flat, "--flatten-png", None),
                    (warm, "--flatten-png", None),
                ):
                    result = self.launch(
                        "excalidraw-svg", self.compiler_args(target, backend, mode),
                        root, available,
                    )
                    self.assertEqual(result["exit"], 0, result)
                    self.assertIn(f"PNG backend: {backend}", result["stdout"])
                    path = "library_file" if available else "warm_cache"
                    self.assertEqual(result["events"][-1]["delivery_path"], path)
                self.assertEqual(flat.read_bytes(), warm.read_bytes())
                self.assertEqual(recover_scene(editable.read_bytes()), self.scene.read_bytes())
                self.assertEqual(rgba(editable.read_bytes()).tobytes(),
                                 rgba(flat.read_bytes()).tobytes())
                self.assertEqual({kind for kind, _ in inventory(flat.read_bytes())},
                                 {b"IHDR", b"IDAT", b"IEND"})

    def compiler_args(self, png, backend, mode):
        return (
            [str(self.scene), "--png", str(png), "--backend", backend, "--frame", "frame",
             "--scale", "1", "--transparent", mode]
            + (["--browser", BROWSER] if backend == "chromium" else [])
        )

    def write_zip(self, name, values):
        path = self.root / f"{name}.zip"
        with ZipFile(path, "w") as archive:
            for member, data in values.items():
                archive.writestr(member, data)
        return path

    def write_installed(self, values):
        root = self.root / "installed"
        for member, data in values.items():
            path = root / member
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        return root

    @staticmethod
    def selection(record):
        return {(row.get("member"), row["path"], row["status"])
                for item in record["events"] if item.get("phase") == "host_selection"
                for row in item["events"]}

    def launch(self, skill, args, root, archive=None, installed=None, blocks=None):
        """Retain the genuine consumer command, stdout, and authentication events."""
        stdout, stderr = io.StringIO(), io.StringIO()
        run = subprocess.run

        # Redirect the child output as well as in-process gate diagnostics.
        def capture(command, **kwargs):
            result = run(command, capture_output=True, encoding="utf-8", **kwargs)
            stdout.write(result.stdout)
            stderr.write(result.stderr)
            return result

        with (
            contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr),
            patch("subprocess.run", side_effect=capture),
        ):
            try:
                host = self.boot["load_host"](self.raw, RELEASE, root, archive, installed)
                code = host["launch"](
                    self.raw, RELEASE, skill, root, args, archive, installed, blocks=blocks,
                )
            except ValueError as error:
                code = 2
                print(json.dumps({"phase": "host_refusal", "command": None,
                                  "error": str(error)}), file=stderr)
        record = {"skill": skill, "args": args, "exit": code, "stdout": stdout.getvalue(),
                  "events": [json.loads(line) for line in stderr.getvalue().splitlines()
                             if line.startswith("{")]}
        self.logs.append(record)
        return record


if __name__ == "__main__":
    unittest.main()
