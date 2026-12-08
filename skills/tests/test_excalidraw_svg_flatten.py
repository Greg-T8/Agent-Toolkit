# ---------------------------------------------------------------------------
# Description   : Verify flattened PNG pixels, metadata, and atomic publication
# Context       : Excalidraw SVG publication export, Task 05
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Add synthetic publication and negative regression fixtures
# ---------------------------------------------------------------------------

# Exercise the real CLI and use a separate parser for artifact assertions.
import base64
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile
import zlib

from PIL import Image, PngImagePlugin

from test_excalidraw_svg import SCRIPT, renderer
from test_excalidraw_svg_images import recover_scene

# Use explicit backends and select the pinned pre-change compiler when available.
BROWSER = os.getenv("EXCALIDRAW_SVG_TEST_BROWSER")
BASELINE = os.getenv("FLATTEN_BASELINE")
EVIDENCE = os.getenv("FLATTEN_EVIDENCE")
SIGNATURE = b"\x89PNG\r\n\x1a\n"
KEY = b"application/vnd.excalidraw+json"
SOURCE_SENTINEL = b"TASK05_SYNTHETIC_SOURCE_PATH"
HIDDEN_RGB = (211, 53, 201, 0)
BACKGROUNDS = {
    "default-white": [],
    "custom": ["--background", "#39516a"],
    "transparent": ["--transparent"],
    "translucent": ["--background", "#39516a80"],
}


# Generate deterministic synthetic assets without external inputs.
def fixture(root: Path) -> tuple[Path, dict[str, str], dict[str, bytes]]:
    """Write and retain original rasters and a single source scene."""
    png = Image.new("RGBA", (32, 24))
    for x in range(32):
        for y in range(24):
            bands = [(251, 5, 192), (226, 28, 43), (28, 186, 76), (18, 228, 232)]
            value = bands[x // 8] + (255,)
            if 8 <= x < 24 and y < 7:
                value = HIDDEN_RGB
            elif 8 <= x < 24 and y < 11:
                value = value[:3] + (100,)
            png.putpixel((x, y), value)
    jpeg = Image.new("RGB", (32, 32), (28, 70, 231))
    jpeg.paste((244, 196, 19), (24, 0, 32, 32))

    # Give every asset a distinct payload marker, even if it is never rendered.
    assets, urls = {}, {}
    for name, pixels, kind in (
        ("crop", png, "png"),
        ("clip", jpeg, "jpeg"),
        ("covered", Image.new("RGBA", (8, 8), (248, 147, 28, 255)), "png"),
        ("offframe", Image.new("RGBA", (8, 8), (147, 60, 239, 255)), "png"),
    ):
        marker = f"TASK05_ASSET_{name.upper()}"
        stream = io.BytesIO()
        if kind == "png":
            meta = PngImagePlugin.PngInfo()
            meta.add_text("Synthetic", marker, zip=True)
            pixels.save(stream, format="PNG", pnginfo=meta)
        else:
            pixels.save(
                stream, format="JPEG", quality=95, subsampling=0, comment=marker.encode(),
            )
        assets[name] = stream.getvalue()
        urls[name] = f"data:image/{kind};base64," + base64.b64encode(assets[name]).decode()
        (root / f"{name}.{kind}").write_bytes(assets[name])

    # Crop and flip one image, clip a rotated JPEG, and cover or exclude two images.
    def element(kind, ident, x, y, width, height, **kwargs):
        return {
            "type": kind, "id": ident, "x": x, "y": y, "width": width, "height": height,
            "angle": 0, "roughness": 0, "opacity": 100, **kwargs,
        }

    def image(name, x, y, width, height, **kwargs):
        return element(
            "image", name, x, y, width, height, fileId=name, status="saved",
            frameId="frame", scale=[1, 1], **kwargs,
        )

    crop = image(
        "crop", 10, 10, 48, 36,
        crop={"x": 8, "y": 0, "width": 16, "height": 24,
              "naturalWidth": 32, "naturalHeight": 24},
    )
    crop["scale"] = [-1, 1]
    scene = {
        "type": "excalidraw", "version": 2, "source": SOURCE_SENTINEL.decode(),
        "appState": {"viewBackgroundColor": "#ffffff"},
        "files": {name: {"id": name, "dataURL": url} for name, url in urls.items()},
        "elements": [
            element("frame", "frame", 0, 0, 120, 80),
            crop,
            image("clip", 92, -9, 52, 36) | {"angle": 0.12},
            image("covered", 68, 34, 12, 12),
            element(
                "rectangle", "occluder", 66, 32, 16, 16, frameId="frame",
                strokeColor="transparent", backgroundColor="#203040", fillStyle="solid",
            ),
            image("offframe", 161, 45, 16, 16),
        ],
    }
    path = root / "publication.excalidraw"
    path.write_bytes((json.dumps(scene, sort_keys=True, indent=2) + "\n").encode())
    return path, urls, assets


# Validate PNG framing independently of the implementation under test.
def inventory(png: bytes) -> list[tuple[bytes, bytes]]:
    """Verify every chunk CRC, exact framing, and the complete IEND tail."""
    if png[:8] != SIGNATURE:
        raise AssertionError("PNG signature differs")
    offset = 8
    chunks = []
    while offset < len(png):
        length = int.from_bytes(png[offset:offset + 4], "big")
        chunk = png[offset + 4:offset + 8 + length]
        crc = png[offset + 8 + length:offset + 12 + length]
        if len(chunk) != length + 4 or len(crc) != 4:
            raise AssertionError("Truncated PNG chunk")
        if zlib.crc32(chunk).to_bytes(4, "big") != crc:
            raise AssertionError("PNG CRC differs")
        chunks.append((chunk[:4], chunk[4:]))
        offset += 12 + length
        if chunk[:4] == b"IEND":
            if chunk[4:] or offset != len(png):
                raise AssertionError("Trailing PNG data or invalid IEND")
            return chunks
    raise AssertionError("Missing IEND")


def chunk(kind: bytes, data: bytes) -> bytes:
    """Create a test chunk with a valid PNG CRC."""
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def rgba(png: bytes) -> Image.Image:
    """Read pixel samples with an independent caller of the image decoder."""
    with Image.open(io.BytesIO(png)) as decoded:
        return decoded.convert("RGBA")


def digest(data: bytes) -> str:
    """Calculate exact SHA-256 for the report."""
    return hashlib.sha256(data).hexdigest()


def png_bytes(pixels: Image.Image, intent: int | None = None) -> bytes:
    """Create a known source or a deliberately modified raster for a test."""
    stream = io.BytesIO()
    info = PngImagePlugin.PngInfo()
    if intent is not None:
        info.add(b"sRGB", bytes([intent]))
    pixels.save(stream, format="PNG", pnginfo=info)
    return stream.getvalue()


# Keep all artifacts when an explicit evidence location is supplied.
class FlattenTests(unittest.TestCase):
    """Verify the CLI contract, pixel conservation, and failure destinations."""

    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source, self.urls, self.assets = fixture(self.root)
        self.original = self.source.read_bytes()

    def invoke(self, *args, script=SCRIPT) -> subprocess.CompletedProcess:
        """Run the actual CLI, including its packaged compiler self-check."""
        return subprocess.run(
            [sys.executable, "-B", str(script), str(self.source), *map(str, args)],
            capture_output=True, text=True, check=False,
        )

    def test_invalid_cli_modes(self) -> None:
        """Reject conflicting modes and missing PNG before creating either artifact."""
        png, svg = self.root / "out.png", self.root / "out.svg"
        for args, code, diagnostic in (
            (["--flatten-png"], 1, "--flatten-png requires --png"),
            (["--svg", svg, "--flatten-png"], 1, "--flatten-png requires --png"),
            (["--png", png, "--flatten-png", "--embed-scene"], 2, "not allowed"),
            (["--png", self.source, "--flatten-png"], 1, "paths must be distinct"),
            (["--png", png, "--svg", png, "--flatten-png"], 1, "paths must be distinct"),
        ):
            with self.subTest(args=args):
                result = self.invoke(*args)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertIn(diagnostic, result.stderr)
                self.assertFalse(png.exists() or svg.exists())
                self.assertEqual(self.source.read_bytes(), self.original)

    def test_svg_hardlink_cannot_overwrite_source_or_previous_png(self) -> None:
        """Refuse aliases that would bypass the PNG's atomic destination."""
        target = self.root / "existing.png"
        old = png_bytes(Image.new("RGBA", (120, 80)))
        target.write_bytes(old)
        for original in (self.source, target):
            svg = self.root / f"{original.stem}-alias.svg"
            os.link(original, svg)
            result = self.invoke("--svg", svg, "--png", target, "--flatten-png")
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertIn("must not share a file", result.stderr)
            self.assertEqual(self.source.read_bytes(), self.original)
            self.assertEqual(target.read_bytes(), old)

    def mock_raster_cli(self, raw: bytes, output: Path) -> tuple[int, str]:
        """Inject a backend result, then execute the real CLI publication path."""
        args = [str(SCRIPT), str(self.source), "--png", str(output), "--flatten-png",
                "--scale", "1", "--frame", "frame"]
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", args),
            patch.object(renderer, "rasterize", return_value=(raw, "injected test")),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            try:
                renderer.main()
                return 0, stdout.getvalue()
            except SystemExit as error:
                return error.code, stderr.getvalue()

    def test_normalizes_transparent_rgb_and_preserves_srgb(self) -> None:
        """Independently inject nonzero hidden samples and a legal color intent."""
        source = Image.new("RGBA", (120, 80), HIDDEN_RGB)
        source.putpixel((1, 0), (17, 42, 219, 99))
        source.putpixel((2, 0), (58, 21, 200, 255))
        raw = png_bytes(source, intent=1)
        self.assertEqual(rgba(raw).getpixel((0, 0)), HIDDEN_RGB)
        target = self.root / "output.png"
        target.write_bytes(b"old target")
        code, log = self.mock_raster_cli(raw, target)
        self.assertEqual(code, 0, log)
        published = target.read_bytes()
        self.assertIn((b"sRGB", b"\x01"), inventory(published))
        expected = Image.new("RGBA", (120, 80))
        expected.putpixel((1, 0), source.getpixel((1, 0)))
        expected.putpixel((2, 0), source.getpixel((2, 0)))
        self.assertEqual(rgba(published).tobytes(), expected.tobytes())
        self.assertNotEqual(digest(rgba(raw).tobytes()), digest(rgba(published).tobytes()))
        for background in ((0, 0, 0, 255), (255, 255, 255, 255)):
            canvas = Image.new("RGBA", source.size, background)
            self.assertEqual(Image.alpha_composite(canvas, rgba(raw)).tobytes(),
                             Image.alpha_composite(canvas, rgba(published)).tobytes())

    def test_malformed_and_unapproved_chunks_never_publish(self) -> None:
        """Inject structural, ancillary, and compressed payload faults at CLI input."""
        raw = png_bytes(Image.new("RGBA", (120, 80)))
        ihdr, data, end = inventory(raw)
        prefix = SIGNATURE + chunk(*ihdr)
        tail = chunk(*end)
        mutants = {
            "signature": b"BAD" + raw[3:],
            "truncated": raw[:-3],
            "wrong dimensions": png_bytes(Image.new("RGBA", (120, 79))),
            "unsupported format": png_bytes(Image.new("L", (120, 80))),
            "IHDR": prefix + raw[8:],
            "IEND": raw + tail,
            "trailing stream": raw + self.assets["clip"],
            "CRC": raw[:-1] + bytes([raw[-1] ^ 1]),
            "zlib tail": prefix + chunk(b"IDAT", data[1] + b"hidden") + tail,
            "oversized scanline data": prefix + chunk(
                b"IDAT", zlib.compress(b"\0" * (481 * 80 + 1)),
            ) + tail,
            "invalid scanline filter": prefix + chunk(
                b"IDAT", zlib.compress(b"\x05" + b"\0" * (481 * 80 - 1)),
            ) + tail,
            "embedded scene": renderer.embed_scene(raw, self.original),
        }
        for kind, payload in (
            (b"tEXt", b"note\0" + SOURCE_SENTINEL),
            (b"zTXt", b"note\0\0" + zlib.compress(SOURCE_SENTINEL)),
            (b"iTXt", b"note\0\0\0\0\0" + SOURCE_SENTINEL),
            (b"vpAg", self.assets["clip"]),
            (b"iCCP", b"profile\0\0" + zlib.compress(b"profile bytes")),
            (b"gAMA", struct.pack(">I", 50000)),
            (b"sRGB", b"\x04"),
            (b"tRNS", b"\0" * 6),
            (b"acTL", struct.pack(">II", 1, 0)),
        ):
            mutants[kind] = prefix + chunk(kind, payload) + raw[len(prefix):]
        mutants["duplicate sRGB"] = (
            prefix + chunk(b"sRGB", b"\x01") * 2 + raw[len(prefix):]
        )
        for name, candidate in mutants.items():
            with self.subTest(name=name):
                target = self.root / "output.png"
                target.write_bytes(b"last good output")
                code, log = self.mock_raster_cli(candidate, target)
                self.assertEqual(code, 1, log)
                self.assertIn("Flattened PNG:", log)
                self.assertEqual(target.read_bytes(), b"last good output")
                target.unlink()
                code, log = self.mock_raster_cli(candidate, target)
                self.assertEqual(code, 1, log)
                self.assertFalse(target.exists())
                self.assertFalse(list(self.root.glob(".flatten-png-*.tmp")))

    def test_encoding_validation_and_replace_failures(self) -> None:
        """Fail closed with a previous file, or with no final destination at all."""
        source = Image.new("RGBA", (120, 80), HIDDEN_RGB)
        raw = png_bytes(source)

        # Inject a write failure or write invalid but fully staged metadata/pixels.
        def bad_chunk(_image, stream, **_options):
            stream.write(renderer.embed_scene(raw, self.original))

        def bad_crc(_image, stream, **_options):
            stream.write(raw[:-1] + bytes([raw[-1] ^ 1]))

        def bad_pixels(_image, stream, **_options):
            stream.write(raw)

        for label, failure, diagnostic in (
            ("encoder error", patch.object(Image.Image, "save", side_effect=OSError("disk full")),
             "disk full"),
            ("final ancillary policy", patch.object(Image.Image, "save", bad_chunk),
             "unsupported or misplaced chunk"),
            ("final CRC", patch.object(Image.Image, "save", bad_crc), "invalid PNG chunk CRC"),
            ("final pixel readback", patch.object(Image.Image, "save", bad_pixels),
             "encoded pixels differ"),
            ("publish error", patch.object(renderer.os, "replace", side_effect=OSError("busy")),
             "busy"),
        ):
            with self.subTest(label=label):
                with failure:
                    target = self.root / "output.png"
                    target.write_bytes(b"previous bytes")
                    code, log = self.mock_raster_cli(raw, target)
                    self.assertEqual(code, 1, log)
                    self.assertIn(diagnostic, log)
                    self.assertEqual(target.read_bytes(), b"previous bytes")
                    target.unlink()
                    code, log = self.mock_raster_cli(raw, target)
                    self.assertEqual(code, 1, log)
                    self.assertFalse(target.exists())
                self.assertFalse(list(self.root.glob(".flatten-png-*.tmp")))
        directory = self.root / "destination"
        directory.mkdir()
        code, log = self.mock_raster_cli(raw, directory)
        self.assertEqual(code, 1, log)
        self.assertTrue(directory.is_dir())
        code, log = self.mock_raster_cli(raw, directory / "missing" / "out.png")
        self.assertEqual(code, 1, log)
        self.assertFalse((directory / "missing").exists())
        self.assertFalse(list(self.root.glob(".flatten-png-*.tmp")))

    @unittest.skipUnless(BROWSER, "Set EXCALIDRAW_SVG_TEST_BROWSER to test installed Chromium")
    def test_chromium_matrix(self) -> None:
        """Measure real Chromium exports without backend substitution."""
        self.verify_matrix("chromium", ["--browser", BROWSER])

    def test_cairosvg_matrix(self) -> None:
        """Measure real CairoSVG exports without backend substitution."""
        try:
            import cairosvg  # noqa: F401
        except (ImportError, OSError) as error:
            self.skipTest(f"CairoSVG unavailable: {error}")
        self.verify_matrix("cairosvg", [])

    def verify_matrix(self, backend: str, options: list[str]) -> None:
        """Render two scales and four canvases; retain hashes and separate source artifacts."""
        home = Path(EVIDENCE).resolve() / backend if EVIDENCE else self.root / backend
        home.mkdir(parents=True, exist_ok=True)
        for file in self.root.iterdir():
            if file.is_file():
                (home / file.name).write_bytes(file.read_bytes())
        self.source = home / self.source.name
        baseline = None
        if BASELINE:
            baseline = home / "baseline" / "render_scene.py"
            baseline.parent.mkdir(exist_ok=True)
            with ZipFile(BASELINE) as bundle:
                for name in (baseline.name, "release-manifest.json"):
                    baseline.with_name(name).write_bytes(
                        bundle.read("skills/excalidraw-svg/scripts/" + name)
                    )
        records = []
        for scale in (1, 3):
            for label, background in BACKGROUNDS.items():
                with self.subTest(backend=backend, scale=scale, background=label):
                    case = home / f"{scale}x-{label}"
                    case.mkdir(exist_ok=True)
                    records.append(self.verify_case(
                        case, backend, scale, label, options + background, baseline,
                    ))
        (home / "measurements.json").write_text(
            json.dumps(records, indent=2) + "\n", encoding="utf-8",
        )

    def verify_case(self, case, backend, scale, label, options, baseline):
        """Compare actual controls, exported derivatives, and an archived baseline."""
        options += ["--frame", "frame", "--scale", str(scale), "--backend", backend]
        variants = [
            ("default", [], SCRIPT), ("editable", ["--embed-scene"], SCRIPT),
            ("flat", ["--flatten-png"], SCRIPT),
            ("repeated", ["--flatten-png"], SCRIPT),
        ]
        if baseline:
            variants.append(("baseline", ["--embed-scene"], baseline))
        output = {}
        invocations = []
        for name, mode, script in variants:
            png, svg = case / f"{name}.png", case / f"{name}.svg"
            args = [*options, *mode, "--png", str(png), "--svg", str(svg)]
            result = self.invoke(*args, script=script)
            invocations.append(
                {"script": str(script), "args": [str(self.source), *args],
                 "exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
            )
            (case / "invocations.json").write_text(
                json.dumps(invocations, indent=2) + "\n", encoding="utf-8",
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(f"PNG backend: {backend}", result.stdout)
            output[name] = png.read_bytes()
            self.assertEqual(svg.read_bytes(), (case / "default.svg").read_bytes())
        self.assertEqual(output["flat"], output["repeated"])
        if baseline:
            self.assertEqual(output["editable"], output["baseline"])
        self.assertEqual(recover_scene(output["editable"]), self.original)
        with self.assertRaises(AssertionError):
            recover_scene(output["flat"])

        # Confirm the editor-compatible chunk carries raw source streams, not thumbnails.
        recovered = json.loads(recover_scene(output["editable"]))
        self.assertEqual(recovered["source"].encode(), SOURCE_SENTINEL)
        for name, url in self.urls.items():
            data = base64.b64decode(recovered["files"][name]["dataURL"].split(",", 1)[1])
            self.assertEqual(data, self.assets[name])
            with Image.open(io.BytesIO(data)) as asset:
                marker = f"TASK05_ASSET_{name.upper()}"
                if name == "clip":
                    self.assertEqual(asset.info["comment"], marker.encode())
                else:
                    self.assertEqual(asset.info["Synthetic"], marker)
            svg = (case / "flat.svg").read_bytes()
            self.assertEqual(url.encode() in svg, name != "offframe")
        self.assertEqual(self.source.read_bytes(), self.original)
        for path in self.root.iterdir():
            if path.stem in self.assets:
                self.assertEqual(path.read_bytes(), self.assets[path.stem])

        # Inspect actual structure and pixels independently of the sanitization path.
        inventories = {name: inventory(png) for name, png in output.items()}
        self.assertEqual(inventories["default"], [
            (kind, data) for kind, data in inventories["editable"]
            if not (kind == b"tEXt" and data.startswith(KEY + b"\0"))
        ])
        kinds = [kind for kind, _ in inventories["flat"]]
        self.assertEqual(kinds[0], b"IHDR")
        self.assertEqual(kinds[-1], b"IEND")
        self.assertTrue(all(kind == b"IDAT" for kind in kinds[1:-1]))
        scanlines = zlib.decompress(b"".join(
            data for kind, data in inventories["flat"] if kind == b"IDAT"
        ))
        self.assertEqual(len(scanlines), 80 * scale * (120 * scale * 4 + 1))
        for sentinel in [SOURCE_SENTINEL, *self.assets.values()]:
            self.assertNotIn(sentinel, scanlines)

        # Allow a difference only in RGB channels that are fully hidden by alpha.
        before, after = rgba(output["editable"]), rgba(output["flat"])
        self.assertEqual(after.size, (120 * scale, 80 * scale))
        self.assertEqual(after.getchannel("A").getextrema(), {
            "default-white": (255, 255), "custom": (255, 255),
            "transparent": (0, 255), "translucent": (128, 255),
        }[label])
        expected = bytearray(before.tobytes())
        for index in range(3, len(expected), 4):
            if not expected[index]:
                expected[index - 3:index] = b"\0\0\0"
        self.assertEqual(after.tobytes(), expected)
        composites = {}
        for backdrop in ("#1d2027", "#f4f2ee"):
            canvas = Image.new("RGBA", before.size, backdrop)
            image = Image.alpha_composite(canvas, after).tobytes()
            self.assertEqual(image, Image.alpha_composite(canvas, before).tobytes())
            composites[backdrop] = digest(image)
        probes = {label: after.getpixel((x * scale, y * scale)) for label, (x, y) in {
            "flip-left": (19, 37), "flip-right": (48, 37), "layer": (74, 40),
            "jpeg-clip": (110, 12), "rounded-corner": (119, 0), "canvas": (3, 75),
            "hidden-source-pixel": (19, 15), "partial-source-pixel": (19, 23),
        }.items()}
        self.assertEqual(probes["flip-left"], (28, 186, 76, 255))
        self.assertEqual(probes["flip-right"], (226, 28, 43, 255))
        self.assertEqual(probes["layer"], (32, 48, 64, 255))
        self.assertGreater(probes["jpeg-clip"][2], 210)
        self.assertEqual(probes["jpeg-clip"][3], 255)
        self.assertEqual(probes["rounded-corner"], probes["canvas"])
        self.assertEqual(probes["hidden-source-pixel"], probes["canvas"])
        if label == "transparent":
            self.assertEqual(probes["partial-source-pixel"][3], 100)
        return {
            "scale": scale, "background": label, "dimensions": after.size,
            "inputs": {"scene": digest(self.original),
                       **{name: digest(asset) for name, asset in self.assets.items()}},
            "output": {name: {"bytes": len(png), "sha256": digest(png), "chunks": [
                [kind.decode(), len(data)] for kind, data in inventories[name]
            ]} for name, png in output.items()},
            "alpha": after.getchannel("A").getextrema(), "pixel_probes": probes,
            "decoded_RGBA": {"editable": digest(before.tobytes()),
                             "flattened": digest(after.tobytes())},
            "composited_RGBA": composites,
        }


if __name__ == "__main__":
    unittest.main()
