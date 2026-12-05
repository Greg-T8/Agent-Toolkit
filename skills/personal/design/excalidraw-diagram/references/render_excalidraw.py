# ---------------------------------------------------------------------------
# Description   : Render a supported Excalidraw scene to PNG using Pillow
# Context       : Personal Excalidraw diagram skill
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-05
# Revision History:
#   2026-12-05 - Discover and report ordered local font fallbacks
#   2026-12-05 - Replace browser export with offline Pillow rendering
#   2026-12-05 - Support system Chromium and diagnose module loading failures
#   2026-12-05 - Restore the unpinned online Excalidraw exporter
#   2026-12-05 - Serve bundled exporter and fonts without network access
#   2026-12-05 - Load template content without file URL navigation
#   2026-12-01 - Adapt setup instructions for requirements.txt
# ---------------------------------------------------------------------------
"""Render the documented Excalidraw subset as an approximate PNG preview."""

#region IMPORTS
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont
#endregion


#region MAIN WORKFLOW
def main() -> None:
    """Read arguments, validate the scene, and produce a preview."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", "-o", type=Path)
    parser.add_argument("--scale", "-s", type=float, default=2)
    parser.add_argument("--width", "-w", type=int, default=1920)
    parser.add_argument("--body-font", type=Path, help="Override body font file")
    parser.add_argument("--code-font", type=Path, help="Override code font file")
    args = parser.parse_args()
    try:
        render(args)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
#endregion


#region HELPERS
def find_font(family: str, explicit: Path | None) -> Path:
    """Find a requested local font or fail without substituting silently."""
    if explicit:
        if not explicit.is_file():
            raise ValueError(f"Font file not found: {explicit}")
        return explicit

    # Search common font locations and fontconfig without requiring network access.
    candidates = {
        "Nunito": (
            ("Nunito", ("Nunito-Regular.ttf", "Nunito.ttf")),
            ("Lato", ("Lato-Regular.ttf",)),
            ("DejaVu Sans", ("DejaVuSans.ttf",)),
            ("Arial", ("arial.ttf",)),
        ),
        "Cascadia Code": (
            ("Cascadia Code", ("CascadiaCode.ttf", "CascadiaCode-Regular.ttf")),
            ("DejaVu Sans Mono", ("DejaVuSansMono.ttf",)),
            ("Liberation Mono", ("LiberationMono-Regular.ttf",)),
            ("Consolas", ("consola.ttf",)),
        ),
    }[family]
    roots = [Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"]
    roots += [Path.home() / ".fonts", Path.home() / ".local/share/fonts"]
    roots += [Path("/usr/share/fonts"), Path("/usr/local/share/fonts")]
    roots += [Path("/Library/Fonts"), Path.home() / "Library/Fonts"]
    if os.environ.get("LOCALAPPDATA"):
        roots.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts")
    # Try each family in priority order, rejecting fontconfig's implicit matches.
    for candidate_family, names in candidates:
        found_path = None
        for root in roots:
            if root.is_dir():
                for name in names:
                    matches = sorted(root.rglob(name))
                    if matches:
                        found_path = matches[0]
                        break
            if found_path:
                break
        if not found_path and shutil.which("fc-match"):
            result = subprocess.run(
                ["fc-match", "-f", "%{family}|%{file}", candidate_family],
                capture_output=True, text=True, check=False,
            )
            found, _, path = result.stdout.partition("|")
            aliases = [alias.strip().casefold() for alias in found.split(",")]
            if candidate_family.casefold() in aliases and Path(path).is_file():
                found_path = Path(path)
        if found_path:
            if candidate_family != family:
                print(f"Font fallback: {family} -> {candidate_family}: {found_path}",
                      file=sys.stderr)
            return found_path
    raise ValueError(f"No font found for {family}; provide its path explicitly")


def validate(elements: list) -> None:
    """Reject scene features that the preview cannot faithfully represent."""
    if not isinstance(elements, list) or not elements:
        raise ValueError("Scene must contain an elements array")
    for element in elements:
        if element.get("isDeleted"):
            continue
        kind = element.get("type")
        ident = element.get("id", "?")
        if kind not in {"rectangle", "ellipse", "diamond", "line", "arrow", "text"}:
            raise ValueError(f"{ident}: unsupported element type {kind}")
        if element.get("angle", 0) != 0 or element.get("roughness", 0) != 0:
            raise ValueError(f"{ident}: rotation and roughness are unsupported")
        if element.get("opacity", 100) != 100:
            raise ValueError(f"{ident}: opacity is unsupported")
        if element.get("strokeStyle", "solid") != "solid":
            raise ValueError(f"{ident}: only solid strokes are supported")
        if element.get("fillStyle", "solid") != "solid" and element.get(
            "backgroundColor", "transparent"
        ) != "transparent":
            raise ValueError(f"{ident}: only solid fills are supported")
        if kind == "text" and element.get("fontFamily", 6) not in (3, 6):
            raise ValueError(f"{ident}: only Nunito and Cascadia are supported")
        if kind in {"line", "arrow"}:
            if len(element.get("points", [])) < 2:
                raise ValueError(f"{ident}: a line needs at least two points")
            if element.get("roundness") or element.get("elbowed"):
                raise ValueError(f"{ident}: curved and elbow arrows are unsupported")
            for key in ("startArrowhead", "endArrowhead"):
                if element.get(key) not in (None, "arrow"):
                    raise ValueError(f"{ident}: unsupported {key}")


def bounds(element: dict) -> tuple[float, float, float, float]:
    """Return bounds including negative line point coordinates."""
    x, y = element.get("x", 0), element.get("y", 0)
    if element["type"] in {"line", "arrow"}:
        xs = [x + point[0] for point in element["points"]]
        ys = [y + point[1] for point in element["points"]]
        return min(xs), min(ys), max(xs), max(ys)
    return x, y, x + element.get("width", 0), y + element.get("height", 0)


def draw_arrow(draw: ImageDraw.ImageDraw, tip: tuple, previous: tuple,
               color: str, width: int, scale: float) -> None:
    """Draw an open arrowhead along the last nonzero segment."""
    dx, dy = tip[0] - previous[0], tip[1] - previous[1]
    length = math.hypot(dx, dy)
    if not length:
        raise ValueError("Arrowhead has a zero-length end segment")
    ux, uy = dx / length, dy / length
    size = 12 * scale
    for side in (-1, 1):
        end = (tip[0] - size * ux + side * size * 0.5 * uy,
               tip[1] - size * uy - side * size * 0.5 * ux)
        draw.line([tip, end], fill=color, width=width)


def render(args: argparse.Namespace) -> None:
    """Draw supported elements in scene order and save the resulting PNG."""
    if args.scale <= 0 or args.width <= 0:
        raise ValueError("Scale and width must be positive")
    data = json.loads(args.input.read_text(encoding="utf-8"))
    if data.get("type") != "excalidraw":
        raise ValueError("Input is not an Excalidraw scene")
    elements = [e for e in data.get("elements", []) if not e.get("isDeleted")]
    validate(elements)

    # Resolve fonts only for the text families present in the scene.
    families = {e.get("fontFamily", 6) for e in elements if e["type"] == "text"}
    fonts = {}
    if 6 in families:
        fonts[6] = find_font("Nunito", args.body_font)
    if 3 in families:
        fonts[3] = find_font("Cascadia Code", args.code_font)
    for family, path in fonts.items():
        print(f"Font {family}: {path}")

    # Fit the entire scene within the requested pixel width with padding.
    boxes = [bounds(e) for e in elements]
    left = min(b[0] for b in boxes) - 24
    top = min(b[1] for b in boxes) - 24
    scene_width = max(b[2] for b in boxes) - left + 24
    scene_height = max(b[3] for b in boxes) - top + 24
    scale = min(args.scale, args.width / scene_width)
    size = (max(1, math.ceil(scene_width * scale)),
            max(1, math.ceil(scene_height * scale)))
    if size[0] * size[1] > 100_000_000:
        raise ValueError("Output exceeds 100 megapixels")
    background = data.get("appState", {}).get("viewBackgroundColor", "#ffffff")
    image = Image.new("RGB", size, ImageColor.getrgb(background))
    draw = ImageDraw.Draw(image)
    for element in elements:
        kind = element["type"]
        x = (element.get("x", 0) - left) * scale
        y = (element.get("y", 0) - top) * scale
        w = element.get("width", 0) * scale
        h = element.get("height", 0) * scale
        stroke = element.get("strokeColor", "#000000")
        fill = element.get("backgroundColor", "transparent")
        fill = None if fill == "transparent" else fill
        line_width = max(1, round(element.get("strokeWidth", 1) * scale))
        if kind == "rectangle":
            radius = min(w, h) * 0.15 if element.get("roundness") else 0
            draw.rounded_rectangle((x, y, x + w, y + h), radius, fill, stroke, line_width)
        elif kind == "ellipse":
            draw.ellipse((x, y, x + w, y + h), fill, stroke, line_width)
        elif kind == "diamond":
            points = [(x + w / 2, y), (x + w, y + h / 2),
                      (x + w / 2, y + h), (x, y + h / 2)]
            draw.polygon(points, fill=fill)
            draw.line(points + [points[0]], fill=stroke, width=line_width, joint="curve")
        elif kind in {"line", "arrow"}:
            points = [(x + px * scale, y + py * scale) for px, py in element["points"]]
            draw.line(points, fill=stroke, width=line_width, joint="curve")
            if element.get("startArrowhead") == "arrow":
                draw_arrow(draw, points[0], points[1], stroke, line_width, scale)
            if element.get("endArrowhead") == "arrow":
                draw_arrow(draw, points[-1], points[-2], stroke, line_width, scale)
        else:
            font = ImageFont.truetype(str(fonts[element.get("fontFamily", 6)]),
                                      max(1, round(element.get("fontSize", 20) * scale)))
            lines = element.get("text", "").split("\n")
            line_height = element.get("fontSize", 20) * element.get("lineHeight", 1.25) * scale
            align = element.get("textAlign", "left")
            for index, line in enumerate(lines):
                text_width = draw.textlength(line, font=font)
                offset = (w - text_width) * {"left": 0, "center": 0.5, "right": 1}.get(align, 0)
                draw.text((x + offset, y + index * line_height), line, fill=stroke,
                          font=font, anchor="lt")
    output = args.output or args.input.with_suffix(".png")
    image.save(output)
    print(f"Pillow approximation: {output} ({size[0]} x {size[1]})")
#endregion


#region ENTRY POINT
if __name__ == "__main__":
    main()
#endregion
