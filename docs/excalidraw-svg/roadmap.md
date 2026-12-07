# Excalidraw SVG roadmap

Keep Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0 as the known-good
Chromium-based Word publication baseline. Preserve the 1.3.0 hosted image
matrix as separate evidence. The 1.4.0 targeted matrix does not close
complete cross-backend release acceptance.

| Phase | Capability | Status and next decision |
| --- | --- | --- |
| 1 | Background alpha, frames, and vector Word recap | Hosted accepted in 1.2.0. Preserve both the separate alpha/frame suites and the Word recap behavior. |
| 2 | Inline PNG and JPEG | Hosted rendering and [Word integration](./acceptance-record.md#hosted-embedded-image-word-recap) accepted functionally in 1.3.0. |
| 2a | Accessible SVG frame styling | [Hosted Chromium Word publication accepted in 1.3.2](./acceptance-record.md#hosted-chromium-word-publication-agent-toolkit-1359). |
| 3 | Native source crop and signed flips | [Scoped hosted acceptance in 1.4.0](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360): targeted matrix on both backends and Chromium Word publication. |
| Separate | CairoSVG frame typography | [Investigate scale-dependent whitespace, Unicode fallback, glyph diagnostics, and descender spacing](./cairosvg-frame-text-investigation.md). Keep cross-backend acceptance open. |
| Next | Shared script delivery | [Run one 1.3.62 manifest recovery diagnostic](./hosted-manifest-delivery-diagnostic.md). Task 04B recovered all executables in one 1.3.61 conversation but staged both full manifests. Test first cache creation and fresh recovery separately. Defer repeatability testing and keep 1.3.60 as the publication baseline. |
| Separate | Remaining release regressions | Cover crosshatch and remaining aggregate resource-limit boundaries. Verify native Excalidraw editor import in the hosted environment as a separate gate. |
| Separate | Optional publication-safe output | Evaluate as an explicit, noneditable derivative. Do not delay or change the default editable export contract. |
| 4 | Rounded elbow joins | Preserve stored routes, endpoints, and tangent directions. Test short segments, consecutive turns, dashes, rotation, and bounds against Full. |
| 5 | Additional arrowheads | Inventory native scene values. Verify open, filled, and cardinality shapes on both ends and on curves. |
| 6 | Additional patterned fills | Compare spacing, opacity, rotation, and clipping on both backends. Document non-native differences. |
| 7 | Connector and text fidelity | Improve curve interpolation, font metrics, and fallback diagnostics with native references. No packaged font requirement. |

The [script delivery pilot](./shared-script-delivery-pilot.md) runs independently
of the feature roadmap. Do not adopt the format more widely before hosted
measurement. If transcription still dominates, test compact text separately.
Keep Lite, SVG, Full, and the PNG backends independently
selectable. Keep the optional SVG-only frame styling profile separate;
styling may change chrome bounds but must not change the frame clip,
membership, or selected-frame geometry.

The accessible palette is intended for white and light backgrounds.
For dark backgrounds, prefer an explicitly selectable palette over
automatic recoloring: existing exports keep their colors and callers
can opt in after checking adjacent artwork. For example, on `#0f172a`,
`#94a3b8` gives 6.96:1 for the border and `#e2e8f0` gives 14.48:1 for
the label. These are calculated canvas-only ratios for possible
overrides, not a new profile. A future
background-aware option would need to handle unknown backdrops,
overlapping artwork, and contrast changes after composition. Neither
option is part of this correction.

Every release replays the existing vector, alpha, frame, image, validation,
metadata, and recap baseline. Use byte-verified installed resources,
already available dependencies, and local execution. No attachments,
runtime downloads, dependency installation, MCP services, or hosted
infrastructure are needed by the renderer. Do not require inaccessible
binary payloads, substitute generated images for source assets, switch
renderers or backends silently, or change the official Full exporter.

The [implementation tracker](./implementation-tracker.md) records gate
status. The [supported feature inventory](./supported-features.md)
distinguishes shipped behavior from hosted verification.
