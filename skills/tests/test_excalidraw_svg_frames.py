# ---------------------------------------------------------------------------
# Description   : Test Excalidraw SVG frame clipping and frame export
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Add frame membership and frame export regressions
# ---------------------------------------------------------------------------
"""Regression tests for axis-aligned Excalidraw frame rendering."""

#region IMPORTS
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml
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
