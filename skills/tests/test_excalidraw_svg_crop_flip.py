# ---------------------------------------------------------------------------
# Description   : Verify Excalidraw image crops and flips against fixed probes
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-07
# Revision History:
#   2026-12-07 - Initial version
# ---------------------------------------------------------------------------
"""Compare crop and flip output with independent pixels and the Full exporter."""

#region IMPORTS
import base64
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml

from test_excalidraw_svg import SCRIPT, renderer
from test_excalidraw_svg_images import HAS_PILLOW, recover_scene
#endregion

#region CONSTANTS
FIXTURES = SCRIPT.parents[1] / "references/crop-flip"
ASSETS = Path(__file__).parent / "fixtures/excalidraw-svg-crop-flip"
ORACLE = json.loads((FIXTURES / "expected.json").read_bytes())
FULL = SCRIPT.parents[2] / "excalidraw-full/scripts/render-excalidraw.mjs"
BROWSER = os.environ.get("EXCALIDRAW_SVG_TEST_BROWSER")
SVG = f"{{{renderer.SVG}}}"
HREF = f"{{{renderer.XLINK}}}href"
#endregion


@unittest.skipUnless(HAS_PILLOW, "Pillow unavailable")
class CropFlipTests(unittest.TestCase):
    """Check the approved image matrix, edge sampling, and fail-closed behavior."""

    def test_self_contained_svg_retains_original_bytes(self) -> None:
        """Pin fixtures, verify every image, and resolve only internal clip IDs."""
        for name, recorded in ORACLE["inventory"].items():
            directory = FIXTURES if name.endswith(".excalidraw") else ASSETS
            raw = (directory / name).read_bytes()
            self.assertEqual((len(raw), hashlib.sha256(raw).hexdigest()),
                             (recorded["bytes"], recorded["sha256"]))
        source = (FIXTURES / "transform-matrix.excalidraw").read_bytes()
        scene = json.loads(source)
        markup, _, _ = renderer.compile_scene(scene, 0, True)
        self.assertEqual(scene, json.loads(source))
        root = xml.fromstring(markup)
        images = root.findall(f".//{SVG}image")
        clips = {node.get("id") for node in root.findall(f".//{SVG}clipPath")}
        self.assertEqual(len(images), 13)
        self.assertEqual(len(clips), 13)
        for node, element in zip(images, scene["elements"]):
            self.assertEqual(node.get(HREF), scene["files"][element["fileId"]]["dataURL"])
            kind, payload = node.get(HREF).split(",", 1)
            asset = "asymmetric-rgb.jpg" if kind == "data:image/jpeg;base64" else (
                "asymmetric-rgba.png"
            )
            self.assertEqual(base64.b64decode(payload), (ASSETS / asset).read_bytes())
        references = [
            node.get("clip-path") for node in root.iter() if "clip-path" in node.attrib
        ]
        self.assertCountEqual(references, [f"url(#{clip})" for clip in clips])

    def test_rounded_frame_visibility(self) -> None:
        """Omit images that overlap the frame AABB but not its rounded clip."""
        scene = json.loads((FIXTURES / "frame-layering.excalidraw").read_bytes())
        frame = scene["elements"][0]
        corner = scene["elements"][3] | {"width": 2, "height": 2}
        rotated = corner | {
            "x": -13, "y": -1.25, "width": 24, "height": 0.5, "angle": -math.pi / 4,
        }
        for element in (corner, rotated):
            scene["elements"] = [frame, element]
            for selected in (None, frame["id"]):
                markup, width, height = renderer.compile_scene(
                    scene, 0, True, frame_id=selected,
                )
                self.assertEqual(xml.fromstring(markup).findall(f".//{SVG}image"), [])
                if selected:
                    self.assertEqual((width, height), (96, 76))

    def test_invalid_off_frame_transforms_leave_no_outputs(self) -> None:
        """Validate off-frame transforms before opening either CLI destination."""
        scene = json.loads((FIXTURES / "frame-layering.excalidraw").read_bytes())
        off_frame = scene["elements"][-1]
        crop = off_frame["crop"]
        cases = [
            ({"scale": sign_pair}, "image scale")
            for sign_pair in (None, [1], [True, 1], [0, -1], [1, 1.01], [math.inf, 1])
        ] + [
            ({"crop": value}, diagnostic)
            for value, diagnostic in (
                ([], "image crop"), ({}, "image crop"),
                (crop | {"naturalWidth": 79}, "must match decoded size"),
                (crop | {"naturalHeight": True}, "expected a finite number"),
                (crop | {"x": -1}, "outside source"),
                (crop | {"height": 0}, "outside source"),
                (crop | {"y": 56}, "outside source"),
                (crop | {"width": 72.00000001}, "outside source"),
                (crop | {"x": math.nan}, "expected a finite number"),
                (crop | {"width": 5e-324}, "crop projection"),
            )
        ]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "invalid.excalidraw"
            for changes, diagnostic in cases:
                scene["elements"][-1] = off_frame | changes
                source.write_text(json.dumps(scene), encoding="utf-8")
                for backend in ("chromium", "cairosvg"):
                    with self.subTest(changes=changes, backend=backend):
                        result = subprocess.run(
                            [sys.executable, str(SCRIPT), str(source), "--frame", "frame",
                             "--svg", "out.svg", "--png", "out.png", "--backend", backend],
                            cwd=root, capture_output=True, text=True, check=False,
                        )
                        self.assertEqual(result.returncode, 1, result.stderr)
                        self.assertIn("nonmember", result.stderr)
                        self.assertIn(diagnostic, result.stderr)
                        self.assertFalse((root / "out.svg").exists())
                        self.assertFalse((root / "out.png").exists())

    def test_clamps_only_source_roundoff(self) -> None:
        """Accept a crop ending microscopically beyond the intrinsic image edge."""
        scene = json.loads((FIXTURES / "tight-bounds.excalidraw").read_bytes())
        crop = scene["elements"][0]["crop"]
        remaining = crop["naturalWidth"] - crop["x"]
        crop["width"] = remaining
        exact = renderer.compile_scene(scene, 0, True)
        crop["width"] += math.ulp(remaining)
        self.assertEqual(renderer.compile_scene(scene, 0, True), exact)

    @unittest.skipUnless(BROWSER, "Chromium unavailable")
    def test_chromium(self) -> None:
        """Exercise the 1× and 3× feature matrix on Chromium."""
        self.check_backend("chromium")

    @unittest.skipUnless(importlib.util.find_spec("cairosvg"), "CairoSVG unavailable")
    def test_cairosvg(self) -> None:
        """Exercise the same 1× and 3× feature matrix on CairoSVG."""
        self.check_backend("cairosvg")

    def check_backend(self, backend: str) -> None:
        """Check matrix pixels, frame composition, bounds, and editable bytes."""
        from PIL import Image

        # Render the original inputs without rewriting scene geometry or assets.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for scale in (1, 3):
                with self.subTest(backend=backend, scale=scale):
                    matrix = FIXTURES / "transform-matrix.excalidraw"
                    view, pixels = self.render(root, matrix, backend, scale)
                    for probe in ORACLE["transform_matrix_probes"]:
                        self.assert_pixel(
                            sample(pixels, view, probe["scene_xy"]),
                            probe["rgba_on_transparent"], probe["channel_tolerance"],
                            (probe["element"], probe["marker"]),
                        )
                    tight = FIXTURES / "tight-bounds.excalidraw"
                    bounds = ORACLE["tight_bounds_zero_padding"]
                    view, pixels = self.render(root, tight, backend, scale)
                    for dimension, expected in zip(view[2:], bounds["viewBox_dimensions"]):
                        self.assertAlmostEqual(dimension, expected)
                    self.assertEqual(list(pixels.size), bounds[f"raster_at_{scale}x"])
                    padded, pixels = self.render(
                        root, tight, backend, scale, padding=4, embed=True,
                    )
                    self.assertEqual(padded, (view[0] - 4, view[1] - 4,
                                              view[2] + 8, view[3] + 8))
                    self.assertEqual(pixels.getpixel((0, 0))[3], 0)
                    frame = FIXTURES / "frame-layering.excalidraw"
                    selection = ORACLE["selected_frame_zero_or_nonzero_padding"]
                    view, pixels = self.render(
                        root, frame, backend, scale, padding=9, frame="frame", embed=True,
                    )
                    self.assertEqual(list(view), selection["viewBox"])
                    self.assertEqual(list(pixels.size), selection[f"raster_at_{scale}x"])
                    self.assertNotIn(b"<text", (root / "candidate.svg").read_bytes())
                    for probe in selection["probes_on_transparent"]:
                        self.assert_pixel(sample(pixels, view, probe["xy"]),
                                          probe["rgba"], 0, probe["purpose"])
                    # Composite the 50%-opaque rotated member over the base shape.
                    for index in (0, 2):
                        probe = selection["rotated_member_source_probes"][index]
                        red, green, blue, _ = probe["source_rgba"]
                        layer = Image.new("RGBA", (1, 1), (red, green, blue, 128))
                        base = Image.new("RGBA", (1, 1), (32, 48, 96, 255))
                        expected = Image.alpha_composite(base, layer).getpixel((0, 0))
                        self.assert_pixel(sample(pixels, view, probe["scene_xy"]),
                                          expected, 4, "rotated member opacity")
                    # Outside the selected frame, the JPEG nonmember is still visible.
                    view, pixels = self.render(root, frame, backend, scale)
                    self.assert_pixel(sample(pixels, view, (94, 65)),
                                      (237, 29, 52, 255), 10, "whole-scene nonmember")
                    for color, expected_alpha in (("#ffffff", 255), ("#dbeafe80", 128)):
                        view, pixels = self.render(
                            root, frame, backend, scale, padding=4, background=color,
                        )
                        self.assertEqual(pixels.getpixel((0, 0))[3], expected_alpha)
                        self.assert_pixel(sample(pixels, view, (40, 38)),
                                          (238, 221, 34, 255), 0, "shape above image")

    @unittest.skipUnless(BROWSER and os.environ.get("EXCALIDRAW_SVG_TEST_FULL"),
                         "Native Full comparison not enabled")
    def test_native_reference(self) -> None:
        """Use the unchanged Full exporter for the matrix and high-contrast edges."""
        backends = ["chromium"]
        if importlib.util.find_spec("cairosvg"):
            backends.append("cairosvg")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            matrix = FIXTURES / "transform-matrix.excalidraw"
            native_matrix = self.render_full(root, matrix, 0)
            tight = FIXTURES / "tight-bounds.excalidraw"
            self.assertEqual(self.render_full(root, tight, 0).size, (296, 241))
            # Use a source crop whose left and right edges border contrasting pixels.
            edge = root / "edge.excalidraw"
            scene = json.loads(matrix.read_bytes())
            scene["elements"] = [scene["elements"][0] | {
                "x": 0, "y": 0, "width": 48, "height": 48,
                "crop": {"x": 11, "y": 12, "width": 11, "height": 8,
                         "naturalWidth": 80, "naturalHeight": 56},
            }]
            edge.write_text(json.dumps(scene), encoding="utf-8")
            native_edge = self.render_full(root, edge, 4)
            # Require the same self-contained SVG regardless of PNG backend.
            matrix_markup, edge_markup = None, None
            svg = root / "candidate.svg"
            for backend in backends:
                with self.subTest(backend=backend):
                    view, actual = self.render(root, matrix, backend, 3)
                    markup = svg.read_bytes()
                    if matrix_markup is not None:
                        self.assertEqual(markup, matrix_markup)
                    matrix_markup = markup
                    self.assertEqual(actual.size, native_matrix.size)
                    for probe in ORACLE["transform_matrix_probes"]:
                        self.assert_pixel(
                            sample(actual, view, probe["scene_xy"]),
                            sample(native_matrix, view, probe["scene_xy"]),
                            probe["channel_tolerance"], (probe["element"], probe["marker"]),
                        )
                    _, actual = self.render(root, edge, backend, 3, padding=4)
                    markup = svg.read_bytes()
                    if edge_markup is not None:
                        self.assertEqual(markup, edge_markup)
                    edge_markup = markup
                    self.assertEqual(actual.size, native_edge.size)
                    # Match both interpolation ramps and keep alpha inside the viewport.
                    for x in range(actual.width):
                        self.assert_pixel(
                            actual.getpixel((x, 80)), native_edge.getpixel((x, 80)),
                            4, ("crop edge", x),
                        )
                    self.assertEqual(
                        actual.getchannel("A").getbbox(), (12, 12, 156, 156),
                    )

    def render(
        self, root: Path, source: Path, backend: str, scale: int, *,
        padding: int = 0, frame: str | None = None, embed: bool = False,
        background: str | None = None,
    ) -> tuple:
        """Run the released CLI and read pixels using its serialized viewBox."""
        from PIL import Image

        # Pass one backend and fail rather than substituting another.
        svg, png = root / "candidate.svg", root / "candidate.png"
        cmd = [sys.executable, str(SCRIPT), str(source), "--svg", str(svg),
               "--png", str(png), "--backend", backend, "--scale", str(scale),
               "--padding", str(padding)]
        cmd += ["--transparent"] if background is None else ["--background", background]
        if backend == "chromium":
            cmd += ["--browser", BROWSER]
        if frame is not None:
            cmd += ["--frame", frame]
        if embed:
            cmd += ["--embed-scene"]
        source_bytes = source.read_bytes()
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"PNG backend: {backend}", result.stdout)
        self.assertEqual(source.read_bytes(), source_bytes)
        if embed:
            self.assertEqual(recover_scene(png.read_bytes()), source_bytes)
        view = tuple(map(float, xml.parse(svg).getroot().attrib["viewBox"].split()))
        with Image.open(png) as image:
            return view, image.convert("RGBA")

    def render_full(self, root: Path, scene: Path, padding: int) -> object:
        """Use the installed native exporter with the same Chromium executable."""
        from PIL import Image

        # Keep the official program and its input unchanged.
        png = root / "native.png"
        cmd = ["node", str(FULL), str(scene), "--output", str(png),
               "--scale", "3", "--padding", str(padding), "--transparent",
               "--browser", BROWSER]
        result = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Native Excalidraw 0.18.1", result.stdout)
        with Image.open(png) as image:
            return image.convert("RGBA")

    def assert_pixel(self, actual: tuple, expected: tuple, tolerance: int, label: object) -> None:
        """Require clear alpha or compare channels within the stated tolerance."""
        if expected[3] == 0:
            self.assertEqual(actual[3], 0, label)
        else:
            self.assertLessEqual(
                max(abs(a - b) for a, b in zip(actual, expected)), tolerance,
                f"{label}: {actual} vs {expected}",
            )


def sample(pixels: object, view: tuple, point: tuple) -> tuple:
    """Map a scene-space probe to its measured output pixel."""
    x, y, width, height = view
    return pixels.getpixel((
        math.floor((point[0] - x) * pixels.width / width),
        math.floor((point[1] - y) * pixels.height / height),
    ))
