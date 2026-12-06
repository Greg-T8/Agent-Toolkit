# Excalidraw SVG feature roadmap

Agent Toolkit 1.3.55 and Excalidraw SVG 1.2.0 passed hosted automatic
renderer selection, basic framed architecture rendering, and Word recap
integration. The full hosted alpha regression and frame clipping suite are
still pending. See the [acceptance record](./excalidraw-svg-acceptance-record.md)
and [implementation tracker](./excalidraw-svg-implementation-tracker.md).

Keep Lite, SVG, and Full independently selectable. SVG outputs are non-native
approximations. Do not change the official Full exporter or silently switch
backends. Planning can proceed independently. Keep feature implementation
gated on both pending hosted suites.

| Phase | Capability and dependencies | Complexity and regression risks | Acceptance criteria |
| --- | --- | --- | --- |
| 1 | **Frames and clipping.** Basic framed rendering passed in the hosted Chromium recap. Axis-aligned frame membership, rounded clipping, scene order, and selected-frame export are implemented. | High. Nested frames, rotated frames, and disabled clipping are rejected. Labels and outlines are approximations. | Local tests passed on both backends, and a selected frame was compared with a Full export. The separate [hosted frame suite](./excalidraw-svg-frames-hosted-prompt.md) remains pending. |
| 2 | **Embedded images: planned.** Resolve `fileId` in scene `files`. Render validated inline PNG and JPEG data, scaling, alpha, rotation, and frame clipping. | Medium to high. Decode budgets, source preservation, layering, and backend compatibility need separate checks. | Follow [the embedded image plan](./excalidraw-svg-embedded-image-plan.md#phase-2-initial-image-support). Verify both backends, editor import, and Word integration. |
| 3 | **Image cropping and flipping: planned separately.** Add image-local cropping and signed axis transforms after phase 2 passes. | High. Coordinate spaces and transform order can expose the wrong pixels or diverge from the editor. | Follow [the advanced transformation plan](./excalidraw-svg-embedded-image-plan.md#phase-3-cropping-and-flipping). Verify editor fixtures and Full visual references for combined transformations. |
| 4 | **Rounded elbow connectors.** Extend stored elbow routes with rounded joins while preserving endpoints, arrowhead orientation, and line styling. | Medium to high. Short segments, consecutive bends, rotation, and corner radius can cause overlaps, distorted routes, or incorrect arrowheads. | Test each corner orientation, short and zero-length segments, dashed strokes, rotation, both ends, and bounds. Compare with Full; preserve stored routes rather than inventing rerouting. |
| 5 | **Additional arrowheads.** Inventory supported Excalidraw scene values and implement named shapes using endpoint tangents. | Medium. Semantic distinctions such as filled versus open and crow's-foot cardinality must not collapse into the same shape. Heads can be clipped at tight bounds. | Use one fixture per supported style at both ends, rotated and on curves. Compare silhouette and direction with Full; verify bounds and reject unknown values. |
| 6 | **Additional patterned fills.** Add explicitly selected fill styles after studying their scene semantics. | Medium. Pattern spacing, color, clipping, scaling, and opacity differ between SVG backends and RoughJS. Exact hand-drawn parity is not implied. | Test each style in rotated shapes, varied stroke widths, opacity, and transparent backgrounds on both backends. Compare with Full and document approximations. |
| 7 | **Connector and text fidelity.** Refine curve interpolation, endpoint tangents, glyph metrics, multiline alignment, and fallback reporting. No packaged binary fonts or network dependency. | High and ongoing. Editor versions, shaping, Unicode fallback, platform fonts, and cross-backend metrics can move labels or change curve paths. | Maintain editor-authored fixtures and Full visual references for scripts, Unicode, multiline alignment, rotations, varied fonts, long labels, and curve geometries. Measure clipping and bounds; distinguish predicted from observed glyph fonts and disclose remaining differences. |

## Parallel design work

See the [compiler delivery and frame presentation evaluation](./excalidraw-svg-delivery-and-frame-evaluation.md)
for delivery options, the evidence needed before a refactor, and a proposed
SVG-only frame style profile. Neither proposal changes the renderer in 1.3.55.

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
