# ---------------------------------------------------------------------------
# Description   : Render supported Excalidraw scenes as SVG and PNG
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-08
# Revision History:
#   2026-12-08 - Add opt-in validated, flattened PNG publication
#   2026-12-07 - Render native image crops and signed flips with bounded geometry
#   2026-12-06 - Measure frame label bounds against the resolved font face
#   2026-12-06 - Add export-only frame contrast profiles and styling controls
#   2026-12-06 - Render and validate inline PNG and JPEG image assets
#   2026-12-06 - Render and export clipped Excalidraw frames
#   2026-12-06 - Preserve translucent colors across SVG and CairoSVG
#   2026-12-06 - Fill opaque CairoSVG raster edges with the scene background
#   2026-12-06 - Improve font fallbacks, visual bounds, and backend diagnostics
#   2026-12-06 - Initial version
# ---------------------------------------------------------------------------
"""Compile an Excalidraw scene into a non-native, offline vector render."""

#region IMPORTS
import argparse
import base64
import hashlib
import importlib.util
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path
import re
from reprlib import repr as short_repr
import shutil
import struct
import subprocess
import sys
import tempfile
from typing import Iterator, NamedTuple
import unicodedata
import xml.etree.ElementTree as xml
import zlib
#endregion

#region CONSTANTS
SVG                   = "http://www.w3.org/2000/svg"
XLINK                 = "http://www.w3.org/1999/xlink"
PNG_SIGNATURE         = b"\x89PNG\r\n\x1a\n"
IMAGE_FORMATS         = {"image/png": "PNG", "image/jpeg": "JPEG"}
MIB                   = 1024 * 1024
MAX_SCENE_BYTES       = 8 * MIB
MAX_IMAGE_BYTES       = 4 * MIB
MAX_BASE64_BYTES      = 4 * ((MAX_IMAGE_BYTES + 2) // 3)
MAX_IMAGE_EDGE        = 8192
MAX_IMAGE_PIXELS      = 16_000_000
MAX_REFERENCED_PIXELS = 32_000_000
MAX_IMAGE_REFERENCES  = 128
MAX_CROP_PROJECTION   = 10_000_000
MAX_INLINE_BYTES      = 16 * MIB
MAX_SVG_BYTES         = 24 * MIB
MAX_METADATA_BYTES    = 16 * MIB
FONT_NAMES            = {3: "Cascadia Code", 6: "Nunito"}
FONT_FALLBACKS        = {
    3: ("Cascadia Code", "Noto Sans Mono", "DejaVu Sans Mono",
        "Liberation Mono", "Consolas", "monospace"),
    6: ("Nunito", "Noto Sans", "Arial", "DejaVu Sans",
        "Liberation Sans", "sans-serif"),
}
ARROWHEADS = {None, "arrow", "triangle", "triangle_outline", "bar", "dot"}
ELEMENT_TYPES = {
    "rectangle", "ellipse", "diamond", "line", "arrow", "text", "frame", "image",
}
IMAGE_PROPERTIES = {"fileId", "status", "scale", "crop"}
SCENE_PROPERTIES = {
    "id", "type", "x", "y", "width", "height", "angle", "strokeColor",
    "backgroundColor", "fillStyle", "strokeWidth", "strokeStyle", "roughness",
    "opacity", "groupIds", "frameId", "roundness", "seed", "version",
    "versionNonce", "index", "isDeleted", "boundElements", "updated", "link",
    "locked", "customData", "points", "lastCommittedPoint", "startBinding",
    "endBinding", "startArrowhead", "endArrowhead", "elbowed", "fixedSegments",
    "startIsSpecial", "endIsSpecial", "text", "fontSize", "fontFamily",
    "textAlign", "verticalAlign", "containerId", "originalText", "lineHeight",
    "autoResize", "baseline", "name",
}
COLOR = re.compile(
    r"^(?:#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|"
    r"[0-9a-fA-F]{8})|[a-zA-Z]+)$"
)
FRAME_COLOR = re.compile(r"#[0-9a-fA-F]{6}")


class FrameStyle(NamedTuple):
    """Store shared paint and measurement settings for frame chrome."""

    border_color: str
    border_width: float = 2
    label_color: str = "#999999"
    label_size: float = 14
    label_weight: int = 400
    label_family: str = "sans-serif"


class ImageGeometry(NamedTuple):
    """Store the display rectangle and the full raster projected behind it."""

    viewport: tuple[float, float, float, float]
    raster: tuple[float, float, float, float]
    scale: tuple[float, float]
    angle: float

    def corners(self) -> list[tuple[float, float]]:
        """Return the rotated viewport corners, independent of crop and flip."""
        x, y, width, height = self.viewport
        center_x, center_y = x + width / 2, y + height / 2
        cosine, sine = math.cos(self.angle), math.sin(self.angle)
        return [
            (center_x + dx * cosine - dy * sine, center_y + dx * sine + dy * cosine)
            for dx, dy in (
                (-width / 2, -height / 2), (width / 2, -height / 2),
                (width / 2, height / 2), (-width / 2, height / 2),
            )
        ]


# Keep the original SVG appearance as the standalone CLI default.
FRAME_STYLES = {
    "native": FrameStyle("#bbbbbb"),
    "accessible": FrameStyle("#64748b", label_color="#475569"),
}
TEXT_METRIC_SCALE = 4
xml.register_namespace("", SVG)
xml.register_namespace("xlink", XLINK)
#endregion

#region MAIN WORKFLOW
def main() -> None:
    """Read a scene, write a vector render, and optionally rasterize it."""
    try:
        verify_release(Path(__file__).resolve())
    except (ValueError, OSError) as error:
        print(f"Release verification failed: {error}", file=sys.stderr)
        sys.exit(1)
    # Parse explicit output and backend options without installing dependencies.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("--svg", type=Path, help="Write non-native SVG here")
    parser.add_argument("--png", type=Path, help="Write non-native PNG here")
    parser.add_argument("--backend", choices=("chromium", "cairosvg"), default="chromium")
    parser.add_argument("--browser", type=Path, help="Path to an installed Chromium")
    parser.add_argument("--scale", type=float, default=2.0)
    parser.add_argument("--padding", type=float, default=24.0)
    parser.add_argument("--transparent", action="store_true")
    parser.add_argument("--background", help="Override the scene background color")
    png_mode = parser.add_mutually_exclusive_group()
    png_mode.add_argument(
        "--embed-scene", action="store_true", help="Embed the full editable scene in --png",
    )
    png_mode.add_argument(
        "--flatten-png", action="store_true",
        help="Re-encode --png as pixels only; clear RGB where alpha is zero",
    )
    parser.add_argument("--frame", help="Export only the specified frame")
    parser.add_argument(
        "--frame-profile", choices=tuple(FRAME_STYLES), default="native",
        help="Whole-scene frame appearance (default: native)",
    )
    parser.add_argument("--frame-border-color", help="Opaque #RRGGBB frame border")
    parser.add_argument("--frame-border-width", type=float, help="1 to 24 scene units")
    parser.add_argument("--frame-label-color", help="Opaque #RRGGBB frame label")
    parser.add_argument("--frame-label-size", type=float, help="8 to 96 scene units")
    parser.add_argument("--frame-label-weight", type=int, choices=(400, 700))
    parser.add_argument("--frame-label-family", choices=("sans-serif", "monospace"))
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, OSError, ImportError, RuntimeError) as error:
        print(f"Render failed: {error}", file=sys.stderr)
        sys.exit(1)


def run(args: argparse.Namespace) -> None:
    """Validate output paths and render the original, unmodified scene."""
    if args.flatten_png and not args.png:
        raise ValueError("--flatten-png requires --png")
    if not args.svg and not args.png:
        raise ValueError("Specify --svg, --png, or both")
    if args.embed_scene and not args.png:
        raise ValueError("--embed-scene requires --png")
    if args.transparent and args.background:
        raise ValueError("--transparent and --background cannot be combined")
    if not math.isfinite(args.scale) or args.scale <= 0:
        raise ValueError("--scale must be a positive finite number")
    if not math.isfinite(args.padding) or args.padding < 0:
        raise ValueError("--padding must be a nonnegative finite number")
    style = resolve_frame_style(args)
    # Never overwrite the editable source or conflate SVG and PNG destinations.
    destinations = [path.resolve() for path in (args.svg, args.png) if path]
    if args.scene.resolve() in destinations or len(set(destinations)) != len(destinations):
        raise ValueError("Source, SVG, and PNG paths must be distinct")
    if args.flatten_png and args.svg and args.svg.exists():
        if any(path.exists() and args.svg.samefile(path) for path in (args.scene, args.png)):
            raise ValueError("Source, SVG, and flattened PNG must not share a file")
    # Limit the read itself, before JSON or Base64 can allocate more memory.
    with args.scene.open("rb") as stream:
        source = stream.read(MAX_SCENE_BYTES + 1)
    if len(source) > MAX_SCENE_BYTES:
        raise ValueError("Scene exceeds 8 MiB; reduce embedded asset sizes")
    data = json.loads(source.decode("utf-8"), object_pairs_hook=unique_keys)
    assets = resolve_image_assets(data)
    background = resolve_background(data, args.transparent, args.background)
    fonts = get_font_choices(data)
    markup, width, height = compile_scene(
        data, args.padding, args.transparent, fonts, args.background, args.frame,
        assets=assets, frame_style=style,
    )
    print("Renderer: Excalidraw SVG (non-native approximation)")
    print("Limitations: smooth shapes and approximate curves, corners, and text metrics")
    if args.frame is None:
        report_frame_contrast(data, style, args.frame_profile, background)
    for file_id, (_, _, size, digest) in assets.items():
        print(f"Image asset {short_repr(file_id)}: {size[0]} x {size[1]}, SHA-256 {digest}")
    metadata = scene_chunk(source) if args.embed_scene else b""
    for family, choice in fonts.items():
        print(choice["diagnostic"])
    if fonts and (not importlib.util.find_spec("PIL") or
                  any(not choice.get("path") for choice in fonts.values())):
        print("Text bounds use recorded scene boxes where font metrics are unavailable; inspect for overflow")
    elif fonts:
        print("Text bounds use Pillow font metrics; backend shaping can differ")
    if args.svg:
        args.svg.write_bytes(markup)
        print(f"Non-native SVG: {args.svg}")
        if args.flatten_png:
            print("The separate SVG is not flattened and may contain original image bytes")
    if args.png:
        pixel_width = math.ceil(width * args.scale)
        pixel_height = math.ceil(height * args.scale)
        if pixel_width * pixel_height > 100_000_000:
            raise ValueError("PNG exceeds 100 million pixels; reduce --scale")
        image_data = {url: raw for url, raw, _, _ in assets.values()}
        image, version = rasterize(
            markup, pixel_width, pixel_height, args, background, image_data,
        )
        if args.flatten_png:
            publish_flattened_png(args.png, image, (pixel_width, pixel_height))
        else:
            if metadata:
                image = insert_scene_chunk(image, metadata)
            args.png.write_bytes(image)
        print(f"PNG backend: {args.backend} ({version})")
        print(f"Non-native PNG: {args.png} ({pixel_width} x {pixel_height})")
        if args.flatten_png:
            print("Flattened PNG: no editable scene data; zero-alpha RGB cleared")
        if args.embed_scene:
            print("Full editable scene embedded, including off-frame elements and assets")
#endregion

#region VALIDATION
def verify_release(compiler: Path) -> None:
    """Check the compiler against the packaged release manifest before rendering."""
    manifest_path = compiler.with_name("release-manifest.json")
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        data = compiler.read_bytes()
        if len(data) != manifest["compiler"]["bytes"]:
            raise ValueError("compiler byte count does not match release manifest")
        if hashlib.sha256(data).hexdigest() != manifest["compiler"]["sha256"]:
            raise ValueError("compiler SHA-256 does not match release manifest")
        toolkit_version = manifest["agent_toolkit_version"]
        skill_version = manifest["skill_version"]
    except FileNotFoundError as error:
        raise ValueError(f"missing {error.filename}; retrieve both packaged resources") from error
    except (KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError(f"invalid release manifest {manifest_path}: {error}") from error
    print(f"Release verified: Agent Toolkit {toolkit_version}, "
          f"excalidraw-svg {skill_version}")


def validate_element(element: dict) -> None:
    """Reject unsupported visible semantics before emitting any output."""
    label = f"element {element.get('id', '<no id>')}"
    kind = element.get("type")
    allowed = SCENE_PROPERTIES | IMAGE_PROPERTIES if kind == "image" else SCENE_PROPERTIES
    unknown = set(element) - allowed
    if unknown:
        raise ValueError(f"{label}: unsupported properties {', '.join(sorted(unknown))}")
    if kind not in ELEMENT_TYPES:
        raise ValueError(f"{label}: unsupported type {kind!r}; use Full")
    if kind == "image":
        # Image appearance comes from the asset, not the shape style fields.
        validate_image_element(element, label)
        return
    if kind == "frame" and element.get("frameId") is not None:
        raise ValueError(f"{label}: nested frames are unsupported; use Full")
    if kind == "frame" and element.get("angle", 0) != 0:
        raise ValueError(f"{label}: rotated frames are unsupported; use Full")
    if kind == "frame" and any(key not in element for key in ("x", "y", "width", "height")):
        raise ValueError(f"{label}: frame geometry is incomplete")
    if kind == "frame" and element.get("name") is not None and not isinstance(element["name"], str):
        raise ValueError(f"{label}: frame name must be text or null")
    if kind != "frame" and element.get("roughness", 0) != 0:
        raise ValueError(f"{label}: roughness must be 0; use Full for hand drawing")
    if element.get("strokeStyle", "solid") not in {"solid", "dashed", "dotted"}:
        raise ValueError(f"{label}: unsupported strokeStyle")
    if element.get("fillStyle", "solid") not in {"solid", "hachure", "cross-hatch"}:
        raise ValueError(f"{label}: unsupported fillStyle")
    if element.get("roundness") and kind not in {"rectangle", "line", "arrow"}:
        raise ValueError(f"{label}: rounded {kind} is unsupported")
    if element.get("roundness") and kind in {"line", "arrow"} and element.get("elbowed"):
        raise ValueError(f"{label}: rounded elbow connectors are unsupported")
    if kind == "text":
        if not isinstance(element.get("text", ""), str):
            raise ValueError(f"{label}: text must be a string")
        if element.get("backgroundColor", "transparent") not in (None, "transparent"):
            raise ValueError(f"{label}: text background is unsupported")
        if element.get("strokeStyle", "solid") != "solid":
            raise ValueError(f"{label}: patterned text strokes are unsupported")
        if element.get("fontFamily", 6) not in FONT_NAMES:
            raise ValueError(f"{label}: only Nunito (6) and Cascadia (3) are supported")
        if element.get("textAlign", "left") not in {"left", "center", "right"}:
            raise ValueError(f"{label}: unsupported textAlign")
        if element.get("verticalAlign", "top") not in {"top", "middle", "bottom"}:
            raise ValueError(f"{label}: unsupported verticalAlign")
    if kind in {"line", "arrow"}:
        points = element.get("points")
        if not isinstance(points, list) or len(points) < 2:
            raise ValueError(f"{label}: provide at least two stored connector points")
        if element.get("backgroundColor", "transparent") not in (None, "transparent"):
            raise ValueError(f"{label}: filled lines are unsupported")
        if (element.get("startArrowhead") not in ARROWHEADS
                or element.get("endArrowhead") not in ARROWHEADS):
            raise ValueError(f"{label}: unsupported arrowhead; use Full")
        if kind == "line" and (element.get("startArrowhead") or element.get("endArrowhead")):
            raise ValueError(f"{label}: arrowheads on line elements are unsupported")
        for point in points:
            if not isinstance(point, list) or len(point) != 2:
                raise ValueError(f"{label}: malformed connector point")
            for coordinate in point:
                number(coordinate, label)
        if element.get("elbowed"):
            for start, end in zip(points, points[1:]):
                if start[0] != end[0] and start[1] != end[1]:
                    raise ValueError(f"{label}: elbow route contains a diagonal segment")
    for key in ("x", "y", "width", "height", "angle", "strokeWidth", "opacity"):
        number(element.get(key, {"strokeWidth": 1, "opacity": 100}.get(key, 0)), f"{label}: {key}")
    if element.get("width", 0) < 0 or element.get("height", 0) < 0:
        raise ValueError(f"{label}: negative dimensions are unsupported")
    if kind == "frame" and (element.get("width", 0) == 0 or element.get("height", 0) == 0):
        raise ValueError(f"{label}: frames need positive dimensions")
    if not 0 <= element.get("opacity", 100) <= 100 or element.get("strokeWidth", 1) < 0:
        raise ValueError(f"{label}: invalid opacity or stroke width")
    for key in ("strokeColor", "backgroundColor"):
        color = element.get(key)
        if color is not None and (not isinstance(color, str) or not COLOR.fullmatch(color)):
            raise ValueError(f"{label}: invalid or unsupported {key}")


def number(value: object, label: str) -> float:
    """Check that scene geometry contains a finite numeric value."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected a finite number")
    try:
        finite = math.isfinite(value)
    except OverflowError:
        finite = False
    if not finite:
        raise ValueError(f"{label}: expected a finite number")
    return float(value)


def unique_keys(pairs: list[tuple]) -> dict:
    """Reject ambiguous JSON objects, including duplicate file IDs."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key {key[:80]!r}")
        result[key] = value
    return result


def validate_image_element(element: dict, label: str) -> None:
    """Validate image placement and reject unsaved or rounded images."""
    for key in ("x", "y", "width", "height", "angle", "opacity"):
        default = {"angle": 0, "opacity": 100}.get(key)
        number(element.get(key, default), f"{label}: image {key}")
    if element["width"] <= 0 or element["height"] <= 0:
        raise ValueError(f"{label}: image needs positive width and height")
    if not 0 <= element.get("opacity", 100) <= 100:
        raise ValueError(f"{label}: invalid image opacity")
    if element.get("roundness"):
        raise ValueError(f"{label}: rounded image corners are unsupported; use Full")
    if element.get("status", "saved") != "saved":
        raise ValueError(f"{label}: image status is not saved; save the source asset in Excalidraw")


def resolve_image_geometry(
    element: dict, size: tuple[int, int],
) -> ImageGeometry:
    """Normalize native crop and signed scale against the decoded raster size."""
    label = f"element {short_repr(element.get('id'))}"
    scale = element.get("scale", [1, 1])
    if (
        not isinstance(scale, list) or len(scale) != 2
        or any(number(axis, f"{label}: image scale") not in (-1, 1) for axis in scale)
    ):
        raise ValueError(f"{label}: image scale must contain two signs (1 or -1)")
    flip_x, flip_y = scale
    viewport = (element["x"], element["y"], element["width"], element["height"])
    x, y, width, height = viewport
    crop = element.get("crop")
    raster = viewport
    if crop is not None:
        if not isinstance(crop, dict):
            raise ValueError(f"{label}: image crop must be an object or null")
        natural_width, natural_height = size
        for key, expected in zip(("naturalWidth", "naturalHeight"), size):
            value = number(crop.get(key), f"{label}: image crop {key}")
            if value != expected:
                raise ValueError(f"{label}: image crop {key} must match decoded size")
        crop_x, crop_width = resolve_crop_axis(crop, "x", "width", natural_width, label)
        crop_y, crop_height = resolve_crop_axis(crop, "y", "height", natural_height, label)
        factor_x, factor_y = width / crop_width, height / crop_height
        raster = (
            x - crop_x * factor_x, y - crop_y * factor_y,
            natural_width * factor_x, natural_height * factor_y,
        )
        if not all(0 < extent <= MAX_CROP_PROJECTION for extent in raster[2:]):
            raise ValueError(f"{label}: image crop projection is outside supported size")
    angle = element.get("angle", 0)
    geometry = ImageGeometry(viewport, raster, (flip_x, flip_y), angle)
    # Reflections translate by twice the viewport center before applying the sign.
    offset_x = 2 * x + width if flip_x < 0 else 0
    offset_y = 2 * y + height if flip_y < 0 else 0
    if not all(math.isfinite(value) for value in (
        *raster, raster[0] + raster[2], raster[1] + raster[3],
        offset_x, offset_y, math.degrees(angle),
        *(coordinate for corner in geometry.corners() for coordinate in corner),
    )):
        raise ValueError(f"{label}: image projection must have finite coordinates")
    return geometry


def resolve_crop_axis(
    crop: dict, origin_key: str, extent_key: str, limit: int, label: str,
) -> tuple[float, float]:
    """Validate a source axis and clamp only floating-point overrun."""
    origin = number(crop.get(origin_key), f"{label}: image crop {origin_key}")
    extent = number(crop.get(extent_key), f"{label}: image crop {extent_key}")
    # Allow eight ULPs at the intrinsic dimension, not a fraction of a pixel.
    remaining = limit - origin
    if (
        origin < 0 or remaining <= 0 or extent <= 0
        or extent - remaining > 8 * math.ulp(limit)
    ):
        raise ValueError(f"{label}: image crop {origin_key}/{extent_key} outside source")
    return origin, min(extent, remaining)


def resolve_image_assets(data: dict) -> dict:
    """Validate visible references once per asset, including off-frame images."""
    elements = data.get("elements") if isinstance(data, dict) else None
    if not isinstance(elements, list):
        return {}
    images = [
        e for e in elements
        if isinstance(e, dict) and e.get("type") == "image" and not e.get("isDeleted")
    ]
    if not images:
        return {}
    if len(images) > MAX_IMAGE_REFERENCES:
        raise ValueError("Scene exceeds 128 visible image references; split the scene")
    files = data.get("files", {})
    if not isinstance(files, dict):
        raise ValueError("Scene files must be an object keyed by image fileId")
    # Count repeats because raster backends can independently decode every placement.
    assets = {}
    pixels, inline_bytes = 0, 0
    for element in images:
        file_id = element.get("fileId")
        label = f"element {short_repr(element.get('id'))}, fileId {short_repr(file_id)}"
        if not isinstance(file_id, str) or not file_id or file_id not in files:
            raise ValueError(f"{label}: missing image reference in scene files")
        if file_id not in assets:
            assets[file_id] = decode_image(files[file_id], file_id, label)
        url, _, (width, height), _ = assets[file_id]
        pixels += width * height
        inline_bytes += len(url)
        if pixels > MAX_REFERENCED_PIXELS:
            raise ValueError(f"{label}: image references exceed 32 million decoded pixels")
        if inline_bytes > MAX_INLINE_BYTES:
            raise ValueError(f"{label}: image references exceed 16 MiB of inline URLs")
    return assets


def decode_image(entry: object, file_id: str, label: str) -> tuple:
    """Validate and fully decode a bounded raster without rewriting its bytes."""
    if not isinstance(entry, dict) or entry.get("id", file_id) != file_id:
        raise ValueError(f"{label}: file entry must be an object with a matching id")
    url = entry.get("dataURL")
    if not isinstance(url, str) or not url.startswith("data:"):
        raise ValueError(f"{label}: supply an inline data URL; URL and file paths are not allowed")
    header, separator, payload = url.partition(",")
    mime, _, encoding = header[5:].partition(";")
    if not separator or encoding != "base64" or not payload:
        raise ValueError(f"{label}: expected data:image/png;base64,... or data:image/jpeg;base64,...")
    if mime not in IMAGE_FORMATS:
        raise ValueError(f"{label}: unsupported image MIME type; use PNG or JPEG")
    if entry.get("mimeType", mime) != mime:
        raise ValueError(f"{label}: declared MIME type does not match the data URL")
    if len(payload) > MAX_BASE64_BYTES:
        raise ValueError(f"{label}: Base64 payload exceeds the 4 MiB decoded asset budget")
    try:
        raw = base64.b64decode(payload, validate=True)
    except (ValueError, TypeError) as error:
        raise ValueError(f"{label}: invalid Base64 in image data URL") from error
    if len(raw) > MAX_IMAGE_BYTES:
        raise ValueError(f"{label}: decoded asset exceeds 4 MiB")
    if base64.b64encode(raw).decode("ascii") != payload:
        raise ValueError(f"{label}: image data URL must use canonical Base64")
    signature = PNG_SIGNATURE if mime == "image/png" else b"\xff\xd8\xff"
    if not raw.startswith(signature):
        raise ValueError(f"{label}: MIME type does not match the decoded image signature")
    size = validate_image_content(raw, IMAGE_FORMATS[mime], label)
    return url, raw, size, hashlib.sha256(raw).hexdigest()


def validate_image_content(raw: bytes, image_format: str, label: str) -> tuple[int, int]:
    """Require a complete, static Pillow decode after checking intrinsic size."""
    try:
        from PIL import Image, ImageFile
    except ImportError as error:
        raise ValueError(f"{label}: embedded images require already-installed Pillow") from error
    if ImageFile.LOAD_TRUNCATED_IMAGES:
        raise ValueError(f"{label}: Pillow must be configured to reject truncated images")
    # Missing end markers can otherwise be tolerated by a decoder.
    if image_format == "PNG":
        validate_png_chunks(raw, label)
    elif not raw.endswith(b"\xff\xd9"):
        raise ValueError(f"{label}: truncated image or unexpected data after its end marker")
    try:
        with Image.open(io.BytesIO(raw), formats=(image_format,)) as image:
            width, height = image.size
            validate_image_size(width, height, label)
            if image.get_format_mimetype() != "image/" + image_format.lower():
                raise ValueError(f"{label}: image must be a static {image_format}")
            if getattr(image, "n_frames", 1) != 1:
                raise ValueError(f"{label}: animated or multi-frame images are unsupported")
            if image_format == "PNG" and image.mode not in {"1", "L", "LA", "P", "RGB", "RGBA"}:
                raise ValueError(f"{label}: unsupported PNG mode; use an 8-bit PNG")
            if image_format == "JPEG" and image.mode not in {"L", "RGB"}:
                raise ValueError(f"{label}: unsupported JPEG mode; use grayscale or RGB")
            image.load()
            if image.getexif().get(274, 1) != 1:
                raise ValueError(f"{label}: EXIF orientation is unsupported; supply upright pixels")
    except Image.DecompressionBombError as error:
        raise ValueError(f"{label}: excessive decoded image dimensions") from error
    except (OSError, SyntaxError, EOFError, struct.error) as error:
        raise ValueError(f"{label}: corrupted or truncated {image_format} image data") from error
    return width, height


def validate_image_size(width: int, height: int, label: str) -> None:
    """Reject invalid dimensions or excessive pixel counts before decoding."""
    if not (0 < width <= MAX_IMAGE_EDGE and 0 < height <= MAX_IMAGE_EDGE
            and width * height <= MAX_IMAGE_PIXELS):
        raise ValueError(
            f"{label}: invalid or excessive image dimensions {width} x {height}; "
            "use at most 8192 pixels per edge and 16 million pixels"
        )


def validate_png_chunks(raw: bytes, label: str) -> None:
    """Check chunk boundaries and CRCs through the only allowed IEND."""
    if len(raw) < 33 or raw[8:16] != b"\x00\x00\x00\x0dIHDR":
        raise ValueError(f"{label}: invalid or truncated PNG header")
    validate_image_size(*struct.unpack_from(">II", raw, 16), label)
    view = memoryview(raw)
    offset = 8
    while offset + 12 <= len(raw):
        length, kind = struct.unpack_from(">I4s", raw, offset)
        end = offset + 8 + length
        if end + 4 > len(raw):
            break
        if zlib.crc32(view[offset + 4:end]) != struct.unpack_from(">I", raw, end)[0]:
            raise ValueError(f"{label}: corrupted or truncated PNG chunk (CRC mismatch)")
        if kind == b"IEND" and length == 0 and end + 4 == len(raw):
            return
        if kind == b"IEND":
            break
        offset = end + 4
    raise ValueError(f"{label}: truncated PNG or unexpected data after IEND")
#endregion

#region SVG COMPILER
def resolve_background(data: dict, transparent: bool, override: str | None) -> str | None:
    """Resolve the scene background once for vector and raster rendering."""
    if transparent:
        return None
    if not isinstance(data, dict):
        raise ValueError("Expected an Excalidraw scene object")
    background = override or data.get("appState", {}).get("viewBackgroundColor", "#ffffff")
    if not isinstance(background, str) or not COLOR.fullmatch(background):
        raise ValueError("Unsupported scene background color")
    return background


def resolve_frame_style(args: argparse.Namespace) -> FrameStyle:
    """Apply explicit paint overrides and reject invalid values before rendering."""
    overrides = {
        field: getattr(args, "frame_" + field)
        for field in FrameStyle._fields if getattr(args, "frame_" + field) is not None
    }
    for field in ("border_color", "label_color"):
        if field in overrides and not FRAME_COLOR.fullmatch(overrides[field]):
            raise ValueError(f"--frame-{field.replace('_', '-')} requires opaque #RRGGBB")
    for field, minimum, maximum in (("border_width", 1, 24), ("label_size", 8, 96)):
        if field in overrides and not minimum <= overrides[field] <= maximum:
            flag = field.replace("_", "-")
            raise ValueError(f"--frame-{flag} must be finite and between {minimum} and {maximum}")
    return FRAME_STYLES[args.frame_profile]._replace(**overrides)


def relative_luminance(color: str) -> float:
    """Convert an opaque hexadecimal sRGB color to relative luminance."""
    rgb = color[1:]
    if len(rgb) == 3:
        rgb = "".join(channel * 2 for channel in rgb)
    srgb = [int(rgb[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in srgb
    ]
    return sum(channel * weight for channel, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def report_frame_contrast(
    data: dict, style: FrameStyle, profile: str, background: str | None,
) -> None:
    """Report canvas-only ratios when the rendered canvas is known and opaque."""
    frames = [
        element for element in data["elements"]
        if element["type"] == "frame" and not element.get("isDeleted")
    ]
    if not frames:
        return
    settings = data.get("appState", {}).get("frameRendering") or {}
    checks = []
    if settings.get("outline", True):
        checks.append(("border", style.border_color, 3))
    if settings.get("name", True) and any(frame.get("name") for frame in frames):
        checks.append(("label", style.label_color, 4.5))
    if not checks:
        return

    # Compare only against the canvas, not arbitrary neighboring artwork.
    color, alpha = split_hex_alpha(background)
    if not color or not color.startswith("#") or alpha not in (None, 1):
        print(f"Frame profile {profile}: contrast unverified; check the final background")
        return
    canvas = relative_luminance(color)
    for role, foreground, target in checks:
        dark, light = sorted((relative_luminance(foreground), canvas))
        ratio = (light + 0.05) / (dark + 0.05)
        status = "meets target" if ratio >= target else "below target"
        print(f"Frame profile {profile}: {role} canvas contrast {ratio:.2f}:1 "
              f"({status} {target:g}:1); check adjacent artwork")


def compile_scene(
    data: dict, padding: float, transparent: bool, fonts: dict | None = None,
    background_override: str | None = None, frame_id: str | None = None,
    *, assets: dict | None = None, frame_style: FrameStyle = FRAME_STYLES["native"],
) -> tuple[bytes, float, float]:
    """Create SVG markup with conservative bounds and no external resources."""
    if not isinstance(data, dict) or data.get("type") != "excalidraw":
        raise ValueError("Expected an Excalidraw scene object")
    if not isinstance(data.get("elements"), list):
        raise ValueError("Scene elements must be an array")
    if any(not isinstance(e, dict) for e in data["elements"]):
        raise ValueError("Each scene element must be an object")
    elements = [e for e in data["elements"] if not e.get("isDeleted")]
    if not elements:
        raise ValueError("Scene has no visible elements")
    for element in elements:
        validate_element(element)
    assets = resolve_image_assets(data) if assets is None else assets
    # Validate every placement before selection can hide any of the images.
    images = {
        index: resolve_image_geometry(element, assets[element["fileId"]][2])
        for index, element in enumerate(elements) if element["type"] == "image"
    }
    # Resolve frame membership before measuring or emitting any content.
    frames = {element.get("id"): element for element in elements if element["type"] == "frame"}
    if len(frames) != sum(element["type"] == "frame" for element in elements):
        raise ValueError("Frame IDs must be unique")
    if any(not ident for ident in frames):
        raise ValueError("Every frame needs an ID")
    for element in elements:
        parent = element.get("frameId")
        if parent is not None and parent not in frames:
            raise ValueError(f"element {element.get('id')}: missing visible frame {parent}")
    selected = frames.get(frame_id) if frame_id is not None else None
    if frame_id is not None and selected is None:
        raise ValueError(f"No visible frame has ID {frame_id!r}")
    frame_settings = data.get("appState", {}).get("frameRendering", {}) or {}
    if not isinstance(frame_settings, dict):
        raise ValueError("appState.frameRendering must be an object")
    if frames and (frame_settings.get("enabled") is False or frame_settings.get("clip") is False):
        raise ValueError("Disabled frame clipping is unsupported; use Full")
    # Include rotation, stroke, and arrowhead extents in conservative scene bounds.
    fonts = fonts if fonts is not None else get_font_choices(data)
    labels_visible = not selected and frame_settings.get("name", True)
    frame_font = {}
    label_face = None
    if labels_visible and any(frame.get("name") for frame in frames.values()):
        frame_font = choose_frame_font(frame_style)
        if frame_font:
            try:
                label_face = load_text_face(frame_font, frame_style.label_size)
            except (ImportError, OSError, TypeError, ValueError):
                pass  # The bounds pass reports which labels used the estimate.
    boxes = []
    hidden_images = set()
    for index, element in enumerate(elements):
        if selected and element.get("frameId") != frame_id:
            continue
        image = images.get(index)
        if element["type"] == "frame":
            bounds = styled_frame_bounds(
                element, frame_settings, frame_style, frame_font, label_face,
            )
        elif image is not None:
            corners = image.corners()
            xs, ys = zip(*corners)
            bounds = (min(xs), min(ys), max(xs), max(ys))
        else:
            bounds = element_bounds(element, fonts)
        if element.get("frameId"):
            parent = frames[element["frameId"]]
            bounds = (max(bounds[0], parent["x"]), max(bounds[1], parent["y"]),
                      min(bounds[2], parent["x"] + parent["width"]),
                      min(bounds[3], parent["y"] + parent["height"]))
            if image is not None and not overlaps_frame(image, corners, parent):
                hidden_images.add(index)
                continue
            if bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
                continue
        boxes.append(bounds)
    if selected:
        left, top = selected["x"], selected["y"]
        right, bottom = left + selected["width"], top + selected["height"]
    else:
        left = min(box[0] for box in boxes) - padding
        top = min(box[1] for box in boxes) - padding
        right = max(box[2] for box in boxes) + padding
        bottom = max(box[3] for box in boxes) + padding
    width = max(1, right - left)
    height = max(1, bottom - top)
    root = xml.Element(f"{{{SVG}}}svg", {
        "width": str(width), "height": str(height),
        "viewBox": f"{left} {top} {width} {height}",
    })
    xml.SubElement(root, f"{{{SVG}}}desc").text = (
        "Non-native Excalidraw SVG approximation; preserve the editable scene."
    )
    background = resolve_background(data, transparent, background_override)
    if background is not None:
        xml.SubElement(root, f"{{{SVG}}}rect", {
            "x": str(left), "y": str(top), "width": str(width),
            "height": str(height), "fill": background,
            "data-excalidraw-svg-canvas": "true",
        })
    definitions = xml.SubElement(root, f"{{{SVG}}}defs")
    clip_ids = {}
    for index, (ident, frame) in enumerate(frames.items()):
        clip_id = f"frame-clip-{index}"
        clip_ids[ident] = clip_id
        clip = xml.SubElement(definitions, f"{{{SVG}}}clipPath", {
            "id": clip_id, "clipPathUnits": "userSpaceOnUse",
        })
        xml.SubElement(clip, f"{{{SVG}}}rect", {
            "x": str(frame["x"]), "y": str(frame["y"]),
            "width": str(frame["width"]), "height": str(frame["height"]),
            "rx": str(frame_radius(frame)),
        })
    for index, element in enumerate(elements):
        if index in hidden_images or (selected and element.get("frameId") != frame_id):
            continue
        if element["type"] == "frame":
            emit_frame(root, element, frame_settings, frame_style, frame_font)
        else:
            target = root
            if element.get("frameId"):
                target = xml.SubElement(root, f"{{{SVG}}}g", {
                    "clip-path": f"url(#{clip_ids[element['frameId']]})",
                })
            if index in images:
                emit_image(
                    target, definitions, element, index,
                    images[index], assets[element["fileId"]][0],
                )
            else:
                emit_element(target, definitions, element, index, fonts)
    # Express alpha-bearing colors in SVG attributes understood by both backends.
    for node in root.iter():
        for attribute in ("fill", "stroke"):
            color, alpha = split_hex_alpha(node.get(attribute))
            if alpha is not None:
                node.set(attribute, color)
                opacity = float(node.get(f"{attribute}-opacity", "1")) * alpha
                node.set(f"{attribute}-opacity", str(opacity))
    markup = xml.tostring(root, encoding="utf-8", xml_declaration=True)
    if len(markup) > MAX_SVG_BYTES:
        raise ValueError("SVG exceeds 24 MiB; reduce repeated images or split the scene")
    return markup, width, height


def frame_radius(frame: dict) -> float:
    """Return the shared radius for frame clipping and visibility."""
    return min(8, frame["width"] / 2, frame["height"] / 2)


def overlaps_frame(
    image: ImageGeometry, corners: list[tuple[float, float]], frame: dict,
) -> bool:
    """Test the viewport against the frame's inset rectangle dilated by its radius."""
    radius = frame_radius(frame)
    left, top = frame["x"] + radius, frame["y"] + radius
    right = frame["x"] + frame["width"] - radius
    bottom = frame["y"] + frame["height"] - radius
    inset = [(left, top), (right, top), (right, bottom), (left, bottom)]
    x, y, width, height = image.viewport
    center_x, center_y = x + width / 2, y + height / 2
    cosine, sine = math.cos(image.angle), math.sin(image.angle)
    # Project the frame corners onto the image axes for a separating-axis test.
    local = [
        ((fx - center_x) * cosine + (fy - center_y) * sine,
         (fy - center_y) * cosine - (fx - center_x) * sine)
        for fx, fy in inset
    ]
    image_x, image_y = zip(*corners)
    local_x, local_y = zip(*local)
    half_width, half_height = width / 2, height / 2
    if (
        min(image_x) <= right and max(image_x) >= left
        and min(image_y) <= bottom and max(image_y) >= top
        and min(local_x) <= half_width and max(local_x) >= -half_width
        and min(local_y) <= half_height and max(local_y) >= -half_height
    ):
        return True

    # For disjoint rectangles the closest pair includes a vertex of either one.
    return any(
        math.hypot(max(left - px, px - right, 0), max(top - py, py - bottom, 0))
        < radius
        for px, py in corners
    ) or any(
        math.hypot(max(abs(px) - half_width, 0), max(abs(py) - half_height, 0))
        < radius
        for px, py in local
    )


def split_hex_alpha(color: str | None) -> tuple[str | None, float | None]:
    """Separate four- and eight-digit hex colors into RGB and opacity."""
    if not color or not color.startswith("#"):
        return color, None
    if len(color) == 5:
        return "#" + "".join(character * 2 for character in color[1:4]), int(color[4] * 2, 16) / 255
    if len(color) == 9:
        return color[:7], int(color[7:9], 16) / 255
    return color, None


def element_bounds(element: dict, fonts: dict | None = None) -> tuple[float, float, float, float]:
    """Return visual bounds for the rendered geometry in scene coordinates."""
    x, y = element.get("x", 0), element.get("y", 0)
    width, height = element.get("width", 0), element.get("height", 0)
    cx, cy = x + width / 2, y + height / 2
    angle = element.get("angle", 0)
    rotate = lambda point: (
        cx + (point[0] - cx) * math.cos(angle) - (point[1] - cy) * math.sin(angle),
        cy + (point[0] - cx) * math.sin(angle) + (point[1] - cy) * math.cos(angle),
    )
    kind = element["type"]
    margin = 0 if kind == "image" else element.get("strokeWidth", 1) / 2 + 1
    if kind in {"line", "arrow"}:
        points = [rotate((x + point[0], y + point[1])) for point in element["points"]]
        rotated = connector_extrema(points, bool(element.get("roundness")))
        if kind == "arrow":
            for tip, previous, style in ((points[0], points[1], element.get("startArrowhead")),
                                         (points[-1], points[-2], element.get("endArrowhead"))):
                rotated.extend(arrowhead_extrema(tip, previous, style, element.get("strokeWidth", 1)))
    elif kind == "ellipse":
        radius_x, radius_y = width / 2, height / 2
        extent_x = math.hypot(radius_x * math.cos(angle), radius_y * math.sin(angle))
        extent_y = math.hypot(radius_x * math.sin(angle), radius_y * math.cos(angle))
        rotated = [(cx - extent_x, cy - extent_y), (cx + extent_x, cy + extent_y)]
    else:
        if kind == "text":
            x, y, width, height = text_bounds(element, fonts or {})
            margin = 2
        corners = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
        if kind == "diamond":
            corners = [(cx, y), (x + width, cy), (cx, y + height), (x, cy)]
        rotated = [rotate(point) for point in corners]
    return (
        min(p[0] for p in rotated) - margin, min(p[1] for p in rotated) - margin,
        max(p[0] for p in rotated) + margin, max(p[1] for p in rotated) + margin,
    )


def connector_extrema(points: list[tuple], curved: bool) -> list[tuple]:
    """Find extrema of the same quadratic segments emitted by the compiler."""
    if not curved or len(points) <= 2:
        return list(points)
    extrema = [points[0], points[-1]]
    start = points[0]
    for index in range(1, len(points) - 1):
        control, following = points[index], points[index + 1]
        end = ((control[0] + following[0]) / 2, (control[1] + following[1]) / 2)
        extrema.append(end)
        for axis in (0, 1):
            denominator = start[axis] - 2 * control[axis] + end[axis]
            if denominator:
                position = (start[axis] - control[axis]) / denominator
                if 0 < position < 1:
                    extrema.append(tuple(
                        (1 - position) ** 2 * start[i]
                        + 2 * (1 - position) * position * control[i]
                        + position ** 2 * end[i] for i in (0, 1)
                    ))
        start = end
    return extrema


def arrowhead_extrema(tip: tuple, previous: tuple, style: str | None, width: float) -> list[tuple]:
    """Calculate the emitted arrowhead's geometric bounds before its stroke."""
    if style is None:
        return []
    dx, dy = tip[0] - previous[0], tip[1] - previous[1]
    length = math.hypot(dx, dy)
    if not length:
        raise ValueError("Arrowhead has a zero-length end segment")
    ux, uy = dx / length, dy / length
    size = max(10, width * 4)
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    if style == "dot":
        radius = size * 0.4
        return [(bx - radius, by - radius), (bx + radius, by + radius)]
    if style == "bar":
        return [(tip[0] - uy * size / 2, tip[1] + ux * size / 2),
                (tip[0] + uy * size / 2, tip[1] - ux * size / 2)]
    return [tip, (bx - uy * size * 0.45, by + ux * size * 0.45),
            (bx + uy * size * 0.45, by - ux * size * 0.45)]


def text_bounds(element: dict, fonts: dict) -> tuple[float, float, float, float]:
    """Measure aligned text with the selected local font when Pillow is available."""
    x, y = element.get("x", 0), element.get("y", 0)
    width, height = element.get("width", 0), element.get("height", 0)
    choice = fonts.get(element.get("fontFamily", 6), {})
    path = choice.get("path")
    if not path:
        return x, y, width, height
    try:
        size = element.get("fontSize", 20)
        font = load_text_face(choice, size)
        lines = element.get("text", "").split("\n")
        line_height = size * element.get("lineHeight", 1.25)
        align = element.get("textAlign", "left")
        anchor = x + {"left": 0, "center": width / 2, "right": width}[align]
        offset = {"top": 0, "middle": (height - line_height * len(lines)) / 2,
                  "bottom": height - line_height * len(lines)}[element.get("verticalAlign", "top")]
        boxes = []
        for index, line in enumerate(lines):
            advance, (left, top, right, bottom) = measure_text_line(font, line)
            origin = anchor - {"left": 0, "center": advance / 2, "right": advance}[align]
            baseline = y + offset + size * 0.85 + index * line_height
            boxes.append((origin + left, baseline + top, origin + right, baseline + bottom))
        left = min(box[0] for box in boxes)
        top = min(box[1] for box in boxes)
        right = max(box[2] for box in boxes)
        bottom = max(box[3] for box in boxes)
        return left, top, max(0, right - left), max(0, bottom - top)
    except (ImportError, OSError, ValueError, TypeError):
        return x, y, width, height


def load_text_face(choice: dict, size: float) -> object:
    """Open the resolved font above output scale for fractional scene geometry."""
    from PIL import ImageFont

    # Preserve the selected face in font collections as well as standalone files.
    pixels = max(1, round(size * TEXT_METRIC_SCALE))
    return ImageFont.truetype(choice["path"], pixels, index=choice.get("index", 0))


def measure_text_line(
    face: object, text: str,
) -> tuple[float, tuple[float, float, float, float]]:
    """Read the advance and baseline-relative ink, including glyph overhang."""
    ink = face.getbbox(text, anchor="ls")
    return face.getlength(text) / TEXT_METRIC_SCALE, tuple(
        coordinate / TEXT_METRIC_SCALE for coordinate in ink
    )


def frame_label_baseline(frame: dict, settings: dict, style: FrameStyle) -> float:
    """Leave a gap between the label baseline and a thick visible border."""
    half_stroke = style.border_width / 2 if settings.get("outline", True) else 0
    return frame["y"] - max(5, half_stroke + 4)


def styled_frame_bounds(
    frame: dict, settings: dict, style: FrameStyle, font: dict, face: object | None,
) -> tuple[float, float, float, float]:
    """Combine the frame rectangle, visible outline, and visible label bounds."""
    x, y, width, height = (frame[key] for key in ("x", "y", "width", "height"))
    margin = style.border_width / 2 + 1 if settings.get("outline", True) else 0
    left, top = x - margin, y - margin
    right, bottom = x + width + margin, y + height + margin
    if not settings.get("name", True):
        return left, top, right, bottom
    label = re.sub(r"[ \t\r\n]+", " ", frame.get("name") or "").strip(" ")
    if not label:
        return left, top, right, bottom

    # Baseline-relative ink captures the actual ascenders, descenders, and side bearings.
    size = style.label_size
    baseline = frame_label_baseline(frame, settings, style)
    label_id = short_repr(frame.get("id"))
    ink = measure_frame_label(face, label)
    if ink is None:
        print(f"Frame label {label_id}: estimated bounds; reliable font or glyph metrics unavailable")
        advance = size * sum(
            2 if unicodedata.east_asian_width(char) in ("W", "F") else 1.25
            for char in label
        )
        ink = (-size / 3, -1.4 * size, advance + size / 3, size / 2)
    else:
        print(f"Frame label {label_id}: measured bounds using {font['selected']} "
              f"({size:g} px, weight {style.label_weight}); actual backend glyphs may differ")

    # Allow shaping and pixel-rounding differences without reserving a second text box.
    guard = max(2, size / 16)
    return (
        min(left, x + ink[0] - guard), min(top, baseline + ink[1] - guard),
        max(right, x + ink[2] + guard), max(bottom, baseline + ink[3] + guard),
    )


def measure_frame_label(
    face: object | None, label: str,
) -> tuple[float, float, float, float] | None:
    """Measure one line, or defer to an estimate if the face lacks glyphs."""
    if face is None:
        return None
    try:
        # Do not measure replacement boxes as if they were backend fallback glyphs.
        non_ascii = {char for char in label if ord(char) > 127 and char.isprintable()}
        if non_ascii:
            missing_mask = bytes(face.getmask("\U0010ffff"))
            if any(bytes(face.getmask(char)) == missing_mask for char in non_ascii):
                return None
        advance, (left, top, right, bottom) = measure_text_line(face, label)
        return min(0, left), top, max(advance, right), bottom
    except (OSError, TypeError, ValueError):
        return None


def emit_frame(
    root: xml.Element, frame: dict, settings: dict, style: FrameStyle, font: dict,
) -> None:
    """Draw a frame outline and label without changing child stacking order."""
    x, y, width, height = (frame[key] for key in ("x", "y", "width", "height"))
    if settings.get("outline", True):
        xml.SubElement(root, f"{{{SVG}}}rect", {
            "x": str(x), "y": str(y), "width": str(width), "height": str(height),
            "rx": str(min(8, width / 2, height / 2)),
            "fill": "none", "stroke": style.border_color,
            "stroke-width": f"{style.border_width:g}",
        })
    if settings.get("name", True) and frame.get("name"):
        family = style.label_family
        if font:
            family = f"{font['selected']}, {family}"
        label = xml.SubElement(root, f"{{{SVG}}}text", {
            "x": str(x), "y": str(frame_label_baseline(frame, settings, style)),
            "font-family": family, "font-size": f"{style.label_size:g}",
            "fill": style.label_color,
        })
        if style.label_weight != 400:
            label.set("font-weight", str(style.label_weight))
        label.text = frame["name"]


def emit_element(
    root: xml.Element, definitions: xml.Element, element: dict, index: int, fonts: dict,
) -> None:
    """Emit a supported element and its local fill or arrowhead geometry."""
    kind = element["type"]
    x, y = element.get("x", 0), element.get("y", 0)
    width, height = element.get("width", 0), element.get("height", 0)
    stroke = element.get("strokeColor") or "#000000"
    fill = element.get("backgroundColor") or "transparent"
    if fill == "transparent":
        fill = "none"
    stroke_width = element.get("strokeWidth", 1)
    group = xml.SubElement(root, f"{{{SVG}}}g", {
        "opacity": str(element.get("opacity", 100) / 100),
        "transform": (
            f"rotate({math.degrees(element.get('angle', 0))} "
            f"{x + width / 2} {y + height / 2})"
        ),
    })
    if fill != "none" and element.get("fillStyle", "solid") != "solid":
        pattern_id = f"pattern-{index}"
        pattern = xml.SubElement(definitions, f"{{{SVG}}}pattern", {
            "id": pattern_id, "patternUnits": "userSpaceOnUse", "width": "8", "height": "8",
        })
        path = "M -2 2 L 2 -2 M 0 8 L 8 0 M 6 10 L 10 6"
        if element["fillStyle"] == "cross-hatch":
            path += " M -2 6 L 2 10 M 0 0 L 8 8 M 6 -2 L 10 2"
        xml.SubElement(pattern, f"{{{SVG}}}path", {
            "d": path, "stroke": fill, "stroke-width": "0.8", "fill": "none",
        })
        fill = f"url(#{pattern_id})"
    attrs = {"stroke": stroke, "fill": fill, "stroke-width": str(stroke_width),
             "stroke-linecap": "round", "stroke-linejoin": "round"}
    style = element.get("strokeStyle", "solid")
    if style != "solid":
        attrs["stroke-dasharray"] = (
            f"{stroke_width * 4} {stroke_width * 3}" if style == "dashed"
            else f"0.01 {max(stroke_width * 2.5, 1)}"
        )
    if kind == "rectangle":
        attrs.update({"x": str(x), "y": str(y), "width": str(width), "height": str(height)})
        if element.get("roundness"):
            attrs["rx"] = str(min(width, height) * 0.15)
        xml.SubElement(group, f"{{{SVG}}}rect", attrs)
    elif kind == "ellipse":
        attrs.update({"cx": str(x + width / 2), "cy": str(y + height / 2),
                      "rx": str(width / 2), "ry": str(height / 2)})
        xml.SubElement(group, f"{{{SVG}}}ellipse", attrs)
    elif kind == "diamond":
        attrs["points"] = (
            f"{x + width / 2},{y} {x + width},{y + height / 2} "
            f"{x + width / 2},{y + height} {x},{y + height / 2}"
        )
        xml.SubElement(group, f"{{{SVG}}}polygon", attrs)
    elif kind in {"line", "arrow"}:
        emit_connector(group, element, attrs)
    else:
        emit_text(group, element, fonts)


def emit_image(
    root: xml.Element, definitions: xml.Element, element: dict, index: int,
    geometry: ImageGeometry, image_url: str,
) -> None:
    """Project the original image, reflect it within the viewport, and rotate."""
    x, y, width, height = geometry.viewport
    group = xml.SubElement(root, f"{{{SVG}}}g", {
        "opacity": str(element.get("opacity", 100) / 100),
        "transform": (
            f"rotate({math.degrees(geometry.angle)} {x + width / 2} {y + height / 2})"
        ),
    })
    clip_id = f"image-clip-{index}"
    clip = xml.SubElement(definitions, f"{{{SVG}}}clipPath", {
        "id": clip_id, "clipPathUnits": "userSpaceOnUse",
    })
    attributes = ("x", "y", "width", "height")
    xml.SubElement(clip, f"{{{SVG}}}rect", dict(zip(attributes, map(str, geometry.viewport))))
    image = xml.SubElement(group, f"{{{SVG}}}image", {
        **dict(zip(attributes, map(str, geometry.raster))),
        "clip-path": f"url(#{clip_id})",
        "preserveAspectRatio": "none", f"{{{XLINK}}}href": image_url,
    })
    if geometry.scale != (1, 1):
        flip_x, flip_y = geometry.scale
        dx = 2 * x + width if flip_x < 0 else 0
        dy = 2 * y + height if flip_y < 0 else 0
        # The clip is outside the reflection, but inside the element rotation.
        group.set("clip-path", image.attrib.pop("clip-path"))
        image.set("transform", f"matrix({flip_x} 0 0 {flip_y} {dx} {dy})")


def emit_connector(group: xml.Element, element: dict, attrs: dict) -> None:
    """Draw stored routes and approximate smooth connectors with quadratic curves."""
    x, y = element.get("x", 0), element.get("y", 0)
    points = [(x + p[0], y + p[1]) for p in element["points"]]
    attrs["fill"] = "none"
    path = f"M {points[0][0]} {points[0][1]}"
    curved = bool(element.get("roundness")) and not element.get("elbowed")
    if curved and len(points) > 2:
        for index in range(1, len(points) - 1):
            current, following = points[index], points[index + 1]
            target = ((current[0] + following[0]) / 2, (current[1] + following[1]) / 2)
            path += f" Q {current[0]} {current[1]} {target[0]} {target[1]}"
        path += f" L {points[-1][0]} {points[-1][1]}"
    else:
        for point in points[1:]:
            path += f" L {point[0]} {point[1]}"
    attrs["d"] = path
    xml.SubElement(group, f"{{{SVG}}}path", attrs)
    if element["type"] == "arrow":
        emit_arrowhead(group, points[0], points[1], element.get("startArrowhead"), attrs)
        emit_arrowhead(group, points[-1], points[-2], element.get("endArrowhead"), attrs)


def emit_arrowhead(
    group: xml.Element, tip: tuple, previous: tuple, style: str | None, attrs: dict
) -> None:
    """Draw a documented arrowhead aligned to the final stored segment."""
    if style is None:
        return
    dx, dy = tip[0] - previous[0], tip[1] - previous[1]
    length = math.hypot(dx, dy)
    if not length:
        raise ValueError("Arrowhead has a zero-length end segment")
    ux, uy = dx / length, dy / length
    size = max(10, float(attrs["stroke-width"]) * 4)
    bx, by = tip[0] - ux * size, tip[1] - uy * size
    left = (bx - uy * size * 0.45, by + ux * size * 0.45)
    right = (bx + uy * size * 0.45, by - ux * size * 0.45)
    head = {"stroke": attrs["stroke"], "stroke-width": attrs["stroke-width"],
            "stroke-linejoin": "round", "stroke-linecap": "round"}
    if style == "dot":
        head.update({"cx": str(bx), "cy": str(by), "r": str(size * 0.4), "fill": attrs["stroke"]})
        xml.SubElement(group, f"{{{SVG}}}circle", head)
    elif style == "bar":
        head.update({
            "d": (
                f"M {tip[0] - uy * size / 2} {tip[1] + ux * size / 2} "
                f"L {tip[0] + uy * size / 2} {tip[1] - ux * size / 2}"
            ),
            "fill": "none",
        })
        xml.SubElement(group, f"{{{SVG}}}path", head)
    else:
        head["d"] = f"M {left[0]} {left[1]} L {tip[0]} {tip[1]} L {right[0]} {right[1]}"
        if style != "arrow":
            head["d"] += " Z"
        head["fill"] = attrs["stroke"] if style == "triangle" else "none"
        xml.SubElement(group, f"{{{SVG}}}path", head)


def emit_text(group: xml.Element, element: dict, fonts: dict) -> None:
    """Preserve multiline scene text and approximate its recorded alignment."""
    x, y = element.get("x", 0), element.get("y", 0)
    width, height = element.get("width", 0), element.get("height", 0)
    size = number(element.get("fontSize", 20), "fontSize")
    line_height = number(element.get("lineHeight", 1.25), "lineHeight") * size
    if size <= 0 or line_height <= 0:
        raise ValueError("Text fontSize and lineHeight must be positive")
    align = element.get("textAlign", "left")
    anchor = {"left": "start", "center": "middle", "right": "end"}[align]
    tx = x + {"left": 0, "center": width / 2, "right": width}[align]
    lines = element.get("text", "").split("\n")
    offset = {"top": 0, "middle": (height - line_height * len(lines)) / 2,
              "bottom": height - line_height * len(lines)}[element.get("verticalAlign", "top")]
    family = element.get("fontFamily", 6)
    choice = fonts.get(family, {})
    ordered = [choice.get("selected", FONT_FALLBACKS[family][-1])]
    ordered += [name for name in FONT_FALLBACKS[family] if name not in ordered]
    text = xml.SubElement(group, f"{{{SVG}}}text", {
        "font-family": ", ".join(
            name if name in ("monospace", "sans-serif") else f'"{name}"'
            for name in ordered
        ),
        "font-size": str(size), "data-font-role": str(family),
        "fill": element.get("strokeColor") or "#000000", "text-anchor": anchor,
        "xml:space": "preserve",
    })
    for index, line in enumerate(lines):
        span = xml.SubElement(text, f"{{{SVG}}}tspan", {
            "x": str(tx), "y": str(y + offset + size * 0.85 + index * line_height),
        })
        span.text = line
#endregion

#region RASTERIZATION AND METADATA
def get_font_choices(data: dict) -> dict:
    """Resolve available role-specific families without changing the source scene."""
    if not isinstance(data, dict) or not isinstance(data.get("elements"), list):
        return {}
    families = {e.get("fontFamily", 6) for e in data["elements"]
                if isinstance(e, dict) and e.get("type") == "text" and not e.get("isDeleted")}
    return {family: choose_font(family) for family in sorted(families) if family in FONT_NAMES}


def choose_frame_font(style: FrameStyle) -> dict:
    """Resolve the requested CSS generic and weight to a locally usable face."""
    bold = style.label_weight == 700
    command = shutil.which("fc-match")
    if command:
        weight = "bold" if bold else "regular"
        match = subprocess.run(
            [command, "-f", "%{family[0]}|%{file}|%{index}",
             f"{style.label_family}:weight={weight}"],
            capture_output=True, text=True, check=False,
        )
        parts = match.stdout.strip().split("|")
        if match.returncode == 0 and len(parts) == 3:
            name, path, index = parts
            if name and Path(path).is_file() and index.isdecimal():
                return {"selected": name, "path": path, "index": int(index)}
    if os.name == "nt":
        # Use separate regular and bold files, never synthetic regular-face metrics.
        if style.label_family == "monospace":
            family, filename = "Consolas", "consolab.ttf" if bold else "consola.ttf"
        else:
            family, filename = "Arial", "arialbd.ttf" if bold else "arial.ttf"
        path = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / filename
        if path.is_file():
            return {"selected": family, "path": str(path)}
    return {}


def choose_font(family: int) -> dict:
    """Select the first locally available candidate and report fontconfig evidence."""
    requested = FONT_NAMES[family]
    command = shutil.which("fc-match")
    if command:
        for candidate in FONT_FALLBACKS[family]:
            result = subprocess.run(
                [command, "-f", "%{family[0]}|%{file}|%{spacing}", candidate],
                capture_output=True, text=True, check=False,
            )
            parts = result.stdout.strip().split("|")
            if result.returncode != 0 or len(parts) != 3:
                continue
            actual, path, spacing = parts
            generic = candidate in ("monospace", "sans-serif")
            matches = generic or actual.casefold() == candidate.casefold()
            fixed = family != 3 or spacing in ("100", "110")
            if matches and fixed and Path(path).is_file():
                status = "matched" if actual.casefold() == requested.casefold() else "substituted"
                return {"selected": actual, "path": path,
                        "diagnostic": f"Fontconfig prediction {requested}: {status} -> {actual} ({path}); backend use unverified"}
    if os.name == "nt":
        # Use known Windows font filenames to preserve role and measure text locally.
        filenames = {
            3: (("Cascadia Code", "CascadiaCode.ttf"), ("Consolas", "consola.ttf")),
            6: (("Nunito", "Nunito-Regular.ttf"), ("Arial", "arial.ttf")),
        }
        directory = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        for candidate, filename in filenames[family]:
            path = directory / filename
            if path.is_file():
                status = "matched" if candidate == requested else "substituted"
                return {"selected": candidate, "path": str(path),
                        "diagnostic": f"Windows font candidate {requested}: {status} -> {candidate} ({path}); backend use unverified"}
    # Use CSS generics if installed font discovery is unavailable or incomplete.
    selected = FONT_FALLBACKS[family][-1]
    return {"selected": selected, "path": None,
            "diagnostic": f"Font {requested}: no verified local candidate; using {selected}, actual font and text metrics unverified"}


def resolve_font(family: int) -> str:
    """Return a human-readable font selection diagnostic."""
    return choose_font(family)["diagnostic"]


def report_chromium_fonts(context: object, page: object) -> None:
    """Inspect actual Chromium glyph fonts through the DevTools protocol."""
    try:
        session = context.new_cdp_session(page)
        session.send("DOM.enable")
        session.send("CSS.enable")
        root = session.send("DOM.getDocument")["root"]["nodeId"]
        nodes = session.send("DOM.querySelectorAll", {
            "nodeId": root, "selector": "text[data-font-role]",
        })["nodeIds"]
        observed = {3: set(), 6: set()}
        for node in nodes:
            attrs = session.send("DOM.getAttributes", {"nodeId": node})["attributes"]
            attributes = dict(zip(attrs[::2], attrs[1::2]))
            role = int(attributes["data-font-role"])
            for font in session.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]:
                observed[role].add((font.get("familyName", "unknown"),
                                    font.get("postScriptName", "unknown")))
        for role, fonts in observed.items():
            if fonts:
                print(f"Chromium actual glyph fonts {FONT_NAMES[role]}: {sorted(fonts)}")
                if role == 3 and any(name.casefold() not in {
                    item.casefold() for item in FONT_FALLBACKS[3]
                } for name, _ in fonts):
                    print("WARNING: code glyph font is not a verified monospace candidate")
            elif page.locator(f'text[data-font-role="{role}"]').count():
                print(f"Chromium actual glyph fonts {FONT_NAMES[role]}: unverified")
        session.detach()
    except Exception as error:
        print(f"Chromium glyph font verification unavailable: {error}")


def rasterize(
    markup: bytes, width: int, height: int, args: argparse.Namespace,
    background: str | None, image_data: dict | None = None,
) -> tuple[bytes, str]:
    """Rasterize inline SVG using only the explicitly selected installed backend."""
    if args.backend == "cairosvg":
        try:
            import cairosvg
            from cairosvg.surface import PNGSurface
            # Paint the output surface once, then remove only our canvas rectangle.
            raster_markup = markup
            options = {
                "output_width": width,
                "output_height": height,
            }
            if background and background.lower() not in {"transparent", "none"}:
                root = xml.fromstring(markup)
                canvases = [node for node in root if node.get("data-excalidraw-svg-canvas") == "true"]
                if len(canvases) != 1:
                    raise ValueError("Expected exactly one compiler-generated canvas background")
                root.remove(canvases[0])
                raster_markup = xml.tostring(root, encoding="utf-8", xml_declaration=True)
                color, alpha = split_hex_alpha(background)
                if alpha is not None:
                    red, green, blue = (int(color[index:index + 2], 16) for index in (1, 3, 5))
                    color = f"rgba({red},{green},{blue},{alpha})"
                options["background_color"] = color
            # Return only bytes already validated by the compiler, never open a URL.
            def fetch_image(url: str, resource_type: str) -> bytes:
                """Deny all requests except the compiler's validated raster data."""
                if resource_type != "image/*" or not image_data or url not in image_data:
                    raise ValueError("CairoSVG rejected an unapproved resource reference")
                return image_data[url]

            image = PNGSurface.convert(
                bytestring=raster_markup, url_fetcher=fetch_image, **options,
            )
        except (ImportError, OSError) as error:
            raise RuntimeError(
                f"CairoSVG or its native Cairo library is unavailable: {error}"
            ) from error
        print("CairoSVG actual glyph fonts unverified; fontconfig reports predictions only")
        return image, f"CairoSVG {cairosvg.__version__}; system fonts only"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise RuntimeError(
            "Python Playwright is unavailable; select CairoSVG explicitly"
        ) from error
    # Use a blank page and inline SVG; deny network even if a scene is malformed.
    with sync_playwright() as playwright:
        browser_options = {"headless": True}
        if args.browser:
            browser_options["executable_path"] = str(args.browser)
        else:
            for candidate in ("chromium", "chromium-browser", "google-chrome", "chrome", "msedge"):
                executable = shutil.which(candidate)
                if executable:
                    browser_options["executable_path"] = executable
                    break
        try:
            browser = playwright.chromium.launch(**browser_options)
            context = browser.new_context(viewport={"width": width, "height": height},
                                          device_scale_factor=1, offline=True,
                                          service_workers="block")
            context.route("**/*", lambda route: route.abort())
            page = context.new_page()
            svg = markup.decode("utf-8").split("?>", 1)[-1]
            page.set_content(
                '<meta http-equiv="Content-Security-Policy" '
                'content="default-src \'none\'; img-src data:; style-src \'unsafe-inline\'">'
                "<style>html,body{margin:0;background:transparent}"
                "svg{display:block;width:100vw;height:100vh}</style>" + svg
            )
            page.evaluate("document.querySelector('svg').setAttribute('preserveAspectRatio', 'none')")
            page.evaluate("document.fonts.ready")
            report_chromium_fonts(context, page)
            image = page.screenshot(type="png", omit_background=True)
            driver_version = importlib.metadata.version("playwright")
            version = f"Chromium {browser.version}; Playwright {driver_version}"
            browser.close()
            return image, version
        except Exception as error:
            raise RuntimeError(f"Chromium rasterization failed: {error}") from error


def scene_chunk(source: bytes) -> bytes:
    """Encode the full original source and enforce the PNG metadata budget."""
    payload = json.dumps({"version": "1", "encoding": "bstring", "compressed": True,
                          "encoded": zlib.compress(source).decode("latin-1")})
    content = b"application/vnd.excalidraw+json\0" + payload.encode("latin-1")
    if len(content) > MAX_METADATA_BYTES:
        raise ValueError("Editable PNG metadata exceeds 16 MiB; reduce the scene or omit --embed-scene")
    chunk_type = b"tEXt"
    return (struct.pack(">I", len(content)) + chunk_type + content
            + struct.pack(">I", zlib.crc32(chunk_type + content) & 0xffffffff))


def insert_scene_chunk(image: bytes, chunk: bytes) -> bytes:
    """Insert the Excalidraw chunk into the backend's PNG without re-encoding."""
    if not image.startswith(PNG_SIGNATURE):
        raise ValueError("Rasterizer did not return a PNG")
    # Insert after IHDR so this is the first text chunk recognized by Excalidraw.
    end = 8 + 12 + struct.unpack(">I", image[8:12])[0]
    return image[:end] + chunk + image[end:]


def embed_scene(image: bytes, source: bytes) -> bytes:
    """Insert an Excalidraw-compatible PNG text chunk before image data."""
    return insert_scene_chunk(image, scene_chunk(source))
#endregion

#region FLATTENED PNG
def raster_png_chunks(image: bytes) -> Iterator[tuple[bytes, memoryview]]:
    """Read exact chunks through IEND, checking all boundaries and CRCs."""
    if not image.startswith(PNG_SIGNATURE):
        raise ValueError("Flattened PNG: invalid PNG signature")
    raw = memoryview(image)
    offset = len(PNG_SIGNATURE)
    while offset + 12 <= len(raw):
        length, kind = struct.unpack_from(">I4s", raw, offset)
        end = offset + 12 + length
        if length > 0x7fffffff or end > len(raw):
            raise ValueError("Flattened PNG: invalid PNG chunk length")
        payload = raw[offset + 8:end - 4]
        crc = struct.unpack_from(">I", raw, end - 4)[0]
        if zlib.crc32(payload, zlib.crc32(kind)) != crc:
            raise ValueError("Flattened PNG: invalid PNG chunk CRC")
        if kind == b"IEND":
            if length or end != len(raw):
                raise ValueError("Flattened PNG: invalid IEND or trailing data")
            yield kind, payload
            return
        yield kind, payload
        offset = end
    raise ValueError("Flattened PNG: missing or truncated IEND")


def validate_idat(parts: list[memoryview], stride: int, height: int) -> None:
    """Require exactly one complete zlib stream of legal PNG scanlines."""
    decoder = zlib.decompressobj()
    decoded = 0
    try:
        for part in parts:
            for start in range(0, len(part), 65536):
                pending = part[start:start + 65536]
                while pending:
                    rows = decoder.decompress(pending, 65536)
                    pending = decoder.unconsumed_tail
                    if decoder.unused_data:
                        raise ValueError("Flattened PNG: extra data in IDAT")
                    if any(value > 4 for value in rows[(-decoded) % stride::stride]):
                        raise ValueError("Flattened PNG: invalid scanline filter")
                    decoded += len(rows)
                    if decoded > stride * height:
                        raise ValueError("Flattened PNG: excess decompressed image data")
    except zlib.error as error:
        raise ValueError("Flattened PNG: invalid compressed image data") from error
    if not decoder.eof or decoded != stride * height:
        raise ValueError("Flattened PNG: incomplete image data")


def validate_raster_png(
    image: bytes, size: tuple[int, int], *, publication: bool = False,
) -> bytes | None:
    """Validate the narrow raster format and return only a standard sRGB intent."""
    chunks = raster_png_chunks(image)
    kind, header = next(chunks)
    if kind != b"IHDR" or len(header) != 13:
        raise ValueError("Flattened PNG: expected one initial IHDR")
    width, height, depth, color, compression, filtering, interlace = (
        struct.unpack(">IIBBBBB", header)
    )
    if (
        (width, height) != size or not width or not height or depth != 8
        or color not in ((6,) if publication else (2, 6))
        or compression or filtering or interlace
    ):
        raise ValueError("Flattened PNG: expected noninterlaced 8-bit RGB or RGBA")

    # Accept only known backend metadata; never guess at a color conversion.
    intent, background, parts = None, False, []
    for kind, payload in chunks:
        if kind == b"IDAT":
            parts.append(payload)
        elif kind == b"IEND":
            break
        elif kind == b"sRGB" and not parts and intent is None and not background:
            if len(payload) != 1 or payload[0] > 3:
                raise ValueError("Flattened PNG: invalid sRGB rendering intent")
            intent = bytes(payload)
        elif kind == b"bKGD" and not publication and not parts and not background:
            if len(payload) != 6 or any(payload[::2]):
                raise ValueError("Flattened PNG: invalid suggested background")
            background = True
        else:
            raise ValueError(f"Flattened PNG: unsupported or misplaced chunk {kind!r}")
    validate_idat(parts, width * (4 if color == 6 else 3) + 1, height)
    return intent


def publish_flattened_png(destination: Path, image: bytes, size: tuple[int, int]) -> None:
    """Publish only a fresh pixel encoding verified from the staged file."""
    from PIL import Image, PngImagePlugin

    # Copy pixels into an image with no inherited metadata or image containers.
    intent = validate_raster_png(image, size)
    with Image.open(io.BytesIO(image)) as original:
        pixels = Image.new("RGBA", size)
        pixels.paste(original.convert("RGBA"))
    alpha = pixels.getchannel("A")
    if alpha.getextrema()[0] == 0:
        pixels.paste((0, 0, 0, 0), mask=alpha.point([255] + [0] * 255))
    pnginfo = PngImagePlugin.PngInfo()
    if intent is not None:
        pnginfo.add(b"sRGB", intent)

    # Replace the destination only after encoding and independent staged readback.
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=destination.parent, prefix=".flatten-png-", suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            pixels.save(stream, format="PNG", pnginfo=pnginfo)
        check_flattened_png(temporary, pixels, intent)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def check_flattened_png(path: Path, expected, intent: bytes | None) -> None:
    """Confirm the final chunk policy, color intent, and decoded pixel values."""
    from PIL import Image

    # Verify and decode the same bytes, comparing pixel strips to bound copies.
    raw = path.read_bytes()
    if validate_raster_png(raw, expected.size, publication=True) != intent:
        raise ValueError("Flattened PNG: sRGB rendering intent changed")
    with Image.open(io.BytesIO(raw)) as actual:
        for top in range(0, actual.height, 64):
            box = (0, top, actual.width, min(top + 64, actual.height))
            if actual.crop(box).tobytes() != expected.crop(box).tobytes():
                raise ValueError("Flattened PNG: encoded pixels differ from expected pixels")
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    main()
#endregion
