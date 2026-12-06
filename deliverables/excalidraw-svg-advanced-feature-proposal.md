# Excalidraw SVG Advanced Feature Proposal

The hosted Word recap gate passed. After the local background regression
matrix passed, phase 1 was implemented in Excalidraw SVG 1.2.0; its hosted
acceptance remains pending. Phases 2 through 7 remain proposals. Keep Lite,
SVG, and Full independently selectable. SVG output remains a non-native
approximation. Do not change the official Full exporter or silently switch
backends.

| Phase | Capability and dependencies | Complexity and regression risks | Acceptance criteria |
| --- | --- | --- | --- |
| 1 | **Frames and clipping: implemented locally.** Axis-aligned frame membership, rounded clipping, scene order, and selected-frame export use SVG clip paths. | High. Nested and rotated frames and disabled clipping are rejected. Labels and outlines are approximations. | Local SVG and PNG tests passed on both rasterizers, and a selected frame was compared with a Full export. Run the hosted frame acceptance prompt and test more editor-authored scenes before claiming hosted acceptance. |
| 2 | **Embedded images.** Resolve `fileId` in scene `files`; validate MIME type and data URLs. Embed supported image bytes directly in SVG without network access. | Medium to high. Missing files, unsupported MIME types, large payloads, transparency, scene order, and SVG consumer differences can alter output or exhaust memory. | Test PNG and JPEG, transparent images, rotation, opacity, missing and malformed data, layering, and source preservation on both backends. Confirm no external fetches and compare with Full. |
| 3 | **Image cropping and flipping.** Build on image resolution and implement crop rectangle, natural dimensions, and horizontal and vertical transforms. | High. Coordinate spaces, rotation order, aspect ratio, cropping, and flipped crop boundaries can diverge from the editor or expose hidden pixels. | Use editor-generated fixtures for each crop and flip combination, including rotation and clipping. Compare visible content and bounds with Full; reject malformed crop metadata. |
| 4 | **Rounded elbow connectors.** Extend stored elbow routes with rounded joins while preserving endpoints, arrowhead orientation, and line styling. | Medium to high. Short segments, consecutive bends, rotation, and corner radius can cause overlaps, distorted routes, or incorrect arrowheads. | Test each corner orientation, short and zero-length segments, dashed strokes, rotation, both ends, and bounds. Compare with Full; preserve stored routes rather than inventing rerouting. |
| 5 | **Additional arrowheads.** Inventory supported Excalidraw scene values and implement named shapes using endpoint tangents. | Medium. Semantic distinctions such as filled versus open and crow's-foot cardinality must not collapse into the same shape. Heads can be clipped at tight bounds. | Use one fixture per supported style at both ends, rotated and on curves. Compare silhouette and direction with Full; verify bounds and reject unknown values. |
| 6 | **Additional patterned fills.** Add explicitly selected fill styles after studying their scene semantics. | Medium. Pattern spacing, color, clipping, scaling, and opacity differ between SVG backends and RoughJS. Exact hand-drawn parity is not implied. | Test each style in rotated shapes, varied stroke widths, opacity, and transparent backgrounds on both backends. Compare with Full and document approximations. |
| 7 | **Connector and text fidelity.** Refine curve interpolation, endpoint tangents, glyph metrics, multiline alignment, and fallback reporting. No packaged binary fonts or network dependency. | High and ongoing. Editor versions, shaping, Unicode fallback, platform fonts, and cross-backend metrics can move labels or change curve paths. | Maintain editor-authored fixtures and Full visual references for scripts, Unicode, multiline alignment, rotations, varied fonts, long labels, and curve geometries. Measure clipping and bounds; distinguish predicted from observed glyph fonts and disclose remaining differences. |

## Cross-phase release checks

- Preserve existing scene bytes and metadata round trips. Verify actual editor
  import for representative embedded-scene PNGs.
- Run existing fractional-canvas, background, font, transparency, and backend
  regressions for every phase. Add targeted fixtures for each new capability.
- Keep runtime execution offline and attachment-free. Do not install
  dependencies or rely on inaccessible packaged binary assets.
- Test the packaged compiler and manifest locally, then run attachment-free
  hosted acceptance. Report native Full visual comparisons separately from
  SVG renderer behavior and hosted Word integration.
