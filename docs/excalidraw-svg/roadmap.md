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
| Pilot | Shared script delivery | [1.3.63 hosted functional pass](./acceptance-record.md#scoped-shared-delivery-acceptance-agent-toolkit-1363) for the two consumers with an existing compatible cache. Exact package and source designation is provenance-blocked. |
| Separate | Remaining release regressions | Cover crosshatch and remaining aggregate resource-limit boundaries. Verify native Excalidraw editor import in the hosted environment as a separate gate. |
| 05 through 05C | Opt-in flattened PNG | [Scoped acceptance](./acceptance-record.md#scoped-flattened-png-acceptance-agent-toolkit-1364) for the exact authenticated Excalidraw SVG 1.5.0 compiler. |
| 05D | Flattened PNGs in Word recaps | [Local implementation](./task05d-local-word-verification.md) in Agent Toolkit 1.3.65. |
| 05E-3 | Ordinary delivery audit | [Publication passed and ordinary delivery failed](./acceptance-record.md#task-05e-3-publication-passed-and-ordinary-delivery-failed). |
| 05E-4 | Corrected Word and source delivery | [Local verification](./task05e4-local-delivery-verification.md) in Agent Toolkit 1.3.66. [Hosted delivery and publication-only regression](./hosted-recap-delivery-follow-up.md) remain pending. |
| 4 | Rounded elbow joins | Preserve stored routes, endpoints, and tangent directions. Test short segments, consecutive turns, dashes, rotation, and bounds against Full. |
| 5 | Additional arrowheads | Inventory native scene values. Verify open, filled, and cardinality shapes on both ends and on curves. |
| 6 | Additional patterned fills | Compare spacing, opacity, rotation, and clipping on both backends. Document non-native differences. |
| 7 | Connector and text fidelity | Improve curve interpolation, font metrics, and fallback diagnostics with native references. No packaged font requirement. |

The shared delivery pilot and rendering roadmap have separate acceptance
gates. The pilot result does not authorize broader adoption.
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

## Flattened PNG acceptance

Keep unflagged PNGs, editable PNGs, and SVGs unchanged. The accepted
`--flatten-png` path keeps the rasterized samples and alpha and clears
RGB where alpha is zero. It doesn't redact visible or partially transparent
content. Share the flattened PNG separately from source-bearing artifacts.

Use the [proposed hosted follow-up](./hosted-recap-delivery-follow-up.md)
for the 1.3.66 candidate. Test migration, ordinary Word and source delivery,
and explicit publication-only delivery separately. Don't repeat the renderer
matrix unless compiler bytes change. Keep release provenance and promotion
separate from functional acceptance.

## Follow-up priorities

Keep these items separate from shared delivery acceptance:

1. **Recap quality:** Check pagination and sparse final pages. Keep
   attempt-specific logs. Record the final checked Markdown SHA-256 and how
   that input relates to the delivered content. Investigate checker `--help`
   exit 2 and report font fallbacks.
2. **Delivery maintenance:** Define automatic cache lifecycle and upgrades,
   including missing-cache behavior beyond the tested migration. Run a clean
   benchmark only if it informs an operational decision. Defer further
   loader or compiler size optimization until measurements show a need.
3. **Rendering:** Cover aggregate resource limits and the crosshatch
   regression. Resolve CairoSVG Unicode fallback, 1× whitespace, and frame
   label spacing. Keep rounded elbows, a dark-background profile, additional
   arrowheads and fills, native fidelity, and native editor import on the
   backlog.
