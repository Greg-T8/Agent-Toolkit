# ---------------------------------------------------------------------------
# Description   : Verify packaged flattened figures and representative Word output
# Context       : Agent Toolkit Word recap integration, Task 05D
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Check local publication, source separation, and release migration
# ---------------------------------------------------------------------------

# Reuse the existing release harness, independent PNG reader, and synthetic assets.
import base64
import io
import json
import os
import posixpath
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document
from docx.shared import Inches
from PIL import Image

import test_flattened_png_delivery as delivery
import test_independent_loader as loader_tests
from test_excalidraw_svg_flatten import fixture, inventory, rgba
from test_excalidraw_svg_images import recover_scene
from test_flattened_png_safety import RGBA, identity, make_png

# Distinguish the authored test fixture from the hosted recap workflow.
EVIDENCE = os.getenv("TASK05D_INTEGRATION_EVIDENCE")
BASELINE = os.getenv("TASK05D_BASELINE")
CANDIDATE = os.getenv("TASK05D_CANDIDATE")
RELEASE = "1.3.65"
SUCCESS = "Flattened PNG: no editable scene data; zero-alpha RGB cleared"
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
}
ALT = (
    "Overview of the cropped, mirrored sample beside a blue and yellow image.",
    "Selected architecture frame clips the upper right image and excludes off-frame art.",
)
WORD_TITLE = "2026-12-08 - Synthetic Publication Recap"
DRAFT_TITLE = "Synthetic publication recap"


class RecapPublicationTests(unittest.TestCase):
    """Exercise the local test adapter, not a hosted agent invocation."""

    def setUp(self) -> None:
        """Load installed guidance and retain a separate run directory per test."""
        if not all((EVIDENCE, BASELINE, CANDIDATE, delivery.BROWSER)):
            self.skipTest("Set TASK05D inputs and the installed Chromium path")
        self.root = Path(EVIDENCE).resolve() / self._testMethodName
        self.root.mkdir(parents=True)
        self.old = self.enterContext(ZipFile(BASELINE))
        self.new = self.enterContext(ZipFile(CANDIDATE))
        # Keep the genuine verifier's digest-keyed paths under Windows limits.
        scratch = Path(CANDIDATE).resolve().parents[1]
        self.runtime = Path(self.enterContext(tempfile.TemporaryDirectory(dir=scratch)))
        self.boot = {}
        loader = delivery.FlattenedDeliveryTests.extract_loader(self.new)
        exec(compile(loader, "installed-1.3.65-loader", "exec"), self.boot)
        self.logs = []
        self.reads = []
        self.addCleanup(self.save_log)

    def save_log(self) -> None:
        """Retain commands, exits, and sanitized trust events."""
        save_json(self.root / "invocations.json", {
            "installed_trust_reads": self.reads, "invocations": self.logs,
        })

    def launch(self, skill, args, runtime, archive=None, installed=None):
        """Read both installed records before invoking the existing verifier harness."""
        self.raw = self.new.read(delivery.PREFIX + delivery.TRUST)
        self.assertEqual(self.raw, self.new.read("skills/editorial-style/" + delivery.TRUST))
        self.reads.append({"skill": skill, **identity(self.raw)})
        with patch.object(delivery, "RELEASE", RELEASE):
            return delivery.FlattenedDeliveryTests.launch(
                self, skill, args, runtime, archive=archive, installed=installed,
            )

    def test_release_overlay_and_migration(self) -> None:
        """Reject stale release records and reuse only exact prior cache inputs."""
        old = loader_tests.IndependentLoaderTests.read_payloads(self.old)
        new = loader_tests.IndependentLoaderTests.read_payloads(self.new)
        manifests = set(delivery.MANIFESTS.values())
        self.assertEqual(set(old), set(new))
        self.assertEqual({key for key in old if old[key] != new[key]}, manifests)
        self.assertEqual(self.old.namelist(), self.new.namelist())
        changed = {name for name in self.new.namelist()
                   if self.new.read(name) != self.old.read(name)}
        expected = delivery.CONFIGS | {
            "bundle-manifest.json", "skills/excalidraw-svg/SKILL.md", "skills/recap/SKILL.md",
        }
        for skill in delivery.SCRIPTS:
            expected.update(f"skills/{skill}/{name}" for name in (
                delivery.GUIDE, delivery.TRUST, "references/script-delivery.md",
                "scripts/release-manifest.json",
            ))
        self.assertEqual(changed, expected)
        bundle = json.loads(self.new.read("bundle-manifest.json"))
        self.assertEqual(bundle["version"], RELEASE)
        for item in bundle["files"]:
            self.assertEqual(identity(self.new.read(item["path"]))["sha256"], item["sha256"])

        # Block the old trust record and both consumers with only stale manifests.
        archive = self.root / "agent-toolkit-1.3.64-delivery-cache.zip"
        write_zip(archive, old)
        old_cache = identity(archive.read_bytes())
        runtime = self.runtime
        with self.assertRaisesRegex(ValueError, "trust"):
            self.boot["load_host"](
                self.old.read(delivery.PREFIX + delivery.TRUST), RELEASE, runtime, archive,
            )
        for skill in delivery.SCRIPTS:
            record = self.launch(skill, ["--version"], runtime, archive)
            self.assertEqual(record["exit"], 2, record)
            self.assertIsNone(record["events"][-1]["command"])

        # Stage the two release-bound manifests and reuse the four compatible members.
        installed = self.root / "installed"
        stage_members(installed, {name: new[name] for name in manifests})
        draft = self.root / "migration.md"
        draft.write_text("# Migration\n\nThe exact checker runs after authentication.\n")
        for skill, args in (("excalidraw-svg", ["--help"]), ("editorial-style", [str(draft)])):
            record = self.launch(skill, args, runtime, archive, installed)
            self.assertEqual(record["exit"], 0, record)
            rows = delivery.FlattenedDeliveryTests.selection(record)
            self.assertIn((delivery.SCRIPTS[skill], "library", "verified"), rows)
            self.assertIn((delivery.MANIFESTS[skill], "installed", "verified"), rows)
            self.assertNotIn((delivery.MANIFESTS[skill], "library", "verified"), rows)
        self.assertEqual(identity(archive.read_bytes()), old_cache)

    def test_representative_word_recaps_and_failures(self) -> None:
        """Check all PNG parts, source delivery modes, and failed publication."""
        recap = self.new.read("skills/recap/SKILL.md").decode()
        policy = " ".join(recap.split("### Flattened PNGs for Word", 1)[1].split())
        for text in (
            "every generated diagram embedded in Word", "opening overview, architecture",
            "at every recap detail level", "Never combine", "publication-only",
            "deliver them separately", "explicitly selected non-SVG",
            "Original screenshots", "non-Word recap", "policy takes precedence",
        ):
            self.assertIn(text, policy)

        # Build distinct unframed and framed scenes from the accepted fixture.
        private = self.root / "private-source-bearing"
        private.mkdir()
        framed, _, assets = fixture(private)
        overview = private / "overview.excalidraw"
        value = json.loads(framed.read_bytes())
        value["source"] = "TASK05D_OVERVIEW_SOURCE"
        value["elements"] = [
            {**element, "frameId": None}
            for element in value["elements"] if element["id"] not in ("frame", "offframe")
        ]
        overview.write_text(json.dumps(value), encoding="utf-8")
        original = {path: path.read_bytes() for path in private.iterdir()}
        figures = ((overview, [], ALT[0]), (
            framed, ["--frame", "frame", "--frame-profile", "accessible"], ALT[1],
        ))
        installed = self.root / "installed"
        stage_members(installed, loader_tests.IndependentLoaderTests.read_payloads(self.new))
        runtime = self.runtime
        draft = self.root / "final-recap.md"
        draft.write_text(
            f"# {DRAFT_TITLE}\n\nConversation recap\n\n"
            "This test recap uses synthetic diagram assets.\n\n"
            f"## Overview\n\n{ALT[0]}\n\n## Architecture\n\n{ALT[1]}\n",
            encoding="utf-8",
        )
        editorial = self.launch("editorial-style", [str(draft)], runtime, installed=installed)
        self.assertEqual(editorial["exit"], 0, editorial)
        save_json(self.root / "editorial-result.json", {
            "draft": str(draft), "identity": identity(draft.read_bytes()), "run": editorial,
        })
        baseline = self.root / "baseline/render_scene.py"
        baseline.parent.mkdir()
        prefix = delivery.PREFIX + "scripts/"
        baseline.write_bytes(self.old.read(prefix + "render_scene.py"))
        baseline.with_name("release-manifest.json").write_bytes(
            self.old.read(prefix + "release-manifest.json"),
        )

        # Use genuine Chromium renders in three representative request modes.
        mode_reports = []
        for mode in ("ordinary", "publication-only", "editable-source"):
            folder = self.root / mode
            folder.mkdir()
            verified = {}
            comparisons = []
            for index, (scene, frame, alt) in enumerate(figures):
                options = [
                    str(scene), "--backend", "chromium", "--browser", delivery.BROWSER,
                    "--scale", "3", "--background", "#ffffff", *frame,
                ]
                target = folder / f"figure-{index + 1}.png"
                args = [*options, "--png", str(target), "--flatten-png"]
                result = self.launch("excalidraw-svg", args, runtime, installed=installed)
                raw = validate_render(result, target)
                verified[alt] = raw
                if mode == "ordinary":
                    comparisons.append(self.compare_controls(
                        scene, options, target, raw, assets, baseline, runtime, installed, private,
                    ))
                else:
                    self.assertEqual(raw, (self.root / "ordinary" / target.name).read_bytes())

            # Gate every inline media stream, then deliver source only as a labeled sidecar.
            published = folder / f"{WORD_TITLE}.docx"
            media = stage_word(published, verified)
            word_text = [paragraph.text for paragraph in Document(published).paragraphs]
            draft_text = [line.lstrip("# ") for line in draft.read_text(
                encoding="utf-8",
            ).splitlines() if line]
            # Verify the required dated Word title separately from the Markdown prose.
            self.assertEqual(word_text[0], WORD_TITLE)
            self.assertEqual(draft_text[0], DRAFT_TITLE)
            self.assertEqual([line for line in word_text[1:] if line], draft_text[1:])
            source_zip = None
            if mode != "publication-only":
                source_zip = folder / "editable-sources-source-bearing.zip"
                parts = {path.name: raw for path, raw in original.items()}
                write_zip(source_zip, parts)
                with ZipFile(source_zip) as archive:
                    self.assertEqual({name: archive.read(name) for name in archive.namelist()}, parts)
            else:
                self.assertFalse(any(folder.glob("*.zip")))
            mode_reports.append({
                "mode": mode, "docx": str(published), "identity": identity(published.read_bytes()),
                "media": media, "comparisons": comparisons,
                "source_bearing_archive": str(source_zip) if source_zip else None,
            })
        self.assertEqual({path: path.read_bytes() for path in original}, original)
        failures = self.check_failed_publication(published, verified)
        save_json(self.root / "media-report.json", {"modes": mode_reports, "failures": failures})

    def compare_controls(
        self, scene, options, target, raw, assets, baseline, runtime, installed, private,
    ):
        """Compare standalone outputs to 1.3.64 and confirm source recoverability."""
        controls = {}
        for name, flags in (("editable", ["--embed-scene"]), ("default", [])):
            current = private / f"{target.stem}-{name}.png"
            prior = private / f"{target.stem}-{name}-1.3.64.png"
            result = self.launch(
                "excalidraw-svg", [*options, "--png", str(current), *flags],
                runtime, installed=installed,
            )
            self.assertEqual(result["exit"], 0, result)
            self.assertNotIn(SUCCESS, result["stdout"])
            command = [sys.executable, "-B", str(baseline), *options, "--png", str(prior), *flags]
            old = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
            self.logs.append({"baseline_command": command, "exit": old.returncode,
                              "stdout": old.stdout, "stderr": old.stderr})
            self.assertEqual(old.returncode, 0, old.stderr)
            controls[name] = current.read_bytes()
            self.assertEqual(controls[name], prior.read_bytes())
        source = recover_scene(controls["editable"])
        self.assertEqual(source, scene.read_bytes())
        restored = json.loads(source)
        for name, original in assets.items():
            url = restored["files"][name]["dataURL"].split(",", 1)[1]
            self.assertEqual(base64.b64decode(url), original)
        for png in (controls["default"], raw):
            with self.assertRaises(AssertionError):
                recover_scene(png)

        # The white canvas is opaque, so every source and output sample must match.
        before, after = rgba(controls["editable"]), rgba(raw)
        self.assertEqual(before.size, after.size)
        self.assertEqual(after.getchannel("A").getextrema(), (255, 255))
        self.assertEqual(before.tobytes(), after.tobytes())
        composites = {}
        for color in ("black", "white"):
            canvas = Image.new("RGBA", before.size, color)
            result = Image.alpha_composite(canvas, after).tobytes()
            self.assertEqual(result, Image.alpha_composite(canvas, before).tobytes())
            composites[color] = identity(result)
        if "--frame" in options:
            probes = {name: after.getpixel((x * 3, y * 3)) for name, x, y in (
                ("mirror-left", 19, 37), ("mirror-right", 48, 37),
                ("clipped-jpeg", 110, 12), ("white-canvas", 3, 75),
            )}
            self.assertEqual(after.size, (360, 240))
            self.assertEqual(probes["mirror-left"], (28, 186, 76, 255))
            self.assertEqual(probes["mirror-right"], (226, 28, 43, 255))
            self.assertGreater(probes["clipped-jpeg"][2], 210)
            self.assertEqual(probes["white-canvas"], (255, 255, 255, 255))
        else:
            colors = after.getcolors(maxcolors=after.width * after.height)
            expected = {(28, 186, 76, 255), (226, 28, 43, 255), (255, 255, 255, 255)}
            self.assertTrue(expected.issubset({color for _, color in colors}))
            probes = {"expected-colors": sorted(expected)}
        return {
            "figure": target.name, "dimensions": after.size, "alpha": [255, 255],
            "chunks": [[tag.decode(), len(data)] for tag, data in inventory(raw)],
            "source_marker": restored["source"], "scene": identity(scene.read_bytes()),
            "assets": {name: identity(data) for name, data in assets.items()},
            "standalone_controls": {name: identity(data) for name, data in controls.items()},
            "pixel_probes": probes, "composites": composites,
        }

    def check_failed_publication(self, published, verified):
        """Inject failed output in both absent and existing destination states."""
        previous = published.read_bytes()
        cases = {
            "renderer-exit": ("exit 7", {"exit": 7, "stdout": "Injected failure"}, None),
            "missing-output": ("missing renderer output", {"exit": 0, "stdout": SUCCESS}, None),
            "unsanitized": ("hidden RGB", {"exit": 0, "stdout": SUCCESS}, make_png(RGBA)),
            "wrong-embedding": ("Word media differs", None, None),
        }
        results = []
        failures = self.root / "fault-injections"
        failures.mkdir()
        for name, (message, record, payload) in cases.items():
            for existing in (False, True):
                target = failures / f"{name}-{existing}.docx"
                png = target.with_suffix(".png")
                if existing:
                    target.write_bytes(previous)
                if payload:
                    png.write_bytes(payload)
                    record = {**record, "stdout": f"Non-native PNG: {png} (5 x 2)\n{SUCCESS}"}
                with self.assertRaisesRegex((ValueError, AssertionError), message) as raised:
                    if record:
                        validate_render(record, png)
                    else:
                        swapped = dict(zip(verified, reversed(verified.values())))
                        stage_word(target, verified, images=swapped)
                    self.fail("Unexpected success")
                actual = target.read_bytes() if target.exists() else None
                self.assertEqual(actual, previous if existing else None)
                results.append({
                    "case": name, "injected_exit": record["exit"] if record else None,
                    "observed": str(raised.exception), "existing": existing,
                    "before": identity(previous) if existing else None,
                    "after": identity(actual) if actual is not None else None,
                })
        return results


def validate_render(record, path: Path) -> bytes:
    """Reject unsuccessful or unsafe renderer output without rewriting it."""
    if record["exit"] or SUCCESS not in record["stdout"].splitlines():
        raise ValueError(f"Invalid renderer result (exit {record['exit']})")
    if not path.is_file():
        raise ValueError("missing renderer output")
    raw = path.read_bytes()
    chunks = inventory(raw)
    width, height, *layout = struct.unpack(">IIBBBBB", chunks[0][1])
    assert layout == [8, 6, 0, 0, 0], "Output is not 8-bit noninterlaced RGBA"
    assert f"Non-native PNG: {path} ({width} x {height})" in record["stdout"].splitlines()
    allowed = [b"IHDR"]
    if chunks[1][0] == b"sRGB":
        assert len(chunks[1][1]) == 1 and chunks[1][1][0] <= 3
        allowed.append(b"sRGB")
    idat = [data for tag, data in chunks if tag == b"IDAT"]
    assert idat and [tag for tag, _ in chunks] == allowed + [b"IDAT"] * len(idat) + [b"IEND"]
    decoder = zlib.decompressobj()
    scanlines = decoder.decompress(b"".join(idat)) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert len(scanlines) == height * (width * 4 + 1)
    samples = rgba(raw).tobytes()
    assert all(
        samples[index - 3:index] == b"\0\0\0"
        for index in range(3, len(samples), 4) if not samples[index]
    ), "PNG has hidden RGB"
    return raw


def stage_word(destination: Path, verified: dict, images=None) -> list:
    """Create a representative recap and replace only after verified readback."""
    with tempfile.TemporaryDirectory(dir=destination.parent) as attempt:
        staged = Path(attempt) / destination.name
        doc = Document()
        doc.add_heading(WORD_TITLE, 0)
        doc.add_paragraph("Conversation recap", style="Subtitle")
        doc.add_paragraph("This test recap uses synthetic diagram assets.")
        for alt, raw in (images if images is not None else verified).items():
            heading = "Overview" if alt == ALT[0] else "Architecture"
            doc.add_heading(heading, 1)
            shape = doc.add_picture(io.BytesIO(raw), width=Inches(3.45))
            shape._inline.docPr.set("descr", alt)
            doc.paragraphs[-1].paragraph_format.keep_with_next = True
            doc.add_paragraph(alt, style="Caption")
        doc.save(staged)
        result = check_media(staged, verified)
        staged.replace(destination)
    return result


def check_media(path: Path, verified: dict) -> list:
    """Resolve all inline figures to internal PNGs and reject unexpected parts."""
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(names) == len(set(names))
        assert not any(
            "embeddings/" in name or name.endswith((".svg", ".excalidraw", ".zip"))
            for name in names
        )
        for name in names:
            if name.endswith(".rels"):
                assert all(
                    item.get("TargetMode", "Internal") == "Internal"
                    for item in ET.fromstring(archive.read(name))
                ), f"External relationship: {name}"
        xml = ET.fromstring(archive.read("word/document.xml"))
        assert not xml.findall(".//w:object", NS)
        relations = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
        images = {item.get("Id"): item.get("Target") for item in relations
                  if item.get("Type", "").endswith("/image")}
        result = []
        for item in xml.findall(".//wp:inline", NS):
            relation = item.find(".//a:blip", NS).get(f"{{{NS['r']}}}embed")
            part = posixpath.normpath(posixpath.join("word", images[relation]))
            alt = item.find("wp:docPr", NS).get("descr")
            assert part.startswith("word/media/") and part.endswith(".png")
            assert alt in verified and archive.read(part) == verified[alt], "Word media differs"
            result.append({"part": part, "relationship": relation, "alt": alt,
                           **identity(archive.read(part))})
        assert [entry["alt"] for entry in result] == list(verified)
        assert {entry["part"] for entry in result} == {
            name for name in names if name.startswith("word/media/")
        }
        return result


def stage_members(root: Path, values: dict) -> None:
    """Materialize exact resources from the local installed-package surrogate."""
    for name, raw in values.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)


def save_json(path: Path, content: dict) -> None:
    """Persist human-readable observations as a machine-readable record."""
    path.write_text(json.dumps(content, indent=2) + "\n", encoding="utf-8")


def write_zip(path: Path, contents: dict) -> None:
    """Create a separate synthetic archive without overwriting evidence."""
    with ZipFile(path, "x") as archive:
        for name, raw in contents.items():
            archive.writestr(name, raw)


if __name__ == "__main__":
    unittest.main()
