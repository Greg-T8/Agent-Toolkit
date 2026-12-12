# ---------------------------------------------------------------------------
# Description   : Verify the Agent Toolkit rights-remediation candidate
# Context       : Agent Toolkit redistribution remediation, Task 05R
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-12
# Revision History:
#   2026-12-12 - Initial version
# ---------------------------------------------------------------------------

# Check identities independently of the builder and archive-provided metadata.
import json
import os
import re
import struct
import tempfile
import unittest
import zlib
from pathlib import Path, PurePosixPath
from unittest.mock import patch
from zipfile import ZipFile

# Exercise the installed loader and actual Word artifacts through the existing adapters.
import test_independent_loader as loader_tests
import test_recap_delivery_set as delivery_set
import test_svg_retirement_candidate as retirement

# Pin the release under test, its baseline, and the reviewed plan.
RELEASE = "1.3.68"
BASELINE = os.environ.get("TASK05R_BASELINE")
CANDIDATE = os.environ.get("TASK05R_CANDIDATE")
EVIDENCE = os.environ.get("TASK05R_EVIDENCE")
PRIOR = os.environ.get("TASK05R_PRIOR")
REPO = Path(__file__).resolve().parents[2]
PLAN = json.loads(
    (REPO / "skills/bundles/agent-toolkit/rights-overlay.json").read_text(encoding="utf-8")
)
NOTICES = {
    "LICENSE.txt": "LICENSE",
    "LICENSE-SCOPE.md": "LICENSE-SCOPE.md",
    "THIRD-PARTY-NOTICES.md": "skills/bundles/agent-toolkit/THIRD-PARTY-NOTICES.md",
}
ICONS = {
    "assets/icon.png": ("agent-toolkit.png", 512),
    "color.png": ("color.png", 192),
    "outline.png": ("outline.png", 32),
}
RECAP = delivery_set.recap
DELIVERY = RECAP.delivery
CODE_SUFFIXES = (".py", ".js", ".sh", ".ps1", ".cjs", ".mjs", ".py.txt")


# Verify the exact overlay, release binding, notices, and icons.
@unittest.skipUnless(BASELINE and CANDIDATE, "Set Task 05R package paths")
class CandidateArchiveTests(unittest.TestCase):
    """Check entries, manifests, hashes, notices, and icon files."""

    def setUp(self) -> None:
        """Open both packages and require valid CRCs."""
        self.old = self.enterContext(ZipFile(BASELINE))
        self.new = self.enterContext(ZipFile(CANDIDATE))
        self.assertIsNone(self.old.testzip())
        self.assertIsNone(self.new.testzip())

    def test_inventory_and_change_scope(self) -> None:
        """Allow only the overlay, icons, and release-bound records to change."""
        old, new = set(self.old.namelist()), set(self.new.namelist())
        self.assertEqual(len(new), len(self.new.namelist()))
        self.assertEqual(len({name.casefold() for name in new}), len(new))
        self.assertEqual(old - new, set(PLAN["remove"]))
        self.assertEqual(len(old - new), 40)
        self.assertEqual(new - old, set(NOTICES))
        for name in new:
            # Require canonical relative file paths on every host.
            path = PurePosixPath(name)
            self.assertEqual(name, path.as_posix())
            self.assertFalse(path.is_absolute() or any(
                token in name for token in ("\\", ":", "\x00")))
            self.assertNotIn("..", path.parts)
            self.assertFalse(name.startswith(retirement.RETIRED_PREFIXES))
            if name.startswith("skills/"):
                self.assertIn(path.parts[1], retirement.SKILLS)
                self.assertLessEqual(len(path.parts), 5)

        # Compare every retained member, including all code, with the baseline.
        expected = retirement.HOST_MANIFESTS | set(ICONS) | {"bundle-manifest.json"}
        expected |= {f"skills/{skill}/{path}" for skill in DELIVERY.SCRIPTS
                     for path in (DELIVERY.GUIDE, DELIVERY.TRUST,
                                  "references/script-delivery.md",
                                  "scripts/release-manifest.json")}
        changed = {name for name in old & new
                   if self.old.read(name) != self.new.read(name)}
        self.assertEqual(changed, expected)
        for name in new - changed - set(NOTICES):
            # Unchanged members include every executable and delivery block.
            self.assertEqual(self.old.read(name), self.new.read(name), name)
        self.assertFalse({name for name in changed if name.endswith(CODE_SUFFIXES)})

    def test_manifests_index_and_notices(self) -> None:
        """Check host manifests, the skill index, and the notice index."""
        names = set(self.new.namelist())
        bundle = json.loads(self.new.read("bundle-manifest.json"))
        self.assertEqual(bundle["version"], RELEASE)
        self.assertEqual({row["Name"] for row in bundle["skills"]}, retirement.SKILLS)
        self.assertEqual(len(bundle["skills"]), 10)
        indexed = {row["path"]: row["sha256"] for row in bundle["files"]}
        self.assertEqual(len(indexed), len(bundle["files"]))
        self.assertEqual(set(indexed), {name for name in names if name.startswith("skills/")})
        for name, digest in indexed.items():
            self.assertEqual(RECAP.identity(self.new.read(name))["sha256"], digest, name)
        self.assertEqual([row["path"] for row in bundle["notices"]], list(NOTICES))
        for row in bundle["notices"]:
            # Root notices ship, match their index rows, and match tracked sources.
            data = self.new.read(row["path"])
            self.assertEqual({**RECAP.identity(data), "path": row["path"]}, row)
            self.assertEqual(data, (REPO / NOTICES[row["path"]]).read_bytes())
            for target in re.findall(r"\]\(([^)#\s]+)", data.decode("utf-8")):
                # Relative links in a shipped notice must resolve in the package.
                if not re.match(r"[a-z]+:", target):
                    self.assertIn(PurePosixPath(target).as_posix(), names, row["path"])
        provenance = bundle["rights_candidate"]
        self.assertEqual(provenance["base_sha256"], PLAN["base"]["sha256"])
        self.assertEqual(provenance["base_version"], "1.3.67")
        old_bundle = json.loads(self.old.read("bundle-manifest.json"))
        for key, value in old_bundle.items():
            # Earlier provenance records carry over unchanged.
            if key not in ("version", "files"):
                self.assertEqual(bundle[key], value, key)

        # Check each host's version, discovery, and icon references.
        for name in retirement.HOST_MANIFESTS:
            host = json.loads(self.new.read(name))
            self.assertEqual(host["version"], RELEASE)
            old_host = json.loads(self.old.read(name))
            self.assertEqual(host | {"version": "1.3.67"}, old_host)
            if name == "manifest.json":
                self.assertEqual(host["agentSkills"], [
                    {"folder": f'./skills/{item["Name"]}'} for item in bundle["skills"]
                ])
                self.assertEqual(host["icons"], {"outline": "outline.png", "color": "color.png"})
            elif name == ".codex-plugin/plugin.json":
                self.assertEqual(host["skills"], "./skills/")
                self.assertEqual(host["interface"]["logo"], "./assets/icon.png")
                self.assertEqual(host["interface"]["composerIcon"], "./assets/icon.png")
            else:
                self.assertNotIn("skills", host)

        # Each community skill keeps a license file, and indexed paths resolve.
        notices = self.new.read("THIRD-PARTY-NOTICES.md").decode("utf-8")
        for skill in PLAN["community_skills"]:
            self.assertTrue(any(
                name.startswith(f"skills/{skill}/") and "LICENSE" in name for name in names
            ), skill)
            self.assertIn(f"skills/{skill}/", notices)

    def test_icons(self) -> None:
        """Require valid, generated PNGs at host sizes with the right alpha."""
        old_icons = {self.old.read(name) for name in ICONS}
        for member, (source, size) in ICONS.items():
            with self.subTest(icon=member):
                data = self.new.read(member)
                self.assertEqual(
                    data, (REPO / "skills/bundles/agent-toolkit" / source).read_bytes())
                self.assertNotIn(data, old_icons)
                rows = decode_png(data, size)
                alpha = [pixel[3] for row in rows for pixel in row]
                if member == "assets/icon.png":
                    self.assertEqual(set(alpha), {255})
                elif member == "color.png":
                    self.assertEqual(rows[0][0][3], 0)
                    self.assertEqual(rows[size // 2][size // 2][3], 255)
                else:
                    self.assertEqual({pixel[:3] for row in rows for pixel in row
                                      if pixel[3]}, {(255, 255, 255)})
                    self.assertEqual(rows[0][0][3], 0)
                    self.assertGreater(alpha.count(255), 100)


# Exercise actual candidate launches, cache migration, and both Word modes.
class CandidateDeliveryTests(retirement.CandidateDeliveryTests):
    """Run the Task 05J delivery contracts against the 1.3.68 candidate."""

    def setUp(self) -> None:
        """Direct the unchanged Task 05E-4 fixture adapter to Task 05R inputs."""
        if not all((BASELINE, CANDIDATE, EVIDENCE, PRIOR)):
            self.skipTest("Set Task 05R package, prior, and evidence paths")
        with patch.dict(os.environ, TASK05E4_BASELINE=BASELINE,
                        TASK05E4_CANDIDATE=CANDIDATE, TASK05E4_EVIDENCE=EVIDENCE):
            delivery_set.RecapDeliverySetTests.setUp(self)

    def launch(self, skill, args, archive=None, installed=None) -> dict:
        """Invoke and log the current release with freshly read candidate trust."""
        with patch.object(delivery_set, "RELEASE", RELEASE):
            return delivery_set.RecapDeliverySetTests.launch(
                self, skill, args, archive, installed)

    def test_release_scope_and_cache_migration(self) -> None:
        """Migrate from 1.3.66 and 1.3.67 caches; reject stale and tampered input."""
        read = loader_tests.IndependentLoaderTests.read_payloads
        with ZipFile(PRIOR) as accepted:
            payloads = {"1.3.66": read(accepted), "1.3.67": read(self.old)}
        new = read(self.new)
        manifests = set(DELIVERY.MANIFESTS.values())
        caches = {}
        for version, old in payloads.items():
            # Only the release-bound manifests may differ from either prior cache.
            self.assertEqual(set(old), set(new))
            self.assertEqual({name for name in new if old[name] != new[name]}, manifests)
            caches[version] = self.root / f"agent-toolkit-{version}-delivery-cache.zip"
            RECAP.write_zip(caches[version], old)
        current = self.root / f"agent-toolkit-{RELEASE}-delivery-cache.zip"
        RECAP.write_zip(current, new)
        identities = {version: RECAP.identity(path.read_bytes())
                      for version, path in caches.items()}

        # Reject stale or altered trust records before compiling the helper.
        old_trust = self.old.read(DELIVERY.PREFIX + DELIVERY.TRUST)
        new_trust = self.new.read(DELIVERY.PREFIX + DELIVERY.TRUST)
        for invalid in (old_trust, new_trust + b" "):
            with self.assertRaisesRegex(ValueError, "trust"), \
                    patch("builtins.compile") as compiler:
                self.boot["load_host"](invalid, RELEASE, self.runtime, current)
            compiler.assert_not_called()

        # Stale manifests block both consumers before any command runs.
        for version, cache in caches.items():
            for skill in DELIVERY.SCRIPTS:
                with self.subTest(cache=version, skill=skill):
                    result = self.launch(skill, ["--help"], cache)
                    self.assertEqual(result["exit"], 2, result)
                    self.assertIsNone(result["events"][-1]["command"])

        # Reject altered authenticatable bytes on a cold root with no fallback.
        good_root = self.runtime
        members = (DELIVERY.HOST, DELIVERY.VERIFIER,
                   *DELIVERY.SCRIPTS.values(), *sorted(manifests))
        for index, member in enumerate(members):
            with self.subTest(member=member):
                self.runtime = self.fresh_runtime(good_root)
                corrupt = self.root / f"tampered-{index}.zip"
                RECAP.write_zip(corrupt, new | {member: b"!" + new[member][1:]})
                if member == DELIVERY.HOST:
                    with self.assertRaises(ValueError), \
                            patch("builtins.compile") as compiler:
                        self.boot["load_host"](new_trust, RELEASE, self.runtime, corrupt)
                    compiler.assert_not_called()
                    continue
                for skill in DELIVERY.SCRIPTS:
                    # Only consumers that depend on the altered member are checked.
                    if member not in (DELIVERY.VERIFIER, DELIVERY.SCRIPTS[skill],
                                      DELIVERY.MANIFESTS[skill]):
                        continue
                    result = self.launch(skill, ["--help"], corrupt)
                    self.assertEqual(result["exit"], 2, result)
                    self.assertIsNone(result["events"][-1]["command"])

        # A cold current-release cache runs both consumers.
        draft = self.root / "migration.md"
        draft.write_text("# Migration\n\nThe checker runs after authentication.\n",
                         encoding="utf-8")
        commands = (("excalidraw-svg", ["--help"]), ("editorial-style", [str(draft)]))
        self.runtime = self.fresh_runtime(good_root)
        for skill, args in commands:
            result = self.launch(skill, args, current)
            self.assertEqual(result["exit"], 0, result)

        # Each prior cache supplies unchanged executables; manifests come from the install.
        installed = self.root / "installed"
        RECAP.stage_members(installed, {name: new[name] for name in manifests})
        for version, cache in caches.items():
            self.runtime = self.fresh_runtime(good_root)
            for skill, args in commands:
                with self.subTest(cache=version, skill=skill):
                    result = self.launch(skill, args, cache, installed)
                    self.assertEqual(result["exit"], 0, result)
                    selection = DELIVERY.FlattenedDeliveryTests.selection(result)
                    self.assertIn((DELIVERY.SCRIPTS[skill], "library", "verified"),
                                  selection)
                    self.assertIn((DELIVERY.MANIFESTS[skill], "installed", "verified"),
                                  selection)
                    warm = self.launch(skill, args)
                    self.assertEqual(warm["exit"], 0, warm)
        self.runtime = good_root
        for version, path in caches.items():
            self.assertEqual(RECAP.identity(path.read_bytes()), identities[version])

    def fresh_runtime(self, beside: Path) -> Path:
        """Create an empty runtime root that the test removes afterward."""
        return Path(self.enterContext(tempfile.TemporaryDirectory(dir=beside.parent)))


# Decode a PNG with chunk CRC checks and no third-party library.
def decode_png(data: bytes, size: int) -> list[list[tuple[int, ...]]]:
    """Return RGBA rows after checking the signature, chunks, and filters."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG")
    offset, chunks = 8, []
    while offset < len(data):
        length, kind = struct.unpack(">I4s", data[offset:offset + 8])
        body = data[offset + 8:offset + 8 + length]
        crc = struct.unpack(">I", data[offset + 8 + length:offset + 12 + length])[0]
        if zlib.crc32(kind + body) & 0xFFFFFFFF != crc:
            raise ValueError(f"Bad CRC in {kind!r}")
        chunks.append((kind, body))
        offset += 12 + length
    kinds = [kind for kind, _ in chunks]
    if kinds[0] != b"IHDR" or kinds[-1] != b"IEND":
        raise ValueError("Bad chunk order")
    width, height, depth, color, *_ = struct.unpack(">IIBBBBB", chunks[0][1])
    if (width, height, depth, color) != (size, size, 8, 6):
        raise ValueError(f"Expected {size}x{size} 8-bit RGBA")
    raw = zlib.decompress(b"".join(body for kind, body in chunks if kind == b"IDAT"))
    stride = size * 4
    if len(raw) != size * (stride + 1):
        raise ValueError("Unexpected image data length")
    rows = []
    for row in range(size):
        # The generator writes only unfiltered scanlines.
        line = raw[row * (stride + 1):(row + 1) * (stride + 1)]
        if line[0] != 0:
            raise ValueError("Unexpected PNG filter")
        rows.append([tuple(line[index:index + 4]) for index in range(1, stride + 1, 4)])
    return rows


if __name__ == "__main__":
    unittest.main()
