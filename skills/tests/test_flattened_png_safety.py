# ---------------------------------------------------------------------------
# Description   : Verify direct sanitizer and staged publication safety gates
# Context       : Excalidraw SVG opt-in flattened PNG acceptance, Task 05C
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Add direct sanitizer and failure-boundary coverage
# ---------------------------------------------------------------------------

#region IMPORTS
import io
import json
import os
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

from PIL import Image

from test_excalidraw_svg_flatten import SIGNATURE, chunk, digest, inventory, renderer
#endregion

#region FIXTURES
# Use explicit input and reference samples rather than recomputing the transform.
SIZE = (5, 2)
RGBA = (
    (211, 53, 201, 0), (31, 149, 221, 1), (0, 0, 0, 0), (90, 16, 53, 127),
    (91, 201, 77, 255), (91, 153, 27, 128), (0, 199, 0, 0), (1, 222, 79, 254),
    (63, 145, 216, 255), (197, 0, 0, 0),
)
FLAT = (
    (0, 0, 0, 0), (31, 149, 221, 1), (0, 0, 0, 0), (90, 16, 53, 127),
    (91, 201, 77, 255), (91, 153, 27, 128), (0, 0, 0, 0), (1, 222, 79, 254),
    (63, 145, 216, 255), (0, 0, 0, 0),
)
SRGB = (b"sRGB", b"\x03")
BACKGROUND = (b"bKGD", struct.pack(">3H", 33, 65, 201))
FORMAT_ERROR = "expected noninterlaced 8-bit RGB or RGBA"
PIXEL_ERROR = "encoded pixels differ from expected pixels"
FIXTURES = os.environ.get("TASK05C_FIXTURES")


def header(size: tuple[int, int], depth=8, color=6, interlace=0) -> bytes:
    """Make an IHDR payload with the selected sample layout."""
    return struct.pack(">IIBBBBB", *size, depth, color, 0, 0, interlace)


def make_png(
    pixels: tuple[tuple[int, ...], ...],
    size: tuple[int, int] = SIZE,
    *,
    tags: tuple[tuple[bytes, bytes], ...] = (),
) -> bytes:
    """Encode tiny filter-zero fixtures without either production encoder."""
    width, height = size
    scanlines = b"".join(
        b"\0" + bytes(channel for pixel in pixels[row:row + width] for channel in pixel)
        for row in range(0, width * height, width)
    )
    color = 2 if len(pixels[0]) == 3 else 6
    return (SIGNATURE + chunk(b"IHDR", header(size, color=color))
            + b"".join(chunk(*tag) for tag in tags)
            + chunk(b"IDAT", zlib.compress(scanlines)) + chunk(b"IEND", b""))


def get_pixels(raw: bytes) -> Image.Image:
    """Decode separately from the sanitizer and keep native channels."""
    with Image.open(io.BytesIO(raw)) as image:
        image.load()
        return image.copy()


def get_samples(image: Image.Image) -> tuple:
    """Read every native sample in row-major order without changing color mode."""
    return tuple(image.getpixel((x, y)) for y in range(image.height)
                 for x in range(image.width))


def identity(raw: bytes) -> dict:
    """Return a byte count and digest for one synthetic artifact."""
    return {"bytes": len(raw), "sha256": digest(raw)}


def record_case(case: str, entry: str, **details) -> None:
    """Emit a machine-readable observation in the verbose runner stream."""
    print("\n05C: " + json.dumps({"case": case, "entry": entry, **details}), flush=True)


def record_fixture(name: str, raw: bytes) -> dict:
    """Optionally retain a synthetic fixture without overwriting earlier evidence."""
    if FIXTURES:
        with (Path(FIXTURES) / f"{name}.png").open("xb") as stream:
            stream.write(raw)
    return {"fixture": f"{name}.png", **identity(raw)}
#endregion

#region TESTS
class FlattenSafetyTests(unittest.TestCase):
    """Exercise direct entry points missing from the CLI-only coverage."""

    def assert_rejection(self, case, entry, invariant, fixture, invoke, message):
        """Record the exact expected and observed rejection before comparing them."""
        expected = {"type": "ValueError", "message": "Flattened PNG: " + message}
        try:
            invoke()
        except Exception as error:
            actual = {"type": type(error).__name__, "message": str(error)}
        else:
            actual = {"type": "return", "message": "accepted"}
        record_case(case, entry, invariant=invariant, fixture=fixture,
                    expected=expected, actual=actual)
        self.assertEqual(actual, expected)

    def test_direct_publication_preserves_pixels_and_allowed_intent(self) -> None:
        """Prove the zero-alpha rewrite, opaque path, and input/output policies."""
        rgb = tuple(pixel[:3] for pixel in RGBA)
        opaque = tuple((*pixel, 255) for pixel in rgb)
        for name, samples, tags, reference, intent in (
            ("mixed-rgba", RGBA, (SRGB, BACKGROUND), FLAT, b"\x03"),
            ("opaque-rgb", rgb, (), opaque, None),
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, target = root / "in.png", root / "out.png"
                repeat = root / "again.png"
                original = make_png(samples, tags=tags)
                source_id = record_fixture(name + "-input", original)
                source.write_bytes(original)
                raw = source.read_bytes()
                input_pixels = get_pixels(raw)
                self.assertEqual(get_samples(input_pixels), samples)
                self.assertEqual(renderer.validate_raster_png(raw, SIZE), intent)

                # Call the real publisher only after seeing the original channels.
                self.assertIsNone(renderer.publish_flattened_png(target, raw, SIZE))
                self.assertIsNone(renderer.publish_flattened_png(repeat, raw, SIZE))
                actual_png = target.read_bytes()
                output_id = record_fixture(name + "-published", actual_png)
                output = get_pixels(actual_png)
                actual = get_samples(output)
                readback = inventory(actual_png)
                kinds = [kind for kind, _ in readback]
                initial = [b"IHDR", b"sRGB"] if intent is not None else [b"IHDR"]
                self.assertEqual(
                    kinds, initial + [b"IDAT"] * kinds.count(b"IDAT") + [b"IEND"],
                )
                self.assertIn(b"IDAT", kinds)
                self.assertEqual(readback[0], (b"IHDR", header(SIZE)))
                output_intent = renderer.validate_raster_png(
                    actual_png, SIZE, publication=True,
                )
                self.assertEqual(output_intent, intent)

                # Check IDAT framing independently, including the stream tail.
                compressed = b"".join(data for key, data in readback if key == b"IDAT")
                decoder = zlib.decompressobj()
                scanlines = decoder.decompress(compressed)
                self.assertTrue(decoder.eof)
                self.assertFalse(decoder.unused_data or decoder.unconsumed_tail)
                self.assertEqual(len(scanlines), SIZE[1] * (1 + 4 * SIZE[0]))

                # Recheck with an explicit reference instead of the publisher's copy.
                expected = get_pixels(make_png(reference))
                checked = renderer.check_flattened_png(target, expected, intent)
                self.assertIsNone(checked)
                self.assertEqual((output.size, output.mode), (SIZE, "RGBA"))
                self.assertEqual(actual, reference)
                self.assertEqual(actual_png, repeat.read_bytes())
                self.assertEqual(source.read_bytes(), original)
                composite_hashes = {}
                for label, backdrop in (("black", 0), ("white", 255)):
                    canvas = Image.new("RGBA", SIZE, (backdrop,) * 3 + (255,))
                    composite = Image.alpha_composite(
                        canvas, input_pixels.convert("RGBA"),
                    )
                    before = composite.tobytes()
                    after = Image.alpha_composite(canvas, output).tobytes()
                    self.assertEqual(before, after)
                    composite_hashes[label] = {
                        "before": digest(before), "after": digest(after),
                    }
                record_case(
                    name,
                    "publish_flattened_png; validate_raster_png; check_flattened_png",
                    invariant="pixel and source conservation, chunk policy, repeat",
                    source=source_id, output=output_id, dimensions=SIZE, input=samples,
                    expected=reference, actual=actual, checker_return=checked,
                    chunks=[kind.decode() for kind in kinds],
                    srgb_intent=intent[0] if intent else None,
                    crc_and_iend_verified=True,
                    idat_complete_without_tail=True, scanline_bytes=len(scanlines),
                    repeat=identity(repeat.read_bytes()), composites=composite_hashes,
                    source_after=identity(source.read_bytes()),
                )

    def test_direct_input_validation_rejects_malformed_fixtures(self) -> None:
        """Send one fault at a time to the narrow parser or input validator."""
        raw = make_png(FLAT)
        ihdr, idat, iend = [chunk(*part) for part in inventory(raw)]
        prefix = SIGNATURE + ihdr
        kinds = [kind.decode() for kind, _ in renderer.raster_png_chunks(raw)]
        validated = renderer.validate_raster_png(raw, SIZE)
        self.assertEqual(kinds, ["IHDR", "IDAT", "IEND"])
        self.assertIsNone(validated)
        record_case("valid-structure", "raster_png_chunks; validate_raster_png",
                    fixture=record_fixture("valid-structure", raw),
                    invariant="valid framing and input policy",
                    expected=["IHDR", "IDAT", "IEND", None],
                    actual=[*kinds, validated])

        # Leave CRCs intact except for the targeted CRC and truncation cases.
        framing = (
            ("bad-signature", b"!" + raw[1:], "invalid PNG signature"),
            ("truncated-header", raw[:-12] + iend[:7], "missing or truncated IEND"),
            ("truncated-data", prefix + idat[:-5], "invalid PNG chunk length"),
            ("truncated-crc", prefix + idat[:-2], "invalid PNG chunk length"),
            ("bad-crc", raw[:-1] + bytes((raw[-1] ^ 1,)), "invalid PNG chunk CRC"),
            ("missing-iend", raw[:-12], "missing or truncated IEND"),
            ("nonterminal-iend", prefix + iend + idat, "invalid IEND or trailing data"),
            ("trailing-byte", raw + b"T", "invalid IEND or trailing data"),
        )
        for label, candidate, message in framing:
            with self.subTest(label=label):
                self.assert_rejection(
                    label, "raster_png_chunks", label, record_fixture(label, candidate),
                    lambda: list(renderer.raster_png_chunks(candidate)), message,
                )

        # Unsupported sample layouts use complete, CRC-valid single-pixel streams.
        one = (1, 1)
        layouts = (
            ("rgba-16-bit", header(one, depth=16), b"\0" + b"\x21\x43" * 4),
            ("grayscale", header(one, color=0), b"\0\x55"),
            ("adam7", header(one, interlace=1), b"\0\x55\x66\x77\xff"),
        )
        for label, layout, scanline in layouts:
            with self.subTest(label=label):
                candidate = (SIGNATURE + chunk(b"IHDR", layout)
                             + chunk(b"IDAT", zlib.compress(scanline)) + iend)
                self.assert_rejection(
                    label, "validate_raster_png", label,
                    record_fixture(label, candidate),
                    lambda: renderer.validate_raster_png(candidate, one), FORMAT_ERROR,
                )

        # Give structural and zlib faults their own measured diagnostics.
        srgb = chunk(*SRGB)
        background = chunk(*BACKGROUND)
        faults = (
            ("short-ihdr", SIGNATURE + chunk(b"IHDR", header(SIZE)[:-1]) + idat + iend,
             "expected one initial IHDR"),
            ("missing-idat", prefix + iend, "incomplete image data"),
            ("idat-before-ihdr", SIGNATURE + idat + ihdr + iend,
             "expected one initial IHDR"),
            ("srgb-after-idat", prefix + idat + srgb + iend,
             "unsupported or misplaced chunk b'sRGB'"),
            ("duplicate-srgb", prefix + srgb * 2 + idat + iend,
             "unsupported or misplaced chunk b'sRGB'"),
            ("duplicate-ihdr", prefix + ihdr + idat + iend,
             "unsupported or misplaced chunk b'IHDR'"),
            ("duplicate-bkgd", prefix + background * 2 + idat + iend,
             "unsupported or misplaced chunk b'bKGD'"),
            ("corrupt-zlib", prefix + chunk(b"IDAT", b"\0" + idat[9:-4]) + iend,
             "invalid compressed image data"),
        )
        for label, candidate, message in faults:
            with self.subTest(label=label):
                inventory(candidate)
                self.assert_rejection(
                    label, "validate_raster_png", label,
                    record_fixture(label, candidate),
                    lambda: renderer.validate_raster_png(candidate, SIZE), message,
                )

    def test_direct_output_validation_rejects_metadata_and_pixel_faults(self) -> None:
        """Use CRC-valid, decodable output and the correct RGBA reference."""
        plain = make_png(FLAT)
        reference = get_pixels(plain)
        exif = Image.Exif()
        exif[274] = 1
        tags = (
            (b"tEXt", b"note\0task05c synthetic"),
            (b"zTXt", b"note\0\0" + zlib.compress(b"task05c synthetic")),
            (b"iTXt", b"note\0\0\0\0\0task05c synthetic"),
            (b"eXIf", exif.tobytes().removeprefix(b"Exif\0\0")),
            BACKGROUND,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory, "staged.png")
            path.write_bytes(plain)
            result = renderer.check_flattened_png(path, reference, None)
            self.assertIsNone(result)
            record_case("output-positive-control", "check_flattened_png",
                        fixture=record_fixture("output-positive-control", plain),
                        invariant="valid untagged RGBA with matching reference",
                        expected=None, actual=result)
            for kind, value in tags:
                with self.subTest(chunk=kind):
                    label = "output-" + kind.decode()
                    candidate = make_png(FLAT, tags=((kind, value),))
                    kept = [part for part in inventory(candidate) if part[0] != kind]
                    self.assertEqual(kept, inventory(plain))
                    decoded = get_pixels(candidate)
                    self.assertEqual(decoded.tobytes(), reference.tobytes())
                    fixture = record_fixture(label, candidate)
                    if kind == b"bKGD":
                        self.assertIsNone(renderer.validate_raster_png(candidate, SIZE))
                        record_case(
                            "input-bKGD", "validate_raster_png", fixture=fixture,
                            invariant="valid backend-only suggested background",
                            expected=None, actual=None,
                        )
                    path.write_bytes(candidate)
                    self.assert_rejection(
                        label, "check_flattened_png", "output chunk allow list",
                        fixture,
                        lambda: renderer.check_flattened_png(path, reference, None),
                        f"unsupported or misplaced chunk {kind!r}",
                    )

            # Change one property or pixel while leaving all other samples intact.
            mutations = (
                ("hidden-rgb", make_png((RGBA[0], *FLAT[1:])), PIXEL_ERROR),
                ("dimensions", make_png(FLAT, (2, 5)), FORMAT_ERROR),
                ("alpha", make_png((FLAT[0], (31, 149, 221, 2), *FLAT[2:])),
                 PIXEL_ERROR),
                ("visible-rgb", make_png((FLAT[0], (32, 149, 221, 1), *FLAT[2:])),
                 PIXEL_ERROR),
                ("intent", make_png(FLAT, tags=(SRGB,)),
                 "sRGB rendering intent changed"),
            )
            for label, candidate, message in mutations:
                with self.subTest(label=label):
                    inventory(candidate)
                    get_pixels(candidate)
                    path.write_bytes(candidate)
                    self.assert_rejection(
                        "output-" + label, "check_flattened_png", label,
                        record_fixture("output-" + label, candidate),
                        lambda: renderer.check_flattened_png(path, reference, None),
                        message,
                    )

    def test_direct_faults_preserve_regular_or_absent_destination(self) -> None:
        """Inspect each real temporary-write, validation, and replacement boundary."""
        raw = make_png(RGBA)
        sentinel = make_png(((87, 26, 129, 255),), (1, 1))
        unsafe = record_fixture("atomic-unsafe-staged", raw)
        self.assertEqual(get_pixels(raw).getpixel((0, 0)), RGBA[0])
        self.assertEqual(get_pixels(sentinel).size, (1, 1))
        sentinel_id = record_fixture("atomic-previous-valid-png", sentinel)
        expected_pixels = get_pixels(make_png(FLAT)).tobytes()
        save = Image.Image.save
        check = renderer.check_flattened_png
        replace = renderer.os.replace
        for fault, error in (
            ("partial-write", OSError("05C encoder failed after a partial write")),
            ("unsafe-stage", ValueError("Flattened PNG: " + PIXEL_ERROR)),
            ("replace", OSError("05C replacement failure")),
        ):
            for exists in (True, False):
                with (
                    self.subTest(fault=fault, exists=exists),
                    tempfile.TemporaryDirectory() as tmp,
                ):
                    root = Path(tmp)
                    source, target = root / "source.png", root / "published.png"
                    source.write_bytes(raw)
                    if exists:
                        target.write_bytes(sentinel)
                        self.assertTrue(target.is_file())
                    events = []

                    # Alter only the real Pillow write or OS replace boundary.
                    def write_stage(image, stream, **options):
                        staged_path = Path(stream.name)
                        self.assertEqual(staged_path.parent, root)
                        if fault == "partial-write":
                            stream.write(SIGNATURE)
                            stream.flush()
                            length = staged_path.stat().st_size
                            events.append(["partial-written", length])
                            raise error
                        if fault == "unsafe-stage":
                            stream.write(raw)
                            events.append(["unsafe-written", identity(raw)])
                            return
                        save(image, stream, **options)

                    # Observe the checker, including its unsafe-output rejection.
                    def validate_stage(path, expected, intent):
                        self.assertEqual(path.parent, root)
                        self.assertEqual(expected.tobytes(), expected_pixels)
                        events.append(["check-entered", identity(path.read_bytes())])
                        check(path, expected, intent)
                        events.append(["check-passed"])

                    # Fail only after the genuine staged file passes the real checker.
                    def replace_stage(path, destination):
                        self.assertEqual(path.parent, destination.parent)
                        self.assertEqual(destination, target)
                        events.append(["replace-entered", identity(path.read_bytes())])
                        raise error

                    # Restore the original dependencies even if a check fails.
                    with (
                        patch.object(
                            Image.Image, "save", autospec=True, side_effect=write_stage,
                        ),
                        patch.object(
                            renderer, "check_flattened_png", side_effect=validate_stage,
                        ),
                        patch.object(renderer.os, "replace", side_effect=replace_stage),
                    ):
                        try:
                            renderer.publish_flattened_png(
                                target, source.read_bytes(), SIZE,
                            )
                        except Exception as caught:
                            actual = {
                                "type": type(caught).__name__, "message": str(caught),
                            }
                        else:
                            actual = {"type": "return", "message": "accepted"}

                    # Check exact file identity and the entire directory.
                    expected = {"type": type(error).__name__, "message": str(error)}
                    remaining = sorted(path.name for path in root.iterdir())
                    after = identity(target.read_bytes()) if target.exists() else None
                    record_case(
                        f"{fault}-{'existing' if exists else 'absent'}",
                        "publish_flattened_png", expected=expected, actual=actual,
                        invariant="source and destination preservation; stage cleanup",
                        input=unsafe, events=events, files_after=remaining,
                        destination_before=sentinel_id if exists else None,
                        destination_after=after,
                        source_after=identity(source.read_bytes()),
                    )
                    self.assertEqual(actual, expected)
                    event_names = [name for name, *_ in events]
                    self.assertEqual(event_names, {
                        "partial-write": ["partial-written"],
                        "unsafe-stage": ["unsafe-written", "check-entered"],
                        "replace": ["check-entered", "check-passed", "replace-entered"],
                    }[fault])
                    if fault == "partial-write":
                        self.assertEqual(events[0][1], len(SIGNATURE))
                    if exists:
                        self.assertEqual(target.read_bytes(), sentinel)
                    expected_files = (
                        ["published.png", "source.png"] if exists else ["source.png"]
                    )
                    self.assertEqual(remaining, expected_files)
                    self.assertEqual(source.read_bytes(), raw)
                self.assertIs(Image.Image.save, save)
                self.assertIs(renderer.check_flattened_png, check)
                self.assertIs(renderer.os.replace, replace)

    def test_direct_publication_replaces_valid_regular_file(self) -> None:
        """Replace a distinct, valid file with a validated sanitized PNG."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, target = root / "source.png", root / "published.png"
            raw = make_png(RGBA)
            sentinel = make_png(((87, 26, 129, 255),), (1, 1))
            source.write_bytes(raw)
            target.write_bytes(sentinel)
            self.assertEqual(get_pixels(target.read_bytes()).size, (1, 1))
            with patch.object(renderer.os, "replace", wraps=os.replace) as replace:
                result = renderer.publish_flattened_png(
                    target, source.read_bytes(), SIZE,
                )
                self.assertIsNone(result)
            replace.assert_called_once()
            self.assertEqual(replace.call_args.args[1], target)
            actual = target.read_bytes()
            self.assertNotEqual(actual, sentinel)
            inventory(actual)
            reference = get_pixels(make_png(FLAT))
            self.assertIsNone(renderer.check_flattened_png(target, reference, None))
            samples = get_samples(get_pixels(actual))
            self.assertEqual(samples, FLAT)
            self.assertEqual(source.read_bytes(), raw)
            remaining = sorted(path.name for path in root.iterdir())
            self.assertEqual(remaining, ["published.png", "source.png"])
            record_case(
                "successful-replace", "publish_flattened_png", expected=FLAT,
                actual=samples, files_after=remaining,
                invariant="real regular-file replacement and sanitized readback",
                replacement_calls=replace.call_count,
                destination_before=identity(sentinel),
                destination_after=record_fixture("atomic-regular-replacement", actual),
                source_before=identity(raw), source_after=identity(source.read_bytes()),
            )
#endregion
