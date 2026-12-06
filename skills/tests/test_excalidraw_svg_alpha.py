# ---------------------------------------------------------------------------
# Description   : Verify translucent SVG and PNG compositing across backends
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Add hosted alpha and surface coverage regressions
# ---------------------------------------------------------------------------
"""Regression tests for fractional canvas backgrounds and alpha colors."""

#region IMPORTS
import importlib.util
import json
import math
import os
from pathlib import Path
import struct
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
HOSTED = Path(__file__).parent / "fixtures/excalidraw-svg-hosted-1.1.1.excalidraw"
#endregion

#region TESTS
class AlphaTests(unittest.TestCase):
    """Check source-over compositing without raster post-processing."""

    def check_backend(self, backend: str) -> None:
        """Render color cases at two scales and inspect SVG and every edge."""
        from PIL import Image
        scene = {"type": "excalidraw", "appState": {}, "elements": [{
            "id": "ordinary-rectangle", "type": "rectangle", "x": 40.25, "y": 40.5,
            "width": 80.2, "height": 60.3, "roughness": 0, "opacity": 50,
            "strokeColor": "#00000000", "backgroundColor": "#ff000080",
            "strokeWidth": 1, "fillStyle": "solid",
        }]}
        colors = [("#dbeafe00", (219, 234, 254), 0),
                  ("#dbeafe80", (219, 234, 254), 128),
                  ("#dbeafeff", (219, 234, 254), 255),
                  ("#def0", (221, 238, 255), 0),
                  ("#def8", (221, 238, 255), 136),
                  ("#deff", (221, 238, 255), 255)]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "scene.excalidraw"
            source.write_text(json.dumps(scene), encoding="utf-8")
            for scale in (1, 3):
                for color, rgb, expected_alpha in colors:
                    with self.subTest(backend=backend, scale=scale, background=color):
                        svg = folder / "scene.svg"
                        png = folder / "scene.png"
                        command = [sys.executable, str(SCRIPT), str(source),
                                   "--svg", str(svg), "--png", str(png),
                                   "--backend", backend, "--padding", "12",
                                   "--scale", str(scale), "--background", color]
                        if backend == "chromium":
                            command += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]
                        result = subprocess.run(command, capture_output=True, text=True)
                        self.assertEqual(result.returncode, 0, result.stderr)
                        root = xml.parse(svg).getroot()
                        namespace = {"s": "http://www.w3.org/2000/svg"}
                        canvas = root.find("s:rect", namespace)
                        self.assertEqual(canvas.attrib["fill"], "#%02x%02x%02x" % rgb)
                        self.assertAlmostEqual(float(canvas.attrib["fill-opacity"]), expected_alpha / 255)
                        shape = root.find("s:g/s:rect", namespace)
                        self.assertEqual(shape.attrib["fill"], "#ff0000")
                        self.assertAlmostEqual(float(shape.attrib["fill-opacity"]), 128 / 255)
                        self.assertEqual(shape.attrib["stroke-opacity"], "0.0")
                        with Image.open(png).convert("RGBA") as image:
                            width = math.ceil(float(root.attrib["width"]) * scale)
                            height = math.ceil(float(root.attrib["height"]) * scale)
                            self.assertEqual(image.size, (width, height))
                            alpha = image.getchannel("A")
                            for edge in (alpha.crop((0, 0, width, 1)),
                                         alpha.crop((0, height - 1, width, height)),
                                         alpha.crop((0, 0, 1, height)),
                                         alpha.crop((width - 1, 0, width, height))):
                                self.assertEqual(edge.getextrema(), (expected_alpha, expected_alpha))
                            if expected_alpha:
                                for actual, wanted in zip(image.getpixel((0, 0))[:3], rgb):
                                    self.assertLessEqual(abs(actual - wanted), 2)
                            if color == "#dbeafe80":
                                view = [float(value) for value in root.attrib["viewBox"].split()]
                                pixel = image.getpixel((int((80 - view[0]) * scale),
                                                        int((70 - view[1]) * scale)))
                                source_alpha = (128 / 255) * 0.5
                                background_alpha = 128 / 255
                                combined = source_alpha + background_alpha * (1 - source_alpha)
                                self.assertLessEqual(abs(pixel[3] - round(combined * 255)), 2)
                                for index, channel in enumerate((255, 0, 0)):
                                    expected = (channel * source_alpha + rgb[index] * background_alpha
                                                * (1 - source_alpha)) / combined
                                    self.assertLessEqual(abs(pixel[index] - expected), 3)
            # Repeat the reported failure using the exact hosted scene and metadata.
            for scale in (1, 3):
                png = folder / f"hosted-{scale}.png"
                command = [sys.executable, str(SCRIPT), str(HOSTED), "--png", str(png),
                           "--backend", backend, "--padding", "12", "--scale", str(scale),
                           "--background", "#dbeafe80", "--embed-scene"]
                if backend == "chromium":
                    command += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]
                result = subprocess.run(command, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                with Image.open(png).convert("RGBA") as image:
                    alpha = image.getchannel("A")
                    self.assertGreaterEqual(alpha.getextrema()[0], 128)
                    for point in ((0, 0), (image.width - 1, 0),
                                  (0, image.height - 1), (image.width - 1, image.height - 1)):
                        self.assertEqual(image.getpixel(point)[3], 128)
                data = png.read_bytes()
                length = struct.unpack(">I", data[33:37])[0]
                self.assertEqual(data[37:41], b"tEXt")
                envelope = json.loads(data[41:41 + length].split(b"\0", 1)[1])
                self.assertEqual(zlib.decompress(envelope["encoded"].encode("latin-1")),
                                 HOSTED.read_bytes())

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairosvg_alpha(self) -> None:
        """Verify CairoSVG draws translucent surfaces exactly once."""
        self.check_backend("cairosvg")

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"), "Chromium unavailable")
    def test_chromium_alpha(self) -> None:
        """Verify Chromium preserves the same SVG compositing contract."""
        self.check_backend("chromium")
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    unittest.main()
#endregion
