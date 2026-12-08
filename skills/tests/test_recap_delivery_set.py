# ---------------------------------------------------------------------------
# Description   : Verify local Word recap delivery sets and release migration
# Context       : Agent Toolkit Word recap correction, Task 05E-4
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Check actual synthetic outputs and final response links
# ---------------------------------------------------------------------------

# Reuse Task 05D's authenticated launches, DOCX writer, and PNG inspection.
import base64
import json
import os
import re
import stat
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from warnings import catch_warnings, simplefilter
from zipfile import BadZipFile, ZipFile, ZipInfo

import test_independent_loader as loader_tests
import test_recap_flattened_word as recap
from test_excalidraw_svg_flatten import rgba

# Bind the fixture to the exact ordinary test stimulus, not an intent parser.
ORDINARY = (
    "Use the recap skill to create a comprehensive, downloadable Word recap of "
    "this conversation, including an opening visual overview and a technical "
    "architecture diagram."
)
RELEASE = "1.3.66"
LABEL = "Editable Excalidraw sources (source-bearing)"
DOCX = "synthetic-recap.docx"
ZIP = "editable-sources.zip"
ASSET = "crop.png"
INCOMPLETE = "Delivery incomplete: this destination does not support source files."


class RecapDeliverySetTests(unittest.TestCase):
    """Validate local fixture responses without simulating hosted agent decisions."""

    def setUp(self) -> None:
        """Create separate evidence for each candidate test."""
        baseline = os.environ.get("TASK05E4_BASELINE")
        candidate = os.environ.get("TASK05E4_CANDIDATE")
        evidence = os.environ.get("TASK05E4_EVIDENCE")
        if not all((baseline, candidate, evidence, recap.delivery.BROWSER)):
            self.skipTest("Set Task 05E-4 package, evidence, and Chromium paths")
        self.old = self.enterContext(ZipFile(baseline))
        self.new = self.enterContext(ZipFile(candidate))
        self.root = Path(evidence).resolve() / self._testMethodName
        self.root.mkdir(parents=True)
        self.runtime = Path(self.enterContext(tempfile.TemporaryDirectory(
            dir=Path(candidate).resolve().parents[1],
        )))
        self.logs, self.reads = [], []
        self.addCleanup(recap.RecapPublicationTests.save_log, self)
        self.boot = {}
        loader = recap.delivery.FlattenedDeliveryTests.extract_loader(self.new)
        exec(compile(loader, "local-candidate-loader", "exec"), self.boot)

    def launch(self, skill, args, archive=None, installed=None) -> dict:
        """Use the existing adapter with the candidate's release and both records."""
        with patch.object(recap, "RELEASE", RELEASE):
            return recap.RecapPublicationTests.launch(
                self, skill, args, self.runtime, archive=archive, installed=installed,
            )

    def test_release_scope_and_cache_migration(self) -> None:
        """Preserve executables and blocks and reject old release-bound records."""
        delivery = recap.delivery
        self.assertEqual(self.old.namelist(), self.new.namelist())
        expected = delivery.CONFIGS | {"bundle-manifest.json", "skills/recap/SKILL.md"}
        for skill in delivery.SCRIPTS:
            expected.update(f"skills/{skill}/{name}" for name in (
                delivery.GUIDE, delivery.TRUST, "references/script-delivery.md",
                "scripts/release-manifest.json",
            ))
        actual = {
            name for name in self.new.namelist()
            if self.new.read(name) != self.old.read(name)
        }
        self.assertEqual(actual, expected)
        for name in delivery.CONFIGS | {"bundle-manifest.json"}:
            self.assertEqual(json.loads(self.new.read(name))["version"], RELEASE)
        bundle = json.loads(self.new.read("bundle-manifest.json"))
        self.assertEqual(bundle["recap_candidate"], json.loads(
            self.old.read("bundle-manifest.json"),
        )["recap_candidate"])
        for item in bundle["files"]:
            self.assertEqual(recap.identity(self.new.read(item["path"]))["sha256"],
                             item["sha256"])

        # Check the only permitted changes to the independently pinned loader.
        trust_path = delivery.PREFIX + delivery.TRUST
        old_trust, new_trust = (package.read(trust_path) for package in (self.old, self.new))
        old_loader, new_loader = (
            delivery.FlattenedDeliveryTests.extract_loader(package)
            for package in (self.old, self.new)
        )
        self.assertEqual(new_loader, old_loader.replace(
            b'RELEASE = "1.3.65"', b'RELEASE = "1.3.66"',
        ).replace(
            recap.identity(old_trust)["sha256"].encode(),
            recap.identity(new_trust)["sha256"].encode(),
        ))
        old = loader_tests.IndependentLoaderTests.read_payloads(self.old)
        new = loader_tests.IndependentLoaderTests.read_payloads(self.new)
        manifests = set(delivery.MANIFESTS.values())
        self.assertEqual(set(old), set(new))
        self.assertEqual({name for name in old if old[name] != new[name]}, manifests)

        # A synthetic prior cache supplies no trust and cannot supply current manifests.
        archive = self.root / "agent-toolkit-1.3.65-delivery-cache.zip"
        recap.write_zip(archive, old)
        archive_identity = recap.identity(archive.read_bytes())
        with self.assertRaisesRegex(ValueError, "trust"):
            self.boot["load_host"](old_trust, RELEASE, self.runtime, archive)
        for skill in delivery.SCRIPTS:
            result = self.launch(skill, ["--help"], archive)
            self.assertEqual(result["exit"], 2, result)
            self.assertIsNone(result["events"][-1]["command"])

        # Both genuine consumers run only after staging the current installed manifests.
        installed = self.root / "installed"
        recap.stage_members(installed, {name: new[name] for name in manifests})
        draft = self.root / "migration.md"
        draft.write_text("# Migration\n\nThe checker runs after authentication.\n")
        for skill, args, reused_route in (
            ("excalidraw-svg", ["--help"], "library"),
            ("editorial-style", [str(draft)], "local"),
        ):
            result = self.launch(skill, args, archive, installed)
            self.assertEqual(result["exit"], 0, result)
            rows = delivery.FlattenedDeliveryTests.selection(result)
            self.assertIn((delivery.SCRIPTS[skill], "library", "verified"), rows)
            self.assertIn((delivery.VERIFIER, reused_route, "verified"), rows)
            bootstrap = next(row for row in result["events"]
                             if row.get("phase") == "host_bootstrap")
            self.assertEqual(bootstrap["path"], reused_route)
            self.assertEqual(
                bootstrap["identity"]["sha256"],
                recap.identity(old[delivery.HOST])["sha256"],
            )
            self.assertIn((delivery.MANIFESTS[skill], "installed", "verified"), rows)
            self.assertNotIn((delivery.MANIFESTS[skill], "library", "verified"), rows)
        self.assertEqual(recap.identity(archive.read_bytes()), archive_identity)

    def test_packaged_policy(self) -> None:
        """Ensure the installed instructions define selection and a final link gate."""
        raw = self.new.read("skills/recap/SKILL.md").decode()
        choice, rest = raw.split("### Choose Word delivery mode", 1)[1].split(
            "## Choose the level of detail", 1,
        )
        for phrase in (
            "| Ordinary or default Word recap |", "| Explicit editable-source request |",
            "| Explicit publication-only, Word-only, or no supporting files |",
            "| Ordinary Word recap with no generated diagrams |",
            "No explicit source request is needed.",
        ):
            self.assertIn(phrase, choice)
        self.assertIn("Do not infer publication-only", choice)
        self.assertIn("report incomplete delivery", choice)
        gate = rest.split("### Required Word delivery gate", 1)[1]
        for phrase in (
            LABEL, "actual artifacts and targets", "exact member list", "SHA-256",
            "each deliverable's", "Delivery incomplete", "do not establish host access",
        ):
            self.assertIn(phrase, gate)
        self.assertNotIn("normal source delivery convention", raw)

    def test_actual_delivery_sets(self) -> None:
        """Verify actual DOCX, source assets, archives, and local Markdown link targets."""
        verified, originals, figures, draft, editable = self.render_figures()
        outcomes = []
        cases = (
            ("ordinary", ORDINARY, "default", "zip"),
            ("explicit", "Include editable Excalidraw sources.", "editable-source", "files"),
            ("publication", "Word only, no supporting files.", "publication-only", "none"),
            ("word", "Make a downloadable Word recap.", "default", "zip"),
            ("no-diagrams", "Recap these text notes in Word.", "default", "none"),
        )
        for name, request, mode, form in cases:
            with self.subTest(case=name):
                folder = self.root / name
                folder.mkdir()
                images = {} if name == "no-diagrams" else verified
                required = originals if images and mode != "publication-only" else {}
                doc = folder / DOCX
                media = recap.stage_word(doc, images)
                if form == "zip":
                    recap.write_zip(folder / ZIP, required)
                if form == "files":
                    recap.stage_members(folder, required)
                response = response_links(folder, form, required)
                check_delivery(folder, response, mode, images, required)
                outcomes.append({
                    "request": request, "mode": mode, "status": "complete locally",
                    "word": {"path": str(doc), **recap.identity(doc.read_bytes())},
                    "figures": [figure | {"media": part}
                                for figure, part in zip(figures, media, strict=True)]
                               if images else [],
                    "sources": {path.name: recap.identity(path.read_bytes())
                                for path in folder.iterdir() if path != doc},
                    "response": response, "exceptions": [],
                })

        # Exercise a local destination adapter that admits only Word artifacts.
        restricted = self.root / "limited"
        restricted.mkdir()
        word = self.root / "ordinary" / DOCX
        sources = self.root / "ordinary" / ZIP
        copy_word_only(word, restricted)
        with self.assertRaisesRegex(PermissionError, "accepts only Word"):
            copy_word_only(sources, restricted)
        response = response_links(restricted, "none", {})
        with self.assertRaisesRegex(ValueError, "Sources missing"):
            check_delivery(restricted, response, "default", verified, originals)
        recap.check_media(restricted / DOCX, verified)
        outcomes.append({
            "mode": "default", "status": "incomplete",
            "word": str(restricted / DOCX), "figures": figures,
            "response": f"{response}\n\n{INCOMPLETE}",
            "exceptions": ["The local destination fixture exposes only the Word file."],
        })
        failures = self.reject_delivery_faults(verified, originals, draft, editable)
        recap.save_json(self.root / "delivery-register.json", {
            "runs": outcomes, "expected_refusals": failures,
        })

    def render_figures(self) -> tuple:
        """Snapshot exact scenes and assets, then run genuine Chromium outputs."""
        private = self.root / "private-source-bearing"
        private.mkdir()
        architecture, _, assets = recap.fixture(private)
        architecture = architecture.rename(private / "architecture.excalidraw")
        scene = json.loads(architecture.read_bytes())
        overview = private / "overview.excalidraw"
        shape = next(item for item in scene["elements"] if item["id"] == "occluder")
        overview.write_text(json.dumps(scene | {
            "elements": [shape | {"frameId": None, "strokeColor": "#203040"}], "files": {},
        }), encoding="utf-8")
        draft = private / "superseded.excalidraw"
        draft.write_text(json.dumps(scene | {"elements": scene["elements"][:-1]}))
        paths = (overview, architecture, private / ASSET)
        originals = {path.name: path.read_bytes() for path in paths}
        embedded = check_scene_assets(architecture.read_bytes())
        self.assertEqual(embedded, assets)
        self.assertEqual(embedded["crop"], originals[ASSET])
        self.assertEqual(check_scene_assets(overview.read_bytes()), {})

        # Keep verification independent of source archive creation and final link formatting.
        installed = self.root / "installed"
        recap.stage_members(installed,
                            loader_tests.IndependentLoaderTests.read_payloads(self.new))
        verified, figures = {}, []
        for scene_path, alt in zip(paths[:2], recap.ALT, strict=True):
            png = private / f"{scene_path.stem}.png"
            args = [str(scene_path), "--backend", "chromium", "--browser", recap.delivery.BROWSER,
                    "--scale", "3", "--background", "#ffffff"]
            if scene_path == architecture:
                args.extend(["--frame", "frame", "--frame-profile", "accessible"])
            record = self.launch("excalidraw-svg",
                                 [*args, "--png", str(png), "--flatten-png"],
                                 installed=installed)
            raw = recap.validate_render(record, png)
            self.assertEqual(rgba(raw).getchannel("A").getextrema(), (255, 255))
            verified[alt] = raw
            figures.append({
                "id": scene_path.stem, "scene": str(scene_path),
                "source": recap.identity(originals[scene_path.name]),
                "embedded_assets": {key: recap.identity(value) for key, value
                                    in check_scene_assets(originals[scene_path.name]).items()},
                "required_external_assets": {ASSET: recap.identity(originals[ASSET])}
                                            if scene_path == architecture else {},
                "png": {"path": str(png), **recap.identity(raw)},
            })
        editable = private / "source-bearing.png"
        result = self.launch("excalidraw-svg", [*args, "--png", str(editable), "--embed-scene"],
                             installed=installed)
        self.assertEqual(result["exit"], 0, result)
        editable_scene = json.loads(recap.recover_scene(editable.read_bytes()))
        self.assertEqual(editable_scene["files"], scene["files"])
        self.assertEqual({path.name: path.read_bytes() for path in paths}, originals)
        return verified, originals, figures, draft.read_bytes(), editable.read_bytes()

    def reject_delivery_faults(self, verified, originals, draft, editable) -> list[str]:
        """Inject source, link, and Word publication faults without replacing good output."""
        folder = self.root / "faults"
        folder.mkdir()
        doc = folder / DOCX
        recap.stage_word(doc, verified)
        saved = doc.read_bytes()
        archive = folder / ZIP
        word = response_links(folder, "none", {})
        links = response_links(folder, "zip", originals)
        expected_failures = []

        # Each ZIP fault must fail the delivery gate with the Word file intact.
        missing_image = json.loads(originals["architecture.excalidraw"])
        missing_image["files"].pop("crop")
        bad_scene = json.dumps(missing_image).encode()
        for name, parts, reason in (
            ("missing one scene", without(originals, "overview.excalidraw"), "members"),
            ("missing both scenes", {ASSET: originals[ASSET]}, "members"),
            ("missing companion asset", without(originals, ASSET), "members"),
            ("missing embedded asset", originals | {"architecture.excalidraw": bad_scene},
             "Referenced image asset missing"),
            ("wrong scene bytes", originals | {"overview.excalidraw": b"{}"}, "scene"),
            ("superseded scene", originals | {"architecture.excalidraw": draft}, "bytes"),
            ("wrong asset bytes", originals | {ASSET: b"not the original asset"}, "bytes"),
            ("traversal", originals | {"../private.log": b"synthetic"}, "members"),
            ("backslash alias", originals | {r"assets\..\crop.png": b"synthetic"}, "members"),
            ("absolute path", originals | {"/crop.png": b"synthetic"}, "members"),
            ("private/cache/log extras", originals | {"cache.zip": b"synthetic",
                                                     "tool.log": b"synthetic"}, "members"),
        ):
            with self.subTest(fault=name):
                recap.write_zip(archive, parts)
                with self.assertRaisesRegex(ValueError, reason):
                    check_delivery(folder, links, "default", verified, originals)
                archive.unlink()
                expected_failures.append(name)
        for name, error, reason in (
            ("missing archive", ValueError, "Sources missing"),
            ("corrupt archive", BadZipFile, "not a zip file"),
            ("duplicate archive member", ValueError, "members"),
            ("symlink archive member", ValueError, "regular file"),
        ):
            with self.subTest(fault=name):
                if name == "corrupt archive":
                    archive.write_bytes(b"not a zip")
                if name == "duplicate archive member":
                    recap.write_zip(archive, originals)
                    with catch_warnings(), ZipFile(archive, "a") as source:
                        simplefilter("ignore", UserWarning)
                        source.writestr(ASSET, originals[ASSET])
                if name == "symlink archive member":
                    with ZipFile(archive, "x") as source:
                        for member, raw in originals.items():
                            entry = ZipInfo(member)
                            entry.create_system = 3
                            entry.external_attr = (
                                stat.S_IFLNK if member == ASSET else stat.S_IFREG
                            ) << 16
                            source.writestr(entry, raw)
                with self.assertRaisesRegex(error, reason):
                    check_delivery(folder, links, "default", verified, originals)
                archive.unlink(missing_ok=True)
                expected_failures.append(name)

        # Valid source bytes are insufficient if the actual response omits or mislabels them.
        recap.write_zip(archive, originals)
        for name, mode, response, reason in (
            ("sources not linked", "default", word, "links"),
            ("wrong link", "default", links.replace(ZIP, "wrong.zip"), "links"),
            ("missing source-bearing label", "default", links.replace(LABEL, "Sources"), "label"),
            ("publication-only source leak", "publication-only", links, "prohibited"),
            ("publication-only unlinked attachment", "publication-only", word, "prohibited"),
        ):
            with self.subTest(fault=name), self.assertRaisesRegex(ValueError, reason):
                check_delivery(folder, response, mode, verified, originals)
            expected_failures.append(name)
        archive.unlink()
        self.assertEqual(doc.read_bytes(), saved)

        # Inspect the staged copy in every mode; do not publish altered packages.
        for mode in ("default", "editable-source", "publication-only"):
            for fault in ("source-bearing PNG", "SVG alternate", "embedded object",
                          "source archive"):
                with self.subTest(mode=mode, fault=fault):
                    corrupt = folder / "attempt.docx"
                    inject_word_fault(doc, corrupt, fault, editable)
                    with self.assertRaises(AssertionError):
                        check_delivery(folder, word, mode, verified, originals, corrupt)
                    corrupt.unlink()
                    self.assertEqual(doc.read_bytes(), saved)
                    expected_failures.append(f"{mode}: {fault}")
        return expected_failures


def response_links(folder: Path, form: str, originals: dict) -> str:
    """Build the actual candidate response for the deliberately limited local fixture."""
    names = {"none": (), "zip": (ZIP,), "files": tuple(originals)}[form]
    links = [f"[Word recap]({(folder / DOCX).as_uri()})"]
    links.extend(f"[{LABEL}: {name}]({(folder / name).as_uri()})" for name in names)
    return "\n\n".join(links)


def check_delivery(folder, response, mode, verified, originals, attempt=None) -> None:
    """Check real staged outputs and rendered link targets, not just an inventory."""
    recap.check_media(attempt or folder / DOCX, verified)
    files = {path.name: path for path in folder.iterdir()}
    targets = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", response)
    if mode == "publication-only" or not verified:
        if set(files) != {DOCX} or len(targets) != 1:
            raise ValueError("A prohibited supporting file is present")
        names = ()
    elif ZIP in files:
        names = (ZIP,)
        with ZipFile(files[ZIP]) as archive:
            if sorted(archive.namelist()) != sorted(originals):
                raise ValueError("Source archive members differ")
            for member in archive.infolist():
                kind = stat.S_IFMT(member.external_attr >> 16)
                if kind not in (0, stat.S_IFREG) or member.is_dir():
                    raise ValueError("Source is not a regular file")
            compare_sources({name: archive.read(name) for name in originals}, originals)
    elif set(originals) <= files.keys():
        names = tuple(originals)
        compare_sources({name: files[name].read_bytes() for name in names}, originals)
    else:
        raise ValueError("Sources missing from the local delivery")

    # Check both link targets and the actual files exposed by the destination.
    if set(files) != {DOCX, *names}:
        raise ValueError("Unexpected files in the delivery")
    wanted = {(folder / name).as_uri() for name in (DOCX, *names)}
    if {target for _, target in targets} != wanted or len(targets) != len(wanted):
        raise ValueError("Final links do not match delivered files")
    if any(not label.startswith(LABEL) for label, target in targets
           if target != (folder / DOCX).as_uri()):
        raise ValueError("Missing source-bearing label")


def compare_sources(delivered: dict, originals: dict) -> None:
    """Check referenced images and reject a nonmatching final source version."""
    for name, raw in delivered.items():
        if name.endswith(".excalidraw"):
            check_scene_assets(raw)
        if recap.identity(raw) != recap.identity(originals[name]):
            raise ValueError(f"Final source bytes differ: {name}")


def check_scene_assets(raw: bytes) -> dict[str, bytes]:
    """Check the embedded raster references of the synthetic final scene."""
    scene = json.loads(raw)
    if scene.get("type") != "excalidraw":
        raise ValueError("Invalid editable scene")
    files = scene["files"]
    for element in scene["elements"]:
        if element["type"] == "image" and element["fileId"] not in files:
            raise ValueError("Referenced image asset missing")
    return {name: base64.b64decode(item["dataURL"].split(",", 1)[1], validate=True)
            for name, item in files.items()}


def without(parts: dict, name: str) -> dict:
    """Copy a synthetic member list with one expected source removed."""
    return {key: value for key, value in parts.items() if key != name}


def copy_word_only(source: Path, destination: Path) -> None:
    """Model a Word-only attachment channel, without changing the request mode."""
    if source.suffix != ".docx":
        raise PermissionError("This destination accepts only Word files")
    (destination / source.name).write_bytes(source.read_bytes())


def inject_word_fault(doc: Path, attempt: Path, fault: str, editable: bytes) -> None:
    """Inject a real source-bearing replacement or extra part into a staged copy."""
    with ZipFile(doc) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    if fault == "source-bearing PNG":
        parts["word/media/image2.png"] = editable
    elif fault == "SVG alternate":
        parts["word/media/alternate.svg"] = (
            b'<svg xmlns="http://www.w3.org/2000/svg">'
            b'<metadata>synthetic editable scene</metadata></svg>'
        )
    elif fault == "source archive":
        parts["word/embeddings/sources.zip"] = (doc.parent.parent / "ordinary" / ZIP).read_bytes()
    else:
        parts["word/document.xml"] = parts["word/document.xml"].replace(
            b"</w:body>", b"<w:p><w:r><w:object/></w:r></w:p></w:body>",
        )
    recap.write_zip(attempt, parts)


if __name__ == "__main__":
    unittest.main()
