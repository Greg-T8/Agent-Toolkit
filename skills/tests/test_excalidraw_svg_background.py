# ---------------------------------------------------------------------------
# Description   : Test SVG renderer background edges and hosted scene output
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Add hosted scene and fractional canvas regression tests
# ---------------------------------------------------------------------------
"""Exercise both PNG backends against the hosted acceptance scene."""

#region IMPORTS
import hashlib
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
SCENE = Path(__file__).parent / "fixtures/excalidraw-svg-hosted-1.3.52.excalidraw"
SCENE_HASH = "101fa00f7a79c43b54a11717819c9d8ba067c1761bc4c54738fa69c866d0e6f9"
#endregion

#region TESTS
class BackgroundTests(unittest.TestCase):
    """Test backend behavior using the unmodified hosted scene as input."""

    def run_backend_cases(self, backend: str) -> None:
        """Verify opaque and transparent PNGs at multiple fractional sizes."""
        from PIL import Image
        original = SCENE.read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(), SCENE_HASH)
        cases = [
            ("default", 1.5, None, None, False),
            ("scene", 0.5, "#d7e4f5", None, False),
            ("override", 1.5, "#d7e4f5", "#ce8351", False),
            ("white-3x", 3, None, "#ffffff", False),
            ("transparent", 3, None, None, True),
        ]
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            for name, scale, scene_color, override, transparent in cases:
                with self.subTest(backend=backend, case=name):
                    data = json.loads(original)
                    if scene_color:
                        data.setdefault("appState", {})["viewBackgroundColor"] = scene_color
                    else:
                        data.setdefault("appState", {}).pop("viewBackgroundColor", None)
                    source = folder / f"{name}.excalidraw"
                    source.write_text(json.dumps(data), encoding="utf-8")
                    svg = folder / f"{name}.svg"
                    output = folder / f"{name}.png"
                    command = [
                        sys.executable, str(SCRIPT), str(source), "--svg", str(svg),
                        "--png", str(output), "--backend", backend,
                        "--scale", str(scale), "--padding", "12", "--embed-scene",
                    ]
                    if backend == "chromium":
                        command += ["--browser", os.environ["EXCALIDRAW_SVG_TEST_BROWSER"]]
                    if transparent:
                        command.append("--transparent")
                    if override:
                        command += ["--background", override]
                    result = subprocess.run(command, capture_output=True, text=True, check=False)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(f"PNG backend: {backend}", result.stdout)
                    root = xml.parse(svg).getroot()
                    svg_width = float(root.attrib["width"])
                    svg_height = float(root.attrib["height"])
                    self.assertTrue(svg_width % 1 or svg_height % 1, "Expected fractional canvas")
                    markup = svg.read_text(encoding="utf-8")
                    self.assertIn("sans-serif", markup)
                    self.assertIn("monospace", markup)
                    with Image.open(output).convert("RGBA") as image:
                        self.assertEqual(image.size, (math.ceil(svg_width * scale),
                                                      math.ceil(svg_height * scale)))
                        alpha = image.getchannel("A")
                        if transparent:
                            self.assertEqual(image.getpixel((0, 0))[3], 0)
                            self.assertGreater(alpha.getextrema()[1], 0)
                            bounds = alpha.getbbox()
                            self.assertGreater((bounds[2] - bounds[0]) / image.width, 0.95)
                            self.assertGreater(bounds[0], 0)
                            self.assertLess(bounds[2], image.width)
                        else:
                            expected = override or scene_color or "#ffffff"
                            rgb = tuple(int(expected[index:index + 2], 16)
                                        for index in (1, 3, 5))
                            self.assertEqual(alpha.getextrema(), (255, 255))
                            for corner in ((0, 0), (image.width - 1, 0),
                                           (0, image.height - 1),
                                           (image.width - 1, image.height - 1)):
                                self.assertEqual(image.getpixel(corner), (*rgb, 255))
                    # Verify the embedded scene matches the exact source bytes.
                    png = output.read_bytes()
                    position = 8
                    recovered = None
                    while position < len(png):
                        length = struct.unpack(">I", png[position:position + 4])[0]
                        kind = png[position + 4:position + 8]
                        chunk = png[position + 8:position + 8 + length]
                        position += length + 12
                        if kind == b"tEXt" and chunk.startswith(b"application/vnd.excalidraw+json\0"):
                            envelope = json.loads(chunk.split(b"\0", 1)[1].decode("latin-1"))
                            recovered = zlib.decompress(envelope["encoded"].encode("latin-1"))
                            break
                    self.assertEqual(recovered, source.read_bytes())
        self.assertEqual(SCENE.read_bytes(), original)

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairosvg_background_matrix(self) -> None:
        """Check CairoSVG against the hosted opaque-edge regression."""
        self.run_backend_cases("cairosvg")

    @unittest.skipUnless(os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER"),
                         "Chromium test browser not selected")
    def test_chromium_background_matrix(self) -> None:
        """Ensure the same background contract holds for Chromium."""
        self.run_backend_cases("chromium")
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    unittest.main()
#endregion
