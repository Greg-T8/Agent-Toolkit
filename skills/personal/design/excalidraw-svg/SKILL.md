---
name: excalidraw-svg
description: Create or render editable Excalidraw scenes as offline SVG and PNG using an independent, non-native renderer. Supports curves, stored elbow routes, patterns, transparency, and inline PNG or JPEG images with crop and flip.
metadata:
  version: "1.5.0"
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
Rounded elbows, freehand elements, and
nonzero roughness are unsupported. The compiler rejects those features rather
than dropping them. It uses stored connector geometry and does not reroute or
repair bindings. Curves, arrowheads, fill patterns, text, and corner radii are
approximations and can differ from Excalidraw.

The 1.2.0 vector, alpha, axis-aligned frame, and Word recap baseline passed
hosted acceptance. Embedded PNG and JPEG rendering passed hosted acceptance
in 1.3.0 on Chromium and CairoSVG. Agent Toolkit 1.3.59 / Excalidraw SVG
1.3.2 is the accepted Chromium-based Word publication baseline, including
accessible frame styling. The CairoSVG 1× whitespace and Unicode glyph
checks remain open. Hosted acceptance of crop and flip is separate.

## Frame styling

Pass `--frame-profile accessible` for Word figures on white or light
backgrounds. Against opaque white,
the `#64748b` outline gives 4.76:1 contrast and the `#475569` label gives
7.58:1. The default `--frame-profile native` keeps the original SVG
approximation: a `#bbbbbb` outline and `#999999` label.

| Override | Accepted values |
| --- | --- |
| `--frame-border-color`, `--frame-label-color` | Opaque `#RRGGBB` colors |
| `--frame-border-width` | 1 to 24 scene units; default 2 |
| `--frame-label-size` | 8 to 96 scene units; default 14 |
| `--frame-label-weight` | `400` (default) or `700` |
| `--frame-label-family` | `sans-serif` (default) or `monospace` |

The exporter reports canvas-only ratios for opaque hex backgrounds. Use
at least 3:1 for meaningful borders and 4.5:1 for normal labels. Check
contrast again against adjacent artwork and the final backdrop. A
transparent or translucent canvas has no guaranteed publication contrast.
On dark backgrounds, set lighter frame colors explicitly and verify
them against the final background. The accessible profile does not change
its colors automatically.

The profile does not edit the scene. Scene settings still control whether
outlines and labels appear. Whole-scene frame bounds include the visible
stroke and use the resolved local label face when its metrics and glyphs are
available. The exporter logs when it uses estimated bounds instead.
Installed fonts and fallback glyphs can differ by viewer. Membership,
rounded clipping, the selected
viewport, and embedded scene bytes do not change. Selected-frame exports
omit frame outlines and labels regardless of profile.

## Embedded images

Use native `image` elements whose `fileId` matches a scene `files` key.
Each referenced entry must contain a canonical Base64
`data:image/png;base64,...` or `data:image/jpeg;base64,...` URL. When present,
the entry's `id` and `mimeType` must agree with the key and URL. Images must
be saved, single-frame rasters with upright pixels. Use RGB or grayscale
JPEG or ordinary SDR PNG. Animated files, nondefault EXIF orientation,
and rounded image corners are unsupported.

The full raster fills the stored element rectangle unless the scene specifies
a source `crop`. A crop uses source-pixel coordinates and the decoded
intrinsic dimensions. Fractional coordinates are supported. The stored
element width and height scale the cropped viewport independently.
Each `scale` component is `1` or `-1` for the corresponding horizontal or
vertical axis. The exporter crops and sizes the source first, reflects the
displayed crop, then rotates it about the stored element center. Frame
clipping uses the same rounded scene-space clip as other elements.

Source alpha and element opacity combine once, in scene order. The standalone
SVG embeds original raster bytes without re-encoding. Color management and
resampling can differ between viewers and backends. **Cropping and clipping
do not redact content.** Standalone SVG can expose the full raster and
`--embed-scene` can expose the full scene and all assets.

The compiler validates every nondeleted image, including off-frame images,
before writing output. It ignores unreferenced assets for rendering. Images
require an already-installed Pillow decoder with truncation checks enabled.
Neither rasterizer follows external URLs or filesystem image references.
Diagnostics identify the element or file reference and the reason for failure.

| Resource | Maximum |
| --- | --- |
| UTF-8 scene input | 8 MiB |
| Base64 payload per asset; decoded asset bytes | 5,592,408 characters; 4 MiB |
| Intrinsic raster size | 8,192 px per edge and 16 million pixels |
| Projected full raster behind a crop | 10 million scene units per edge |
| Visible image references | 128, including repeated assets |
| Total referenced raster size | 32 million pixels and 16 MiB of inline URLs, counting repeated references |
| Serialized SVG | 24 MiB |
| Encoded PNG scene metadata | 16 MiB |
| Output PNG | 100 million pixels |

Reduce asset sizes, reuse smaller assets, split the scene, or reduce the
output scale as appropriate. Do not relax limits or switch backends silently.

The standard SVG output names the selected families but does not embed font
files. Locally accessible system fonts can supply exact families without
attachments or downloads; verify their availability in the execution host.
The Full skill's packaged font assets are not a dependency of this renderer
because that binary runtime may be inaccessible in ChatGPT. A host's reported
fontconfig match is evidence of system resolution, not proof of editor metrics
or that every SVG viewer will choose the same font.

## Render and inspect

For release validation, use the [crop and flip pixel oracle](references/crop-flip/expected.json)
and its three bundled `.excalidraw` scenes. Their PNG and JPEG assets are
inline. No fixture attachment or separate binary asset is required.

Use Python 3.11 or later. Vector-only SVG compilation uses the standard library.
Pillow, when already installed with a discoverable font file, measures text
bounds. Otherwise the renderer uses the scene's recorded text box; font
substitution can still cause overflow, so inspect the output. Bounds include
rotated geometry, curve extrema, strokes, and arrowheads.
PNG export requires the selected backend to already be installed: Python
Playwright and a runnable Chromium for `chromium`, or CairoSVG and native
Cairo for `cairosvg`. Flattened PNG also requires installed Pillow.
Do not install or download dependencies at runtime.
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
Keep the verified manifest beside the compiler. If a staged compiler is
already available, independently recheck it against the freshly read
installed manifest before reuse. Stage a new copy only if the expected copy
is missing or fails verification. The compiler repeats its check when
started. The manifest is release-integrity metadata, not a digital
signature or independent proof of publisher identity.

For hosted acceptance, record compiler byte count and SHA-256, first-attempt
staging success, attempt count, transcription discrepancies, and total staging
time from resource retrieval to a verified copy. Distinguish a cold first
stage from warm compiler reuse and report staging time separately from
render time. Never execute a failed staging attempt.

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
editable scene. It includes off-frame elements and original asset bytes,
even for images that don't appear in the PNG. Without either PNG mode
flag, the compiler writes the backend PNG as before, without adding scene
metadata. Keep the separate `.excalidraw` file. Recovering scene bytes from
the text chunk does not verify import in the native Excalidraw editor.

### Export a flattened PNG

Use `--flatten-png` with `--png` to produce a publication derivative. Don't
combine it with `--embed-scene`. Choose the backend, frame, scale, and
background as you would for any PNG:

```shell
# Render only the selected frame to a flattened PNG using installed Chromium.
python scripts/render_scene.py diagram.excalidraw --frame FRAME_ID --png figure.png --flatten-png --scale 3
```

Replace `FRAME_ID` with the selected frame's scene ID, or omit `--frame` to
export the whole scene.

The compiler re-encodes the rendered pixels as 8-bit RGBA. It preserves
dimensions and alpha. For pixels with nonzero alpha, it keeps the RGB
samples. Where alpha is zero, it clears RGB.

Only `IHDR`, `IDAT`, `IEND`, and a
standard `sRGB` intent if present are allowed in the result. Untagged backend
samples stay untagged. The compiler discards Cairo's suggested background
chunk, not the rendered background. It rejects unexpected chunks such as
arbitrary color profiles rather than silently altering the color encoding.
If encoding, validation, or replacement fails, the previous PNG, if any,
remains in place.

Cropping, clipping, and flattening do not redact visible or partially
transparent content or steganographic data in the rendered pixels. The
option does not change the original scene or separately requested SVG.
An SVG may still contain the complete original images behind clips. An
editable PNG or scene remains source-bearing. Share only the artifacts you
intend to disclose. The standalone CLI default is unchanged. When the
`recap` skill uses this renderer for Word, its publication policy selects
`--flatten-png` for every generated diagram and keeps editable sources out
of the document.
