# ---------------------------------------------------------------------------
# Description   : Verify the SVG-only Agent Toolkit engineering candidate
# Context       : Agent Toolkit Excalidraw consolidation, Task 05J
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-11
# Revision History:
#   2026-12-11 - Initial version
# ---------------------------------------------------------------------------

# Reuse the local delivery fixtures without changing their historical release gates.
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest.mock import patch
from zipfile import ZipFile

# Exercise the installed loader and actual Word artifacts through the existing adapters.
import test_independent_loader as loader_tests
import test_recap_delivery_set as delivery_set

# Check identities independently of the builder and of archive-provided metadata.
RELEASE = "1.3.67"
RETIRED_PREFIXES = ("skills/excalidraw-lite/", "skills/excalidraw-full/")
HOST_MANIFESTS = {"manifest.json", ".codex-plugin/plugin.json", ".claude-plugin/plugin.json"}
SKILLS = {
    "coding-guidelines", "excalidraw-svg", "diagram-design", "recap", "editorial-style",
    "google-workspace-design", "writing-clearly-and-concisely", "avoid-ai-writing",
    "mermaid-diagrams", "technical-documentation",
}
BASELINE = os.environ.get("TASK05J_BASELINE")
CANDIDATE = os.environ.get("TASK05J_CANDIDATE")
EVIDENCE = os.environ.get("TASK05J_EVIDENCE")
RECAP = delivery_set.recap
DELIVERY = RECAP.delivery


# Verify the candidate is an exact subset with an explicit, narrow overlay.
@unittest.skipUnless(BASELINE and CANDIDATE, "Set Task 05J package paths")
class CandidateArchiveTests(unittest.TestCase):
    """Check all manifests, entry paths, hashes, and retained resources."""

    def test_inventory_and_resource_scope(self) -> None:
        """Compare member contents and provenance against the verified baseline."""
        with ZipFile(BASELINE) as before, ZipFile(CANDIDATE) as after:
            self.assertIsNone(before.testzip())
            self.assertIsNone(after.testzip())
            old, new = set(before.namelist()), set(after.namelist())
            self.assertEqual(len(new), len(after.namelist()))
            self.assertEqual(len({name.casefold() for name in new}), len(new))
            self.assertEqual(old - new, {name for name in old if name.startswith(RETIRED_PREFIXES)})
            self.assertFalse(new - old)
            for name in new:
                # Require canonical relative file paths on every host.
                path = PurePosixPath(name)
                self.assertEqual(name, path.as_posix())
                self.assertFalse(path.is_absolute() or any(token in name for token in ("\\", ":", "\x00")))
                self.assertNotIn("..", path.parts)
                if name.startswith("skills/"):
                    self.assertIn(path.parts[1], SKILLS)
                    self.assertLessEqual(len(path.parts), 5)

            # Check file indexes, peer discovery, icons, and package-specific exceptions.
            bundle = json.loads(after.read("bundle-manifest.json"))
            self.assertEqual(bundle["version"], RELEASE)
            self.assertEqual({row["Name"] for row in bundle["skills"]}, SKILLS)
            self.assertEqual(len(bundle["skills"]), len(SKILLS))
            indexed = {row["path"]: row["sha256"] for row in bundle["files"]}
            self.assertEqual(len(indexed), len(bundle["files"]))
            self.assertEqual(set(indexed), {name for name in new if name.startswith("skills/")})
            self.assertEqual({f"skills/{name}/SKILL.md" for name in SKILLS},
                             {name for name in indexed if len(PurePosixPath(name).parts) == 3
                              and name.endswith("/SKILL.md")})
            for name, digest in indexed.items():
                self.assertEqual(hashlib.sha256(after.read(name)).hexdigest(), digest, name)
            for name in HOST_MANIFESTS:
                host = json.loads(after.read(name))
                self.assertEqual(host["version"], RELEASE)
                if name == "manifest.json":
                    self.assertEqual(host["agentSkills"], [
                        {"folder": f'./skills/{item["Name"]}'} for item in bundle["skills"]
                    ])
                    self.assertTrue(set(host["icons"].values()) <= new)
                elif name == ".codex-plugin/plugin.json":
                    self.assertEqual(host["skills"], "./skills/")
                    self.assertEqual(host["interface"]["category"], "Productivity")
                    self.assertEqual(host["interface"]["capabilities"], [])
                    for icon in ("logo", "composerIcon"):
                        self.assertIn(host["interface"][icon].removeprefix("./"), new)
                else:
                    self.assertNotIn("skills", host)

            # Compare retained bytes to the baseline, including notices and source blocks.
            expected_changes = HOST_MANIFESTS | {"bundle-manifest.json"}
            expected_changes |= {f"skills/{name}/SKILL.md" for name in (
                "excalidraw-svg", "diagram-design", "recap", "editorial-style",
            )}
            expected_changes |= {f"skills/{skill}/{path}" for skill in DELIVERY.SCRIPTS
                                 for path in (DELIVERY.GUIDE, DELIVERY.TRUST,
                                              "references/script-delivery.md", "scripts/release-manifest.json")}
            self.assertEqual({name for name in new if before.read(name) != after.read(name)}, expected_changes)
            retired = {before.read(name) for name in old - new}
            for name in new:
                self.assertNotIn(after.read(name), retired, name)


# Exercise actual candidate launches and both existing Word delivery modes.
class CandidateDeliveryTests(delivery_set.RecapDeliverySetTests):
    """Run local fixture contracts, without simulating a hosted agent choice."""

    def setUp(self) -> None:
        """Direct the unchanged Task 05E-4 fixture adapter to Task 05J inputs."""
        if not all((BASELINE, CANDIDATE, EVIDENCE)):
            self.skipTest("Set Task 05J package and evidence paths")
        with patch.dict(os.environ, TASK05E4_BASELINE=BASELINE, TASK05E4_CANDIDATE=CANDIDATE,
                        TASK05E4_EVIDENCE=EVIDENCE):
            super().setUp()

    def launch(self, skill, args, archive=None, installed=None) -> dict:
        """Invoke and log the current release with freshly read candidate trust."""
        with patch.object(delivery_set, "RELEASE", RELEASE):
            return super().launch(skill, args, archive, installed)

    def test_packaged_policy(self) -> None:
        """Require one Excalidraw route and preserve all existing Word modes."""
        super().test_packaged_policy()
        for name in ("recap", "editorial-style", "diagram-design", "excalidraw-svg"):
            guidance = self.new.read(f"skills/{name}/SKILL.md").decode().casefold()
            for retired in ("excalidraw-lite", "excalidraw-full", "lite-compatible", "full skill"):
                self.assertNotIn(retired, guidance)
            self.assertIn("renderer", guidance)
        recap = self.new.read("skills/recap/SKILL.md").decode().replace("\r\n", "\n")
        self.assertIn("Use `excalidraw-svg`, the only Excalidraw renderer", recap)
        self.assertIn("Do not\npublish an incomplete Word document or switch to another renderer", recap)

    def test_release_scope_and_cache_migration(self) -> None:
        """Require fresh records and reject tampering before either process runs."""
        old, new = (loader_tests.IndependentLoaderTests.read_payloads(package) for package in (self.old, self.new))
        manifests = set(DELIVERY.MANIFESTS.values())
        self.assertEqual(set(old), set(new))
        self.assertEqual({name for name in new if old[name] != new[name]}, manifests)
        prior = self.root / "agent-toolkit-1.3.66-delivery-cache.zip"
        current = self.root / "agent-toolkit-1.3.67-delivery-cache.zip"
        RECAP.write_zip(prior, old)
        RECAP.write_zip(current, new)
        prior_identity = RECAP.identity(prior.read_bytes())
        old_trust, new_trust = (package.read(DELIVERY.PREFIX + DELIVERY.TRUST)
                                for package in (self.old, self.new))
        for invalid in (old_trust, new_trust + b" "):
            with self.assertRaisesRegex(ValueError, "trust"), patch("builtins.compile") as compiler:
                self.boot["load_host"](invalid, RELEASE, self.runtime, current)
            compiler.assert_not_called()

        # Confirm stale manifests block both consumers before testing fresh cache inputs.
        for skill in DELIVERY.SCRIPTS:
            result = self.launch(skill, ["--help"], prior)
            self.assertEqual(result["exit"], 2, result)
            self.assertIsNone(result["events"][-1]["command"])

        # Reject altered authenticatable bytes on a cold root with no valid fallback.
        good_root = self.runtime
        for index, member in enumerate((DELIVERY.HOST, DELIVERY.VERIFIER,
                                        *DELIVERY.SCRIPTS.values(), *sorted(manifests))):
            with self.subTest(member=member):
                self.runtime = Path(self.enterContext(tempfile.TemporaryDirectory(dir=good_root.parent)))
                corrupt = self.root / f"tampered-{index}.zip"
                RECAP.write_zip(corrupt, new | {member: b"!" + new[member][1:]})
                targets = [skill for skill in DELIVERY.SCRIPTS if member in (
                    DELIVERY.HOST, DELIVERY.VERIFIER, DELIVERY.SCRIPTS[skill], DELIVERY.MANIFESTS[skill],
                )]
                if member == DELIVERY.HOST:
                    with self.assertRaises(ValueError), patch("builtins.compile") as compiler:
                        self.boot["load_host"](new_trust, RELEASE, self.runtime, corrupt)
                    compiler.assert_not_called()
                else:
                    for skill in targets:
                        result = self.launch(skill, ["--help"], corrupt)
                        self.assertEqual(result["exit"], 2, result)
                        self.assertIsNone(result["events"][-1]["command"])
        # Verify a cold current-release cache separately from migration and warm reuse.
        self.runtime = Path(self.enterContext(tempfile.TemporaryDirectory(dir=good_root.parent)))
        draft = self.root / "migration.md"
        draft.write_text("# Migration\n\nThe checker runs after authentication.\n", encoding="utf-8")
        commands = (("excalidraw-svg", ["--help"]), ("editorial-style", [str(draft)]))
        for skill, args in commands:
            result = self.launch(skill, args, current)
            self.assertEqual(result["exit"], 0, result)
        self.runtime = good_root

        # Stage only required fresh manifests and reuse unchanged prior executables.
        installed = self.root / "installed"
        RECAP.stage_members(installed, {name: new[name] for name in manifests})
        for skill, args in commands:
            result = self.launch(skill, args, prior, installed)
            self.assertEqual(result["exit"], 0, result)
            selection = DELIVERY.FlattenedDeliveryTests.selection(result)
            self.assertIn((DELIVERY.SCRIPTS[skill], "library", "verified"), selection)
            self.assertIn((DELIVERY.MANIFESTS[skill], "installed", "verified"), selection)
            warm = self.launch(skill, args)
            self.assertEqual(warm["exit"], 0, warm)
        self.assertEqual(RECAP.identity(prior.read_bytes()), prior_identity)

    def test_unavailable_renderer(self) -> None:
        """Preserve the scene and create no publication output if Chromium is absent."""
        scene, _, _ = RECAP.fixture(self.root)
        original = scene.read_bytes()
        target = self.root / "must-not-exist.png"
        installed = self.root / "installed"
        RECAP.stage_members(installed, loader_tests.IndependentLoaderTests.read_payloads(self.new))
        result = self.launch("excalidraw-svg", [
            str(scene), "--backend", "chromium", "--browser", str(self.root / "missing-browser.exe"),
            "--png", str(target), "--flatten-png",
        ], installed=installed)
        self.assertNotEqual(result["exit"], 0)
        self.assertFalse(target.exists())
        self.assertEqual(scene.read_bytes(), original)
