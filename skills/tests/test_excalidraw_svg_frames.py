# ---------------------------------------------------------------------------
# Description   : Test Excalidraw SVG frame clipping and frame export
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Test frame styles, raster contrast, and unchanged clipping
#   2026-12-06 - Add frame membership and frame export regressions
# ---------------------------------------------------------------------------
"""Regression tests for axis-aligned Excalidraw frame rendering."""

#region IMPORTS
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
import zlib
#endregion

#region FIXTURES
ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "personal/design/excalidraw-svg/scripts/render_scene.py"
SCENE = Path(__file__).parent / "fixtures/excalidraw-svg-frame.excalidraw"
SPEC = importlib.util.spec_from_file_location("frame_renderer", SCRIPT)
renderer = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(renderer)
#endregion

#region TESTS
class FrameTests(unittest.TestCase):
    """Verify frame membership, clipping, output bounds, and diagnostics."""

    def setUp(self) -> None:
        """Load a scene with inside, crossing, and unrelated elements."""
        self.scene = json.loads(SCENE.read_text(encoding="utf-8"))

    def test_frame_svg_clips_children_in_scene_order(self) -> None:
        """Keep child clipping local and render frame labels and outlines."""
        markup, _, _ = renderer.compile_scene(self.scene, 12, True, {})
        root = xml.fromstring(markup)
        ns = {"s": renderer.SVG}
        self.assertEqual(len(root.findall(".//s:clipPath", ns)), 1)
        clipped = [node for node in root if "clip-path" in node.attrib]
        self.assertEqual(len(clipped), 2)
        self.assertIn(b"Service", markup)
        self.assertIn(b"#ff0000", markup)

    def test_selected_frame_uses_exact_frame_bounds(self) -> None:
        """Crop selected exports without unrelated elements, labels, or padding."""
        markup, width, height = renderer.compile_scene(self.scene, 50, True, {}, None, "frame-a")
        root = xml.fromstring(markup)
        self.assertEqual((width, height), (80, 90))
        self.assertEqual(root.attrib["viewBox"], "75 20 80 90")
        self.assertNotIn(b"Service", markup)
        self.assertNotIn(b"#ff0000", markup)
        self.assertIn(b"#00aa00", markup)

    def test_invalid_frame_scenes_fail_with_diagnostics(self) -> None:
        """Reject missing, nested, rotated, and disabled clipping cases."""
        invalid = json.loads(json.dumps(self.scene))
        invalid["elements"][1]["frameId"] = "missing"
        with self.assertRaisesRegex(ValueError, "missing visible frame"):
            renderer.compile_scene(invalid, 0, True, {})
        invalid = json.loads(json.dumps(self.scene))
        invalid["elements"][-1]["frameId"] = "frame-a"
        with self.assertRaisesRegex(ValueError, "nested frames"):
            renderer.compile_scene(invalid, 0, True, {})
        invalid = json.loads(json.dumps(self.scene))
        invalid["elements"][-1]["angle"] = 0.5
        with self.assertRaisesRegex(ValueError, "rotated frames"):
            renderer.compile_scene(invalid, 0, True, {})
        invalid = json.loads(json.dumps(self.scene))
        invalid["appState"]["frameRendering"] = {"clip": False}
        with self.assertRaisesRegex(ValueError, "Disabled frame clipping"):
            renderer.compile_scene(invalid, 0, True, {})
        with self.assertRaisesRegex(ValueError, "No visible frame"):
            renderer.compile_scene(self.scene, 0, True, {}, None, "missing")

    def test_hidden_children_do_not_expand_frame_bounds(self) -> None:
        """Fully clipped content cannot enlarge a whole-scene export."""
        scene = {"type": "excalidraw", "elements": [
            {"id": "hidden", "type": "rectangle", "frameId": "frame",
             "x": 10000, "y": 0, "width": 20, "height": 20, "roughness": 0},
            {"id": "frame", "type": "frame", "x": 0, "y": 0,
             "width": 100, "height": 60, "roughness": 0},
        ]}
        _, width, _ = renderer.compile_scene(scene, 0, True, {})
        self.assertLess(width, 110)
        markup, width, height = renderer.compile_scene(scene, 0, True, {}, None, "frame")
        self.assertEqual((width, height), (100, 60))
        self.assertIn(b"frame-clip-0", markup)

    def test_multiple_frames_and_frame_display_settings(self) -> None:
        """Keep frame clips independent and honor hidden labels and outlines."""
        scene = json.loads(json.dumps(self.scene))
        scene["appState"]["frameRendering"] = {"name": False, "outline": False}
        scene["elements"].append({"id": "second", "type": "frame", "x": 90, "y": 30,
                                  "width": 50, "height": 40, "roughness": 0, "name": "Other"})
        markup, _, _ = renderer.compile_scene(scene, 0, True, {})
        root = xml.fromstring(markup)
        self.assertEqual(len(root.findall(".//{http://www.w3.org/2000/svg}clipPath")), 2)
        self.assertNotIn(b"Service", markup)
        self.assertNotIn(b"Other", markup)
        self.assertIn(b"frame-clip-0", markup)
        self.assertIn(b"frame-clip-1", markup)

    def test_rotated_child_is_clipped_before_scene_bounds(self) -> None:
        """Retain a child's rotation inside its frame's clip wrapper."""
        scene = json.loads(json.dumps(self.scene))
        scene["elements"][1]["angle"] = 0.5
        markup, width, _ = renderer.compile_scene(scene, 0, True, {})
        root = xml.fromstring(markup)
        clipped = [node for node in root if "clip-path" in node.attrib]
        self.assertIn("rotate(28.", clipped[0][0].attrib["transform"])
        self.assertLess(width, 210)

    def test_frame_profiles_change_paint_not_clipping_or_elements(self) -> None:
        """Keep native scene and selection geometry independent of export styling."""
        native = renderer.FRAME_STYLES["native"]
        accessible = renderer.FRAME_STYLES["accessible"]
        original = json.dumps(self.scene)
        bare, _, _ = renderer.compile_scene(self.scene, 0, True, {})
        explicit, _, _ = renderer.compile_scene(self.scene, 0, True, {}, frame_style=native)
        styled, _, _ = renderer.compile_scene(self.scene, 0, True, {}, frame_style=accessible)
        self.assertEqual(bare, explicit)
        self.assertEqual(bare.replace(b"#bbbbbb", b"#64748b").replace(b"#999999", b"#475569"),
                         styled)
        for style in (native, accessible._replace(border_width=24, label_size=64)):
            selected, width, height = renderer.compile_scene(
                self.scene, 50, True, {}, frame_id="frame-a", frame_style=style,
            )
            self.assertEqual((width, height), (80, 90))
            self.assertNotIn(b"Service", selected)
            self.assertNotIn(style.border_color.encode(), selected)
        self.assertEqual(json.dumps(self.scene), original)

    def test_overrides_extend_bounds_and_respect_chrome_toggles(self) -> None:
        """Leave space for a bold, long label and thick paint, but not for hidden overrides."""
        frame = self.scene["elements"][-1]
        self.assertEqual(frame["type"], "frame")
        frame["name"] = "WWW and wide"
        scene = {"type": "excalidraw", "elements": [frame], "appState": {}}
        style = renderer.FRAME_STYLES["accessible"]._replace(
            border_width=24, label_size=36, label_weight=700, label_family="monospace",
        )
        default, width, height = renderer.compile_scene(scene, 0, True, {})
        markup, styled_width, styled_height = renderer.compile_scene(
            scene, 0, True, {}, frame_style=style,
        )
        self.assertGreater(styled_width, width)
        self.assertGreater(styled_height, height)
        self.assertIn(b'font-family="monospace" font-size="36"', markup)
        self.assertIn(b'font-weight="700"', markup)
        self.assertIn(b'stroke-width="24"', markup)
        self.assertEqual(xml.fromstring(default).find(".//{*}clipPath/{*}rect").attrib,
                         xml.fromstring(markup).find(".//{*}clipPath/{*}rect").attrib)
        scene["appState"]["frameRendering"] = {"name": False, "outline": False}
        self.assertEqual(renderer.compile_scene(scene, 0, True, {}),
                         renderer.compile_scene(scene, 0, True, {}, frame_style=style))

    def test_invalid_frame_controls_fail_before_output(self) -> None:
        """Reject transparent paint, invalid sizes, and styling injection."""
        invalid_controls = (
            ("--frame-border-color", "#11223344"),
            ("--frame-label-color", "url(example)"),
            ("--frame-border-width", "0"),
            ("--frame-label-size", "NaN"),
            ("--frame-label-weight", "900"),
            ("--frame-label-family", "url(example)"),
        )
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "frame.svg"
            for flag, value in invalid_controls:
                with self.subTest(flag=flag):
                    command = [sys.executable, str(SCRIPT), str(SCENE),
                               "--svg", str(output), flag, value]
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(flag, result.stderr)
                    self.assertFalse(output.exists())

    def test_frame_contrast_reports_canvas_only(self) -> None:
        """Keep known ratios separate from unknown publication backgrounds."""
        style = renderer.FRAME_STYLES["accessible"]
        reports = (
            ("#ffffff", ("4.76:1", "7.58:1")),
            ("#000000", ("below target 4.5:1",)),
            (None, ("contrast unverified",)),
            ("#ffffff80", ("contrast unverified",)),
        )
        for background, expected in reports:
            with self.subTest(background=background), contextlib.redirect_stdout(io.StringIO()) as out:
                renderer.report_frame_contrast(self.scene, style, "accessible", background)
                for text in expected:
                    self.assertIn(text, out.getvalue())

    def check_style_pixels(self, backend: str) -> None:
        """Measure solid stroke and label pixels against four canvas configurations."""
        from PIL import Image
        frame = self.scene["elements"][-1].copy()
        frame["name"] = "Wide WWW"
        scene = {"type": "excalidraw", "elements": [frame]}
        cases = (
            (["--background", "#ffffff"], (255, 255, 255, 255), True),
            (["--background", "#fef3c7"], (254, 243, 199, 255), True),
            (["--transparent"], (0, 0, 0, 0), False),
            (["--background", "#ffffff80"], (255, 255, 255, 128), False),
        )
        args = ["--backend", backend, "--scale", "3", "--padding", "6",
                "--frame-profile", "accessible", "--frame-border-width", "6",
                "--frame-label-size", "26", "--frame-label-weight", "700"]
        if backend == "chromium":
            args += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]

        # Check stable interior colors; rasterized edge pixels are antialiased.
        with tempfile.TemporaryDirectory() as directory:
            path, output = Path(directory) / "scene.excalidraw", Path(directory) / "style.png"
            raw = json.dumps(scene).encode("utf-8")
            path.write_bytes(raw)
            command = [sys.executable, str(SCRIPT), str(path), "--png", str(output),
                       "--embed-scene", *args]
            for options, expected_background, known in cases:
                with self.subTest(backend=backend, options=options):
                    result = subprocess.run(command + options, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    with Image.open(output) as image:
                        payload = json.loads(image.info["application/vnd.excalidraw+json"])
                        self.assertEqual(zlib.decompress(payload["encoded"].encode("latin-1")), raw)
                        rgba = image.convert("RGBA")
                    self.assertEqual(path.read_bytes(), raw)
                    backdrop = rgba.getpixel((0, 0))
                    self.assertEqual(backdrop, expected_background)
                    pixels = set(rgba.getdata())
                    for color, threshold in (((100, 116, 139), 3), ((71, 85, 105), 4.5)):
                        self.assertIn((*color, 255), pixels)
                        if known:
                            def luminance(rgb):
                                channels = [channel / 255 for channel in rgb]
                                return sum(
                                    weight * (value / 12.92 if value <= 0.04045
                                              else ((value + 0.055) / 1.055) ** 2.4)
                                    for value, weight in zip(channels, (0.2126, 0.7152, 0.0722))
                                )
                            self.assertGreaterEqual(
                                (luminance(backdrop[:3]) + 0.05) / (luminance(color) + 0.05),
                                threshold,
                            )
                    self.assertEqual("contrast unverified" in result.stdout, not known)

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairo_frame_style_pixels(self) -> None:
        """Validate contrast controls and export-only metadata through CairoSVG."""
        self.check_style_pixels("cairosvg")

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"), "Chromium unavailable")
    def test_chromium_frame_style_pixels(self) -> None:
        """Validate contrast controls and export-only metadata through Chromium."""
        self.check_style_pixels("chromium")

    def check_backend(self, backend: str) -> None:
        """Check visible clipped pixels and selected frame output dimensions."""
        from PIL import Image
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "frame.png"
            command = [sys.executable, str(SCRIPT), str(SCENE), "--png", str(output),
                       "--backend", backend, "--frame", "frame-a", "--transparent", "--scale", "2"]
            if backend == "chromium":
                command += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(output).convert("RGBA") as image:
                self.assertEqual(image.size, (160, 180))
                self.assertEqual(image.getpixel((0, 0))[3], 0)
                self.assertEqual(image.getpixel((10, 50))[:3], (0, 170, 0))
                self.assertEqual(image.getpixel((60, 100))[:3], (0, 0, 255))
                self.assertEqual(image.getpixel((100, 160))[3], 0)

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairo_frame_pixels(self) -> None:
        """Check frame clipping through CairoSVG."""
        self.check_backend("cairosvg")

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"), "Chromium unavailable")
    def test_chromium_frame_pixels(self) -> None:
        """Check frame clipping through Chromium."""
        self.check_backend("chromium")
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    unittest.main()
#endregion
