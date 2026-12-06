---
name: excalidraw-svg
description: Create or render editable Excalidraw scenes as offline SVG and PNG using an independent, non-native renderer. Use for clean diagrams with curves, stored elbow routes, patterns, and transparency when native editor fidelity is not required.
metadata:
  version: "1.2.0"
---

# Render Excalidraw scenes as SVG

This skill renders an editable `.excalidraw` scene with an independent Python
compiler. Its SVG and PNG are **non-native approximations**, not Excalidraw
exports. Keep the original scene. Use `excalidraw-full` when an official
native export or exact editor fidelity is required. Use `excalidraw-lite` for
its simpler Pillow preview. Do not silently substitute a renderer or backend.

Read the [shared palette](../excalidraw-lite/references/color-palette.md) and
the [element templates](../excalidraw-lite/references/element-templates.md)
when constructing a new scene. Use Nunito (`fontFamily: 6`) for prose and
Cascadia (`fontFamily: 3`) for code. The renderer selects role-specific
installed fallback families. Its monospace list includes Noto Sans Mono,
DejaVu Sans Mono, Liberation Mono, and Consolas. Its sans-serif list includes
Noto Sans, Arial, DejaVu Sans, and Liberation Sans. A generic monospace or
sans-serif fallback is used when a concrete local family cannot be verified.
Fontconfig matches are predictions, not proof of actual backend glyphs.
Chromium reports actual glyph fonts using CDP where available. CairoSVG does
not expose that diagnostic here, so actual CairoSVG glyph fonts are unverified.
SVG viewers may use different fonts and text metrics. Inspect the output and
adjust the scene if text clips or overlaps. The scene's font-family identifiers
do not prove that those fonts are installed.

## Supported subset

Rectangles, ellipses, diamonds, text, lines, and arrows support solid, dashed,
and dotted strokes, rotation, and opacity. Shapes support solid, hachure, and
cross-hatch fills; rectangles support approximate rounded corners. Lines and
arrows support stored points, approximate smooth curves, and stored sharp elbow
routes. Arrowhead values are `arrow`, `triangle`, `triangle_outline`, `bar`,
and `dot`, or null. Axis-aligned frames clip their members; `--frame` exports
only the selected frame at its exact bounds, ignoring export padding. Frame
labels and outlines are approximations. Nested and rotated frames are rejected.
Rounded elbows, images, freehand elements, and
nonzero roughness are unsupported. The compiler rejects those features rather
than dropping them. It uses stored connector geometry and does not reroute or
repair bindings. Curves, arrowheads, fill patterns, text, and corner radii are
approximations and can differ from Excalidraw.

The standard SVG output names the selected families but does not embed font
files. Locally accessible system fonts can supply exact families without
attachments or downloads; verify their availability in the execution host.
The Full skill's packaged font assets are not a dependency of this renderer
because that binary runtime may be inaccessible in ChatGPT. A host's reported
fontconfig match is evidence of system resolution, not proof of editor metrics
or that every SVG viewer will choose the same font.

## Render and inspect

Use Python 3.11 or later. SVG compilation uses the Python standard library.
Pillow, when already installed with a discoverable font file, measures text
bounds. Otherwise the renderer uses the scene's recorded text box; font
substitution can still cause overflow, so inspect the output. Bounds include
rotated geometry, curve extrema, strokes, and arrowheads.
PNG export requires the selected backend to already be installed: Python
Playwright and a runnable Chromium for `chromium`, or CairoSVG and native
Cairo for `cairosvg`. Do not install or download dependencies at runtime.
The default is Chromium; choose CairoSVG explicitly when desired. No server,
network access, or browser navigation is needed.

Before executing a staged compiler, read the installed skill's
[`release-manifest.json`](scripts/release-manifest.json) directly from its
trusted skill resource. Independently calculate the SHA-256 and byte count of
the staged `render_scene.py` using the execution host, then compare both with
the manifest. Verify that the manifest identifies the expected Agent Toolkit
and skill versions. If the manifest is unavailable or either value differs,
do not execute the compiler. Report the resource path and mismatched value;
retrieve both resources again without installing or downloading dependencies.
Keep the verified manifest beside the compiler. The compiler repeats this
check when started. The manifest is release-integrity metadata, not a digital
signature or independent proof of publisher identity.

```shell
# Create a vector render and a transparent PNG using installed Chromium.
python scripts/render_scene.py diagram.excalidraw --svg diagram.svg --png diagram.png --transparent

# Use the separately installed CairoSVG backend for a scaled PNG.
python scripts/render_scene.py diagram.excalidraw --png diagram-cairo.png --backend cairosvg --scale 3
```

Use `--browser` to specify an installed Chromium executable. `--padding`
sets scene-unit margins; `--scale` sets PNG pixels per SVG unit. The renderer
reports the backend and version, font-resolution results, and fidelity
limitations. It fails if a selected backend or scene feature is unavailable;
it never switches backends. Inspect the PNG at its intended size and correct
the scene before delivery. Report unresolved substitutions and unsupported
features. Retain the source even if rendering fails.

The default background comes from the scene, or white if unspecified. Use
`--background '#ffffff'` for an opaque white Word figure unless its palette
requires another color. Use `--transparent` only when transparency is intended.

Use `--embed-scene` with `--png` only when recipients should receive the full
editable scene, including any scene data not visible in the image. Keep the
separate `.excalidraw` file. Metadata compatibility must be verified by
opening the PNG in the actual Excalidraw editor; an extractor round trip is
not proof of editor import.
