# ---------------------------------------------------------------------------
# Description   : Verify embedded raster assets and image validation
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Keep invalid scale and crop CLI coverage after adding signed flips
#   2026-12-06 - Initial version
# ---------------------------------------------------------------------------
"""Check image pixels, offline validation, and exact source recovery."""

import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as xml
import zlib

from test_excalidraw_svg import SCRIPT, renderer

# Pin both the input scene and the original raster bytes independently of SVG.
SCENE = Path(__file__).parent / "fixtures/excalidraw-svg-images.excalidraw"
SOURCE = SCENE.read_bytes()
IMAGE_HASHES = {
    "b0f11b5b331401f18a29a4929119fd7e90b21ed53fd6df017bdc1ebbb4e6ff28",
    "39ee66c349a68fdd1a1fcdca60e9a8e91187fc73fdeb58d1a996b2b4cf4eadb2",
    "b20064c8926bb1592abf8093ee343903c81c266eff1a2a81828ba7e9480bc1f4",
}
HAS_PILLOW = importlib.util.find_spec("PIL") is not None


@unittest.skipUnless(HAS_PILLOW, "Pillow unavailable")
class ImageTests(unittest.TestCase):
    """Exercise image geometry and decode policy independently of rasterization."""

    def test_svg_preserves_raster_bytes_and_geometry(self) -> None:
        """Check inline links, clipping, nonuniform sizing, and source bytes."""
        scene = json.loads(SOURCE)
        mark, width, height = renderer.compile_scene(scene, 77, True, frame_id="frame")
        root = xml.fromstring(mark)
        images = root.findall(f".//{{{renderer.SVG}}}image")
        self.assertEqual((width, height), (120, 88))
        self.assertEqual(root.attrib["viewBox"], "0 0 120 88")
        self.assertEqual(len(images), 3)
        for node, element in zip(images, (scene["elements"][i] for i in (1, 3, 4))):
            href = node.attrib[f"{{{renderer.XLINK}}}href"]
            self.assertEqual(href, scene["files"][element["fileId"]]["dataURL"])
            self.assertEqual(node.attrib["preserveAspectRatio"], "none")
            for key in ("x", "y", "width", "height"):
                self.assertEqual(float(node.attrib[key]), element[key])
        self.assertEqual(SCENE.read_bytes(), SOURCE)
        self.assertEqual(
            {hashlib.sha256(base64.b64decode(entry["dataURL"].split(",")[1])).hexdigest()
             for entry in scene["files"].values()},
            IMAGE_HASHES,
        )
        # The source can also specify an explicitly nonproportional editor rectangle.
        scene["elements"][3]["width"] = 40
        mark, _, _ = renderer.compile_scene(scene, 0, True, frame_id="frame")
        jpeg = xml.fromstring(mark).findall(f".//{{{renderer.SVG}}}image")[1]
        self.assertEqual((jpeg.attrib["width"], jpeg.attrib["height"]), ("40", "48"))

    def test_invalid_assets(self) -> None:
        """Reject malformed and unsafe references even outside a selected frame."""
        scene = json.loads(SOURCE)
        file_id = scene["elements"][5]["fileId"]
        entry = scene["files"][file_id]
        saved = entry.copy()
        prefix, data = entry["dataURL"].split(",")
        raw = base64.b64decode(data)
        # Recompute the header CRC so the giant-raster case tests the size guard.
        header = raw[12:16] + struct.pack(">II", 8193, 8) + raw[24:29]
        giant = raw[:12] + header + struct.pack(">I", zlib.crc32(header)) + raw[33:]
        corrupt = raw[:45] + bytes([raw[45] ^ 0xFF]) + raw[46:]
        cases = (
            ("external", {"dataURL": "https://example.invalid/x.png"}, "URL and file paths"),
            ("file URL", {"dataURL": "file:///asset.png"}, "URL and file paths"),
            ("file path", {"dataURL": "asset.png"}, "URL and file paths"),
            ("format", {"dataURL": "data:image/svg+xml;base64,AAAA"}, "unsupported image MIME"),
            ("markup", {"dataURL": "data:image/png,____"}, "expected data:image"),
            ("alphabet", {"dataURL": f"{prefix},____"}, "invalid Base64"),
            ("mime field", {"mimeType": "image/jpeg"}, "declared MIME"),
            ("signature", {"dataURL": f"{prefix},AAAA"}, "image signature"),
            ("id", {"id": "other"}, "matching id"),
            ("truncated", {"dataURL": inline(prefix, raw[:-12])}, "truncated PNG"),
            ("appended", {"dataURL": inline(prefix, raw + raw[-12:])}, "after IEND"),
            ("corrupted", {"dataURL": inline(prefix, corrupt)}, "corrupted or truncated"),
            ("dimensions", {"dataURL": inline(prefix, giant)}, "image dimensions"),
        )
        for name, updates, diagnostic in cases:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, diagnostic):
                entry.update(saved | updates)
                renderer.compile_scene(scene, 0, True, frame_id="frame")
        # Deleted and unreferenced files remain untouched, even if not valid rasters.
        scene["files"].pop(file_id)
        with self.assertRaisesRegex(ValueError, "missing image reference"):
            renderer.compile_scene(scene, 0, True, frame_id="frame")
        scene["elements"][5]["isDeleted"] = scene["elements"][6]["isDeleted"] = True
        scene["files"]["unused"] = {"dataURL": "https://example.invalid/x"}
        renderer.compile_scene(scene, 0, True, frame_id="frame")
        jpeg = scene["files"][scene["elements"][3]["fileId"]]
        header, data = jpeg["dataURL"].split(",")
        jpeg["dataURL"] = inline(header, base64.b64decode(data)[:-10])
        with self.assertRaisesRegex(ValueError, "truncated image"):
            renderer.compile_scene(scene, 0, True)

    def test_validation_budgets(self) -> None:
        """Check the limit boundary and one over without allocating large rasters."""
        scene = json.loads(SOURCE)
        with patch.object(renderer, "MAX_IMAGE_REFERENCES", 5):
            renderer.compile_scene(scene, 0, True)
        with patch.object(renderer, "MAX_IMAGE_REFERENCES", 4):
            with self.assertRaisesRegex(ValueError, "visible image references"):
                renderer.compile_scene(scene, 0, True)
        file_ids = [
            element["fileId"] for element in scene["elements"] if element["type"] == "image"
        ]
        inline_size = sum(len(scene["files"][ident]["dataURL"]) for ident in file_ids)
        for key, boundary, diagnostic in (
            ("MAX_REFERENCED_PIXELS", 16 * 12 * 2 + 24 * 36 + 8 * 8 * 2, "decoded pixels"),
            ("MAX_INLINE_BYTES", inline_size, "inline URLs"),
            ("MAX_SVG_BYTES", len(renderer.compile_scene(scene, 0, True)[0]), "SVG exceeds"),
        ):
            with self.subTest(limit=key):
                with patch.object(renderer, key, boundary):
                    renderer.compile_scene(scene, 0, True)
                with patch.object(renderer, key, boundary - 1):
                    with self.assertRaisesRegex(ValueError, diagnostic):
                        renderer.compile_scene(scene, 0, True)
        chunk_bytes = len(renderer.scene_chunk(SOURCE)) - 12
        with patch.object(renderer, "MAX_METADATA_BYTES", chunk_bytes):
            renderer.scene_chunk(SOURCE)
        with patch.object(renderer, "MAX_METADATA_BYTES", chunk_bytes - 1):
            with self.assertRaisesRegex(ValueError, "metadata exceeds"):
                renderer.scene_chunk(SOURCE)
        file_id = file_ids[0]
        entry = scene["files"][file_id]
        payload = entry["dataURL"].split(",")[1]
        for key, boundary, diagnostic in (
            ("MAX_IMAGE_BYTES", len(base64.b64decode(payload)), "decoded asset exceeds"),
            ("MAX_BASE64_BYTES", len(payload), "Base64 payload exceeds"),
            ("MAX_IMAGE_EDGE", 16, "image dimensions"),
            ("MAX_IMAGE_PIXELS", 16 * 12, "image dimensions"),
        ):
            with self.subTest(limit=key):
                with patch.object(renderer, key, boundary):
                    renderer.decode_image(entry, file_id, "fixture")
                with patch.object(renderer, key, boundary - 1):
                    with self.assertRaisesRegex(ValueError, diagnostic):
                        renderer.decode_image(entry, file_id, "fixture")

    def test_invalid_cli_inputs_write_no_files(self) -> None:
        """Reject duplicate keys and malformed image records before either output."""
        scene = json.loads(SOURCE)
        paths = ["--svg", "out.svg", "--png", "out.png"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "invalid.excalidraw"
            with self.subTest(case="duplicate files key"):
                source.write_bytes(SOURCE.replace(b'"files": {', b'"files": {}, "files": {'))
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), str(source), *paths],
                    cwd=root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn("Duplicate JSON key", result.stderr)
            for changes, diagnostic in (
                ({"width": 0}, "positive width and height"),
                ({"scale": [2, 1]}, "image scale"),
                ({"crop": {}}, "image crop"),
                ({"status": "pending"}, "status is not saved"),
            ):
                original = scene["elements"][1]
                scene["elements"][1] = original | changes
                source.write_text(json.dumps(scene), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(SCRIPT), str(source), *paths],
                    cwd=root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(diagnostic, result.stderr)
                scene["elements"][1] = original
            self.assertFalse((root / "out.svg").exists())
            self.assertFalse((root / "out.png").exists())
            with source.open("wb") as stream:
                stream.truncate(renderer.MAX_SCENE_BYTES + 1)
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), *paths],
                cwd=root, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("Scene exceeds 8 MiB", result.stderr)

    def check_backend(self, backend: str) -> None:
        """Check real pixels using distinct image, frame, and background probes."""
        from PIL import Image

        # Use different padding values to verify that exact frame crops ignore both.
        with tempfile.TemporaryDirectory() as directory:
            svg_path = Path(directory) / "images.svg"
            png_path = svg_path.with_suffix(".png")
            # The extra 16× crop verifies a raster larger than a typical Word figure.
            cases = [(scale, frame, background) for scale in (1, 3)
                     for frame, background in (("frame", None), ("frame", "#ffffff"),
                                               ("frame", "#dbeafe80"), (None, None))]
            cases.append((16, "frame", "#ffffff"))
            resized = json.loads(SOURCE)
            resized["elements"][3]["width"] = 40
            resized_path = Path(directory) / "nonuniform.excalidraw"
            resized_path.write_text(json.dumps(resized), encoding="utf-8")
            for scale, frame, background in cases:
                with self.subTest(backend=backend, scale=scale, frame=frame, background=background):
                    source_path = resized_path if scale == 16 else SCENE
                    command = [
                        sys.executable, str(SCRIPT), str(source_path), "--svg", str(svg_path),
                        "--png", str(png_path), "--backend", backend, "--scale", str(scale),
                        "--padding", str(4 if scale == 1 else 9), "--embed-scene",
                    ]
                    if frame:
                        command += ["--frame", frame]
                    if backend == "chromium":
                        command += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]
                    command += ["--background", background] if background else ["--transparent"]
                    result = subprocess.run(command, capture_output=True, text=True, check=True)
                    self.assertIn(f"PNG backend: {backend}", result.stdout)
                    root = xml.fromstring(svg_path.read_bytes())
                    x, y, _, _ = map(float, root.attrib["viewBox"].split())
                    with Image.open(png_path) as png:
                        rgba = png.convert("RGBA")
                    self.assertEqual(recover_scene(png_path.read_bytes()), source_path.read_bytes())

                    def sample(px: float, py: float) -> tuple:
                        """Read the interior of a scene-coordinate probe."""
                        return rgba.getpixel((int((px - x) * scale), int((py - y) * scale)))

                    self.assertEqual(sample(8, 8), (240, 20, 30, 255))
                    self.assertEqual(sample(15, 10), (255, 240, 0, 255))
                    self.assertEqual(sample(37, 30), (20, 220, 60, 255))
                    if frame:
                        corner_alpha = {None: 0, "#ffffff": 255, "#dbeafe80": 128}
                        self.assertEqual(sample(0, 0)[3], corner_alpha[background])
                    self.assert_pixel(sample(80, 24), (240, 190, 25, 255), 4)
                    self.assert_pixel(sample(96, 50), (25, 140, 170, 255), 4)
                    if scale == 16:
                        self.assert_pixel(sample(107, 24), (240, 190, 25, 255), 4)
                    if not background:
                        self.assertEqual(sample(40, 5)[3], 0)
                        if frame:
                            self.assertEqual(sample(70 - 0.5 / scale, 24)[3], 0)
                        self.assert_pixel(sample(8, 31), (10, 40, 220, 128), 3)
                        self.assert_pixel(sample(82, 65), (240, 20, 30, 128), 3)
                        self.assert_pixel(sample(61, 56), (10, 40, 220, 64), 5)
                    elif background == "#dbeafe80":
                        self.assertEqual(rgba.getchannel("A").getextrema(), (128, 255))
                        self.assert_pixel(sample(8, 31), (80, 105, 231, 192), 4)
                    else:
                        self.assertEqual(rgba.getchannel("A").getextrema(), (255, 255))
                        self.assert_pixel(sample(8, 31), (132, 147, 237, 255), 3)
                    if frame:
                        self.assertEqual(rgba.size, (120 * scale, 88 * scale))
                    else:
                        self.assertEqual(sample(130, 8), (150, 80, 210, 255))
                        self.assertEqual(sample(-2, 8)[3], 0)
                        self.assertLess(x + rgba.width / scale, 155)

    def assert_pixel(self, actual: tuple, expected: tuple, tolerance: int) -> None:
        """Allow premultiplication and JPEG rounding, not geometry differences."""
        self.assertTrue(
            all(abs(a - b) <= tolerance for a, b in zip(actual, expected)),
            f"{actual} differs from {expected} by more than {tolerance}",
        )

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairosvg(self) -> None:
        """Run the image matrix with CairoSVG and no fallback."""
        self.check_backend("cairosvg")

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"), "Chromium unavailable")
    def test_chromium(self) -> None:
        """Run the image matrix with Chromium and no fallback."""
        self.check_backend("chromium")


def inline(prefix: str, raw: bytes) -> str:
    """Encode known test bytes as an inline asset without modifying them."""
    return f"{prefix},{base64.b64encode(raw).decode('ascii')}"


def recover_scene(png: bytes) -> bytes:
    """Recover bytes and verify the embedded chunk CRC independently."""
    size = struct.unpack_from(">I", png, 33)[0]
    chunk = png[37:41 + size]
    assert chunk.startswith(b"tEXtapplication/vnd.excalidraw+json\0")
    assert zlib.crc32(chunk) == struct.unpack_from(">I", png, 41 + size)[0]
    envelope = json.loads(chunk.split(b"\0", 1)[1])
    return zlib.decompress(envelope["encoded"].encode("latin-1"))
