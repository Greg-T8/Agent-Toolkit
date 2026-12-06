# ---------------------------------------------------------------------------
# Description   : Render supported Excalidraw scenes as SVG and PNG
# Context       : Agent Toolkit offline diagram rendering
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-06
# Revision History:
#   2026-12-06 - Render and export clipped Excalidraw frames
#   2026-12-06 - Preserve translucent colors across SVG and CairoSVG
#   2026-12-06 - Fill opaque CairoSVG raster edges with the scene background
#   2026-12-06 - Improve font fallbacks, visual bounds, and backend diagnostics
#   2026-12-06 - Initial version
# ---------------------------------------------------------------------------
"""Compile an Excalidraw scene into a non-native, offline vector render."""

#region IMPORTS
import argparse
import hashlib
import importlib.util
import importlib.metadata
import json
import math
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as xml
import zlib
#endregion

#region CONSTANTS
SVG = "http://www.w3.org/2000/svg"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
FONT_NAMES = {3: "Cascadia Code", 6: "Nunito"}
FONT_FALLBACKS = {
    3: ("Cascadia Code", "Noto Sans Mono", "DejaVu Sans Mono",
        "Liberation Mono", "Consolas", "monospace"),
    6: ("Nunito", "Noto Sans", "Arial", "DejaVu Sans",
        "Liberation Sans", "sans-serif"),
}
ARROWHEADS = {None, "arrow", "triangle", "triangle_outline", "bar", "dot"}
ELEMENT_TYPES = {"rectangle", "ellipse", "diamond", "line", "arrow", "text", "frame"}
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
xml.register_namespace("", SVG)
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
    parser.add_argument("--embed-scene", action="store_true")
    parser.add_argument("--frame", help="Export only the specified frame")
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, OSError, ImportError, RuntimeError) as error:
        print(f"Render failed: {error}", file=sys.stderr)
        sys.exit(1)


def run(args: argparse.Namespace) -> None:
    """Validate output paths and render the original, unmodified scene."""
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
    # Never overwrite the editable source or conflate SVG and PNG destinations.
    destinations = [path.resolve() for path in (args.svg, args.png) if path]
    if args.scene.resolve() in destinations or len(set(destinations)) != len(destinations):
        raise ValueError("Source, SVG, and PNG paths must be distinct")
    source = args.scene.read_bytes()
    data = json.loads(source.decode("utf-8"))
    fonts = get_font_choices(data)
    background = resolve_background(data, args.transparent, args.background)
    markup, width, height = compile_scene(
        data, args.padding, args.transparent, fonts, args.background, args.frame
    )
    print("Renderer: Excalidraw SVG (non-native approximation)")
    print("Limitations: smooth shapes and approximate curves, corners, and text metrics")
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
    if args.png:
        pixel_width = math.ceil(width * args.scale)
        pixel_height = math.ceil(height * args.scale)
        if pixel_width * pixel_height > 100_000_000:
            raise ValueError("PNG exceeds 100 million pixels; reduce --scale")
        image, version = rasterize(markup, pixel_width, pixel_height, args, background)
        if args.embed_scene:
            image = embed_scene(image, source)
        args.png.write_bytes(image)
        print(f"PNG backend: {args.backend} ({version})")
        print(f"Non-native PNG: {args.png} ({pixel_width} x {pixel_height})")
        if args.embed_scene:
            print("Editable scene metadata embedded; editor import must be verified")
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
    unknown = set(element) - SCENE_PROPERTIES
    if unknown:
        raise ValueError(f"{label}: unsupported properties {', '.join(sorted(unknown))}")
    if kind not in ELEMENT_TYPES:
        raise ValueError(f"{label}: unsupported type {kind!r}; use Full")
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
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label}: expected a finite number")
    return float(value)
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


def compile_scene(
    data: dict, padding: float, transparent: bool, fonts: dict | None = None,
    background_override: str | None = None, frame_id: str | None = None,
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
    boxes = []
    for element in elements:
        if selected and element.get("frameId") != frame_id:
            continue
        bounds = element_bounds(element, fonts)
        if element.get("frameId"):
            parent = frames[element["frameId"]]
            bounds = (max(bounds[0], parent["x"]), max(bounds[1], parent["y"]),
                      min(bounds[2], parent["x"] + parent["width"]),
                      min(bounds[3], parent["y"] + parent["height"]))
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
            "rx": str(min(8, frame["width"] / 2, frame["height"] / 2)),
        })
    for index, element in enumerate(elements):
        if selected and element.get("frameId") != frame_id:
            continue
        if element["type"] == "frame":
            emit_frame(root, element, frame_settings)
        else:
            target = root
            if element.get("frameId"):
                target = xml.SubElement(root, f"{{{SVG}}}g", {
                    "clip-path": f"url(#{clip_ids[element['frameId']]})",
                })
            emit_element(target, definitions, element, index, fonts)
    # Express alpha-bearing colors in SVG attributes understood by both backends.
    for node in root.iter():
        for attribute in ("fill", "stroke"):
            color, alpha = split_hex_alpha(node.get(attribute))
            if alpha is not None:
                node.set(attribute, color)
                opacity = float(node.get(f"{attribute}-opacity", "1")) * alpha
                node.set(f"{attribute}-opacity", str(opacity))
    return xml.tostring(root, encoding="utf-8", xml_declaration=True), width, height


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
    margin = element.get("strokeWidth", 1) / 2 + 1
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
        if kind == "frame" and element.get("name"):
            corners.extend([(x, y - 20), (x + len(element["name"]) * 12, y - 20)])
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
        from PIL import ImageFont
        size = element.get("fontSize", 20)
        factor = 4
        font = ImageFont.truetype(path, max(1, round(size * factor)))
        lines = element.get("text", "").split("\n")
        line_height = size * element.get("lineHeight", 1.25)
        align = element.get("textAlign", "left")
        anchor = x + {"left": 0, "center": width / 2, "right": width}[align]
        offset = {"top": 0, "middle": (height - line_height * len(lines)) / 2,
                  "bottom": height - line_height * len(lines)}[element.get("verticalAlign", "top")]
        boxes = []
        for index, line in enumerate(lines):
            advance = font.getlength(line) / factor
            left, top, right, bottom = (value / factor for value in font.getbbox(line, anchor="ls"))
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


def emit_frame(root: xml.Element, frame: dict, settings: dict) -> None:
    """Draw a frame outline and label without changing child stacking order."""
    x, y, width, height = (frame[key] for key in ("x", "y", "width", "height"))
    if settings.get("outline", True):
        xml.SubElement(root, f"{{{SVG}}}rect", {
            "x": str(x), "y": str(y), "width": str(width), "height": str(height),
            "rx": str(min(8, width / 2, height / 2)),
            "fill": "none", "stroke": "#bbbbbb", "stroke-width": "2",
        })
    if settings.get("name", True) and frame.get("name"):
        label = xml.SubElement(root, f"{{{SVG}}}text", {
            "x": str(x), "y": str(y - 5), "font-family": "sans-serif",
            "font-size": "14", "fill": "#999999",
        })
        label.text = frame["name"]


def emit_element(
    root: xml.Element, definitions: xml.Element, element: dict, index: int, fonts: dict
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
    background: str | None,
) -> tuple[bytes, str]:
    """Rasterize inline SVG using only the explicitly selected installed backend."""
    if args.backend == "cairosvg":
        try:
            import cairosvg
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
            options["bytestring"] = raster_markup
            image = cairosvg.svg2png(**options)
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


def embed_scene(image: bytes, source: bytes) -> bytes:
    """Insert an Excalidraw-compatible PNG text chunk before image data."""
    if not image.startswith(PNG_SIGNATURE):
        raise ValueError("Rasterizer did not return a PNG")
    payload = json.dumps({"version": "1", "encoding": "bstring", "compressed": True,
                          "encoded": zlib.compress(source).decode("latin-1")})
    content = b"application/vnd.excalidraw+json\0" + payload.encode("latin-1")
    chunk_type = b"tEXt"
    chunk = (struct.pack(">I", len(content)) + chunk_type + content
             + struct.pack(">I", zlib.crc32(chunk_type + content) & 0xffffffff))
    # Insert after IHDR so this is the first text chunk recognized by Excalidraw.
    end = 8 + 12 + struct.unpack(">I", image[8:12])[0]
    return image[:end] + chunk + image[end:]
#endregion

#region ENTRY POINT
if __name__ == "__main__":
    main()
#endregion
