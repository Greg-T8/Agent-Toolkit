# ---------------------------------------------------------------------------
# Description   : Test independent Excalidraw SVG scene rendering
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Verify the restricted CairoSVG resource callback
#   2026-12-06 - Check opaque and translucent background resolution
#   2026-12-06 - Cover font selection, geometry, backgrounds, and release integrity
#   2026-12-06 - Initial version
# ---------------------------------------------------------------------------
"""Regression tests for the SVG renderer's supported and rejected scenes."""

#region IMPORTS
import importlib.util
import json
import math
import os
from pathlib import Path
import argparse
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as xml
import zlib
#endregion

#region FIXTURES
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "personal/design/excalidraw-svg/scripts/render_scene.py"
FIXTURE = Path(__file__).parent / "fixtures/excalidraw-svg-features.excalidraw"
SPEC = importlib.util.spec_from_file_location("svg_renderer", SCRIPT)
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)
#endregion

#region TESTS
class RendererTests(unittest.TestCase):
    """Check geometry, validation, fonts, and portable PNG metadata."""

    def setUp(self) -> None:
        """Load a representative scene for each independent regression."""
        self.scene = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_scene_contains_supported_vector_features(self) -> None:
        """Compile the representative scene with transparent output."""
        markup, width, height = renderer.compile_scene(self.scene, 24, True)
        root = xml.fromstring(markup)
        self.assertGreater(width, 450)
        self.assertGreater(height, 300)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertIn(b"stroke-dasharray", markup)
        self.assertIn(b"patternUnits", markup)
        self.assertIn(b" Q ", markup)
        self.assertIn(b"opacity=\"0.65\"", markup)
        self.assertIn(b"Nunito", markup)
        self.assertIn(b"Cascadia Code", markup)
        self.assertNotIn(b'fill="#ffffff"', markup)

    def test_rotated_bounds_include_shape_corners(self) -> None:
        """Ensure a rotated wide shape cannot be cropped at its corners."""
        element = {"type": "rectangle", "x": 0, "y": 0, "width": 100,
                   "height": 20, "angle": math.pi / 2, "strokeWidth": 2}
        left, top, right, bottom = renderer.element_bounds(element)
        self.assertLess(left, 40)
        self.assertGreater(right, 60)
        self.assertLess(top, -40)
        self.assertGreater(bottom, 60)

    def test_arrowhead_extent_is_inside_bounds(self) -> None:
        """Keep arrowheads visible even for short connector geometry."""
        element = {"type": "arrow", "x": 0, "y": 0, "width": 5,
                   "height": 0, "strokeWidth": 3, "points": [[0, 0], [5, 0]],
                   "endArrowhead": "triangle"}
        left, top, right, bottom = renderer.element_bounds(element)
        self.assertLess(left, -7)
        self.assertGreater(right, 5)
        self.assertLess(top, -5)
        self.assertGreater(bottom, 5)

    def test_text_bounds_allow_room_for_font_substitution(self) -> None:
        """Reserve extra space around labels when font metrics differ."""
        element = {"type": "text", "x": 10, "y": 20, "width": 40,
                   "height": 20, "fontSize": 16, "text": "Long label"}
        left, top, right, bottom = renderer.element_bounds(element)
        self.assertLess(left, 10)
        self.assertGreater(right, 50)
        self.assertLess(top, 20)
        self.assertGreater(bottom, 40)

    def test_unsupported_features_are_rejected(self) -> None:
        """Do not omit images, roughness, or unknown arrowheads."""
        for change in ({"type": "image"}, {"roughness": 1},
                       {"endArrowhead": "crowfoot_many"},
                       {"unsupportedEffect": "blur"}):
            element = dict(self.scene["elements"][3], **change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                renderer.validate_element(element)

    def test_font_substitution_is_reported(self) -> None:
        """Disclose a fontconfig substitution instead of claiming a match."""
        result = unittest.mock.Mock(returncode=0, stdout="Noto Sans|/fonts/noto.ttf|")
        with patch.object(renderer.shutil, "which", return_value="fc-match"), \
             patch.object(renderer.subprocess, "run", return_value=result), \
             patch.object(renderer.Path, "is_file", return_value=True):
            self.assertIn("substituted -> Noto Sans", renderer.resolve_font(6))

    def test_monospace_selection_rejects_proportional_substitute(self) -> None:
        """Do not choose fontconfig's proportional fallback for code."""
        results = [unittest.mock.Mock(returncode=0, stdout="Noto Sans|/fonts/noto.ttf|")]
        results += [unittest.mock.Mock(returncode=0, stdout="Noto Sans|/fonts/noto.ttf|")]
        results += [unittest.mock.Mock(returncode=0, stdout="DejaVu Sans Mono|/fonts/mono.ttf|100")]
        with patch.object(renderer.shutil, "which", return_value="fc-match"), \
             patch.object(renderer.subprocess, "run", side_effect=results), \
             patch.object(renderer.Path, "is_file", return_value=True):
            choice = renderer.choose_font(3)
        self.assertEqual(choice["selected"], "DejaVu Sans Mono")
        self.assertIn("backend use unverified", choice["diagnostic"])

    def test_curves_use_actual_quadratic_extrema(self) -> None:
        """Control points do not inflate the visible curve's bounding box."""
        points = [(0, 0), (100, 100), (200, 0)]
        extrema = renderer.connector_extrema(points, True)
        self.assertLess(max(point[1] for point in extrema), 100)
        self.assertGreater(max(point[1] for point in extrema), 50)

    def test_padding_and_text_do_not_inflate_canvas(self) -> None:
        """Long lines in wide recorded boxes must not get heuristic outer margins."""
        scene = {"type": "excalidraw", "elements": [
            {"type": "text", "id": "label", "x": 0, "y": 0,
             "width": 500, "height": 30, "fontSize": 20,
             "fontFamily": 6, "text": "a" * 80},
        ]}
        fonts = {6: {"selected": "sans-serif", "path": None}}
        _, width, _ = renderer.compile_scene(scene, 10, True, fonts)
        self.assertEqual(width, 524)
        _, padded, _ = renderer.compile_scene(scene, 20, True, fonts)
        self.assertEqual(padded - width, 20)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow is unavailable")
    def test_text_metrics_respect_horizontal_alignment(self) -> None:
        """Measure actual glyph extents around each scene text anchor."""
        from PIL import ImageFont
        fake_font = unittest.mock.Mock()
        fake_font.getlength.return_value = 160
        fake_font.getbbox.return_value = (0, -40, 160, 0)
        element = {"x": 10, "y": 20, "width": 200, "height": 20,
                   "fontSize": 20, "text": "Label", "fontFamily": 6}
        fonts = {6: {"path": "font.ttf"}}
        with patch.object(ImageFont, "truetype", return_value=fake_font):
            left = renderer.text_bounds(dict(element, textAlign="left"), fonts)
            center = renderer.text_bounds(dict(element, textAlign="center"), fonts)
            right = renderer.text_bounds(dict(element, textAlign="right"), fonts)
        self.assertEqual((left[0], center[0], right[0]), (10, 90, 170))
        self.assertEqual((left[2], center[2], right[2]), (40, 40, 40))

    def test_explicit_background_and_transparency(self) -> None:
        """Select a white Word background independently from scene settings."""
        self.scene["appState"]["viewBackgroundColor"] = "#123456"
        markup, _, _ = renderer.compile_scene(self.scene, 0, False, {}, "#ffffff")
        self.assertIn(b'fill="#ffffff"', markup)
        self.assertNotIn(b'fill="#123456"', markup)
        transparent, _, _ = renderer.compile_scene(self.scene, 0, True, {})
        self.assertNotIn(b'fill="#ffffff"', transparent)

    def test_alpha_color_normalization(self) -> None:
        """Preserve zero, intermediate, and full alpha in short and long hex."""
        for color, rgb, alpha in (("#1230", "#112233", 0),
                                  ("#1238", "#112233", 136 / 255),
                                  ("#123f", "#112233", 1),
                                  ("#11223300", "#112233", 0),
                                  ("#11223380", "#112233", 128 / 255),
                                  ("#112233ff", "#112233", 1)):
            with self.subTest(color=color):
                self.assertEqual(renderer.split_hex_alpha(color), (rgb, alpha))

    def test_cairo_paints_only_generated_background_on_surface(self) -> None:
        """Avoid double compositing while retaining ordinary scene rectangles."""
        library = unittest.mock.Mock(__version__="test")
        surface = unittest.mock.Mock()
        surface.PNGSurface.convert.return_value = b"png"
        args = argparse.Namespace(backend="cairosvg")
        markup = (b'<svg xmlns="http://www.w3.org/2000/svg">'
                  b'<rect data-excalidraw-svg-canvas="true" fill="#112233"/>'
                  b'<rect id="scene-rectangle" fill="red"/></svg>')
        with patch.dict(sys.modules, {"cairosvg": library, "cairosvg.surface": surface}):
            for color in ("#112233", None, "#11223380"):
                with self.subTest(color=color):
                    renderer.rasterize(markup, 20, 10, args, color)
                    options = surface.PNGSurface.convert.call_args.kwargs
                    with self.assertRaisesRegex(ValueError, "unapproved resource"):
                        options["url_fetcher"]("https://example.invalid/asset.png", "image/*")
                    if color == "#112233":
                        self.assertEqual(options["background_color"], color)
                    elif color is None:
                        self.assertNotIn("background_color", options)
                    else:
                        self.assertEqual(options["background_color"],
                                         f"rgba(17,34,51,{128 / 255})")
                    if color is not None:
                        self.assertNotIn(b"data-excalidraw-svg-canvas", options["bytestring"])
                        self.assertIn(b"scene-rectangle", options["bytestring"])

    def test_release_integrity_rejects_altered_compiler(self) -> None:
        """A modified staged compiler must not match the packaged manifest."""
        import hashlib
        with tempfile.TemporaryDirectory() as directory:
            compiler = Path(directory) / "render_scene.py"
            compiler.write_bytes(b"original")
            manifest = {"agent_toolkit_version": "1", "skill_version": "1",
                        "compiler": {"bytes": 8, "sha256": hashlib.sha256(b"original").hexdigest()}}
            compiler.with_name("release-manifest.json").write_text(json.dumps(manifest))
            renderer.verify_release(compiler)
            compiler.write_bytes(b"altered!")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                renderer.verify_release(compiler)

    def test_staged_compiler_rejects_alteration_before_render(self) -> None:
        """Reject staged source when its packaged hash no longer matches."""
        with tempfile.TemporaryDirectory() as directory:
            compiler = Path(directory) / "render_scene.py"
            compiler.write_bytes(SCRIPT.read_bytes() + b"\n# altered\n")
            compiler.with_name("release-manifest.json").write_bytes(
                SCRIPT.with_name("release-manifest.json").read_bytes()
            )
            result = subprocess.run(
                [sys.executable, str(compiler), "--help"],
                capture_output=True, text=True, check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Release verification failed", result.stderr)

    def test_packaged_manifest_matches_current_release(self) -> None:
        """Keep the compiler checksum and bundle release version synchronized."""
        manifest = json.loads(SCRIPT.with_name("release-manifest.json").read_text())
        bundle = json.loads((ROOT / "bundles/agent-toolkit/agent-toolkit.json").read_text())
        self.assertEqual(manifest["agent_toolkit_version"], bundle["version"])
        renderer.verify_release(SCRIPT)

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"),
                         "CairoSVG is not installed in this interpreter")
    def test_cairosvg_output_has_alpha(self) -> None:
        """Use the selected CairoSVG backend to render a transparent scene."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "cairo.png"
            result = subprocess.run([
                sys.executable, str(SCRIPT), str(FIXTURE), "--png", str(output),
                "--backend", "cairosvg", "--transparent",
            ], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PNG backend: cairosvg", result.stdout)
            with Image.open(output) as image:
                self.assertEqual(image.mode, "RGBA")
                self.assertEqual(image.getpixel((0, 0))[3], 0)
                self.assertGreater(image.getchannel("A").getextrema()[1], 0)
                left, top, right, bottom = image.getchannel("A").getbbox()
                self.assertGreater(left, 0)
                self.assertGreater(top, 0)
                self.assertLess(right, image.width)
                self.assertLess(bottom, image.height)

    def test_png_scene_chunk_round_trips(self) -> None:
        """Recover the exact source bytes from the inserted PNG text chunk."""
        source = FIXTURE.read_bytes()
        header = b"\x00\x00\x00\x0dIHDR" + b"\0" * 13 + b"\0" * 4
        image = renderer.embed_scene(renderer.PNG_SIGNATURE + header, source)
        start = len(renderer.PNG_SIGNATURE) + len(header)
        length = struct.unpack(">I", image[start:start + 4])[0]
        self.assertEqual(image[start + 4:start + 8], b"tEXt")
        content = image[start + 8:start + 8 + length]
        keyword, envelope = content.split(b"\0", 1)
        self.assertEqual(keyword, b"application/vnd.excalidraw+json")
        data = json.loads(envelope.decode("latin-1"))
        self.assertEqual(zlib.decompress(data["encoded"].encode("latin-1")), source)
        checksum = struct.unpack(">I", image[start + 8 + length:start + 12 + length])[0]
        self.assertEqual(checksum, zlib.crc32(b"tEXt" + content) & 0xffffffff)

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"),
                         "Set EXCALIDRAW_SVG_TEST_BROWSER to test installed Chromium")
    def test_chromium_output_is_transparent_and_preserves_source(self) -> None:
        """Rasterize a real scene and inspect its alpha and pixel dimensions."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.png"
            original = FIXTURE.read_bytes()
            result = subprocess.run([
                sys.executable, str(SCRIPT), str(FIXTURE), "--png", str(output),
                "--transparent", "--scale", "2", "--browser",
                os.environ["EXCALIDRAW_SVG_TEST_BROWSER"], "--embed-scene",
            ], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("PNG backend: chromium", result.stdout)
            self.assertEqual(FIXTURE.read_bytes(), original)
            with Image.open(output) as image:
                self.assertEqual(image.mode, "RGBA")
                self.assertGreater(image.width, 900)
                self.assertGreater(image.height, 600)
                self.assertEqual(image.getpixel((0, 0))[3], 0)
                self.assertGreater(image.getchannel("A").getextrema()[1], 0)
                left, top, right, bottom = image.getchannel("A").getbbox()
                self.assertGreater(left, 0)
                self.assertGreater(top, 0)
                self.assertLess(right, image.width)
                self.assertLess(bottom, image.height)

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"),
                         "Set EXCALIDRAW_SVG_TEST_BROWSER to test installed Chromium")
    def test_chromium_opaque_background_fills_fractional_viewbox(self) -> None:
        """Avoid transparent seams caused by fractional SVG canvas dimensions."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "white.png"
            result = subprocess.run([
                sys.executable, str(SCRIPT), str(FIXTURE), "--png", str(output),
                "--background", "#ffffff", "--scale", "2", "--browser",
                os.environ["EXCALIDRAW_SVG_TEST_BROWSER"],
            ], capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(output).convert("RGBA") as image:
                self.assertEqual(image.getchannel("A").getextrema(), (255, 255))
                self.assertEqual(image.getpixel((0, 0)), (255, 255, 255, 255))
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    unittest.main()
#endregion
