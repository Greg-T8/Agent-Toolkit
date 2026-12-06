# Excalidraw SVG Roadmap

Keep Excalidraw SVG 1.3.0 as the accepted inline image baseline. The next
implementation gate is the hosted embedded-image Word recap. Crop and flip
design and fixture preparation are complete, but renderer implementation
must wait for that test to pass.

| Phase | Capability | Status and next decision |
| --- | --- | --- |
| 1 | Background alpha, frames, and vector Word recap | Hosted accepted in 1.2.0. Preserve both the separate alpha/frame suites and the Word recap behavior. |
| 2 | Inline PNG and JPEG | Hosted rendering accepted in 1.3.0. Run [the separate Word gate](./implementation-tracker.md#embedded-image-word-gate). |
| 3 | Native source crop and signed flips | [Design, criteria, and fixtures ready](./image-crop-and-flip.md). Start implementation only after `SVG-A6` passes. |
| Separate | Optional publication-safe output | Evaluate as an explicit, noneditable derivative. Do not delay or change the default editable export contract. |
| 4 | Rounded elbow joins | Preserve stored routes, endpoints, and tangent directions. Test short segments, consecutive turns, dashes, rotation, and bounds against Full. |
| 5 | Additional arrowheads | Inventory native scene values. Verify open, filled, and cardinality shapes on both ends and on curves. |
| 6 | Additional patterned fills | Compare spacing, opacity, rotation, and clipping on both backends. Document non-native differences. |
| 7 | Connector and text fidelity | Improve curve interpolation, font metrics, and fallback diagnostics with native references. No packaged font requirement. |

The [compiler delivery evaluation](./compiler-delivery.md) runs independently
of the feature roadmap. Benchmark deterministic staging before changing
the shipped format. Keep Lite, SVG, Full, and the PNG backends independently
selectable. Keep the optional SVG-only frame styling profile separate;
styling may change chrome bounds but must not change the frame clip,
membership, or selected-frame geometry.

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
