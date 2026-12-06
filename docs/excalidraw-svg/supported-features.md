# Excalidraw SVG Supported Feature Inventory

This inventory applies to Agent Toolkit 1.3.58 / Excalidraw SVG 1.3.1.
The [release manifest](../../skills/personal/design/excalidraw-svg/scripts/release-manifest.json)
lists shipped capabilities. The [hosted acceptance record](./acceptance-record.md)
states which capabilities the archived tests exercised. SVG is an independent
renderer, not the native Excalidraw exporter.

| Area | Supported in 1.3.1 | Evidence boundary |
| --- | --- | --- |
| Images | Saved inline PNG and JPEG, independent width and height scaling, center rotation, image opacity, source alpha, and scene-order stacking | Hosted accepted on Chromium and CairoSVG. Original raster bytes are embedded in standalone SVG. |
| Frame exports | Axis-aligned frames, rounded member clipping, nonmember overlap in whole scenes, and exact selected-frame bounds | Hosted accepted in 1.2.0, including selected-frame metadata. Rechecked with images in 1.3.0. Labels and outlines remain approximate. |
| Frame presentation | Export-only accessible and native-like profiles; border color and width; label color, size, weight, and family | New in 1.3.1. Measure on the actual background. The profile does not certify contrast against arbitrary artwork. Hosted verification is pending. |
| Asset validation | Inline canonical Base64, supported media and valid decodes, per-asset and aggregate limits, and no external image paths or URLs | Hosted rejections passed, including invalid off-frame input. Independent syscall tracing was not performed. |
| Canvas and alpha | Opaque, transparent, and translucent backgrounds; alpha-bearing fills and strokes; padding and fractional bounds | Hosted baseline accepted. Image-only tight bounds measured in 1.3.0. Whole-scene frame label allowances remain conservative. |
| Vector geometry | Rectangles, ellipses, diamonds, stored connector points, approximate quadratic curves, sharp elbow routes, supported arrowheads, solid/dashed/dotted strokes, and solid/hachure/cross-hatch fills | Existing vector baseline plus targeted 1.3.0 checks. Not an exhaustive hosted replay of every connector feature. |
| Typography | Multiline aligned text, role-specific font fallbacks, local-bounds logic, and Chromium font diagnostics | Hosted visual checks and Chromium glyph identities verified. CairoSVG glyph identities unverified. |
| Editable PNG | Opt-in exact original scene bytes and assets, including on selected-frame exports | 18 byte-exact hosted recoveries. Editor import is separate and unverified. |
| Word recap | Vector, framed, and embedded-image diagrams | Hosted functional acceptance in 1.3.0 with a known frame contrast defect. Accessible profile preferred for 1.3.1 Word figures. |

Crop records, signed image flips, other nonidentity image scale values, and
rounded image corners are rejected by 1.3.1. Nested frames, rotated frames,
freehand elements, and nonzero roughness remain outside the supported subset.
Publication-safe export is not available as a dedicated mode. A normal
editable export may retain invisible content.
