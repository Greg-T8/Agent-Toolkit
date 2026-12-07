# Excalidraw SVG supported feature inventory

This inventory applies to Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0.
The [release manifest](../../skills/personal/design/excalidraw-svg/scripts/release-manifest.json)
lists shipped capabilities. The [hosted acceptance record](./acceptance-record.md)
states which capabilities the archived tests exercised. SVG is an independent
renderer, not the native Excalidraw exporter.

| Area | Supported in 1.4.0 | Evidence boundary |
| --- | --- | --- |
| Images | Saved inline PNG and JPEG, independent width and height scaling, center rotation, image opacity, source alpha, and scene-order stacking | Hosted accepted on Chromium and CairoSVG. Original raster bytes are embedded in standalone SVG. |
| Crop and flip | Source-pixel crop, independent display sizing, horizontal and vertical reflection, then rotation | [Scoped hosted acceptance](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360) on Chromium and CairoSVG. |
| Frame exports | Axis-aligned frames, rounded member clipping, nonmember overlap in whole scenes, and exact selected-frame bounds | Hosted accepted in 1.2.0, including selected-frame metadata. Rechecked with images in 1.3.0. Labels and outlines remain approximate. |
| Frame presentation | Export-only accessible and native-like profiles; border color and width; label color, size, weight, and family; measured label bounds with estimated fallback | 1.4.0 passed hosted Chromium Word publication. CairoSVG text findings remain open. |
| Asset validation | Inline canonical Base64, supported media and valid decodes, per-asset and aggregate limits, and no external image paths or URLs | Targeted 1.4.0 rejections passed. Remaining aggregate boundaries and independent syscall tracing are unverified. Earlier evidence covers invalid off-frame input. |
| Canvas and alpha | Opaque, transparent, and translucent backgrounds; alpha-bearing fills and strokes; padding and fractional bounds | Hosted baseline accepted. Image-only tight bounds measured in 1.3.0. Whole-scene frame label allowances remain conservative. |
| Vector geometry | Rectangles, ellipses, diamonds, stored connector points, approximate quadratic curves, sharp elbow routes, supported arrowheads, solid/dashed/dotted strokes, and solid/hachure/cross-hatch fills | Targeted 1.4.0 checks cover a curved connector and hachure. The crosshatch regression remains open. |
| Typography | Multiline aligned text, role-specific font fallbacks, local-bounds logic, and Chromium font diagnostics | Hosted visual checks and Chromium glyph identities verified. CairoSVG glyph identities unverified. |
| Editable PNG | Opt-in exact original scene bytes and assets, including on selected-frame exports | 54/54 byte-exact hosted recoveries in the 1.4.0 matrix. Hosted native editor import remains unverified. |
| Word recap | Vector, framed, and embedded-image diagrams | Known-good 1.4.0 Chromium publication baseline, including crop and flip and automatic accessible profile selection. |

Image scale values other than `1` and `-1`, malformed crop records, and
rounded image corners are rejected. Nested frames, rotated frames,
freehand elements, and nonzero roughness remain outside the supported subset.
Publication-safe export is not available as a dedicated mode. A normal
editable export may retain invisible content.
