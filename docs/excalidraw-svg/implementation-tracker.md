# Excalidraw SVG Implementation Tracker

Embedded-image rendering and Word recap integration passed functionally
in 1.3.0. The [acceptance record](./acceptance-record.md) distinguishes
the frame contrast defect from functional acceptance. The
[roadmap](./roadmap.md) describes the frame-only candidate and next phases.

| ID | Work item | Status | Evidence or exit condition |
| --- | --- | --- | --- |
| `SVG-A1` | Automatic recap renderer and backend selection | Hosted accepted, 1.2.0 | Verified attachment-free SVG plus Chromium selection. Recheck for the image-bearing recap. |
| `SVG-A2` | Basic framed architecture rendering | Hosted accepted, 1.2.0 | Three frames, 21 member elements, and three SVG frame clips. |
| `SVG-A3` | Vector and framed Word recap | Hosted accepted, 1.2.0 | Byte-identical opaque PNGs, captions and alternative text, and all pages inspected. Does not close `SVG-A6`. |
| `SVG-A4` | Hosted alpha regression | Hosted accepted, 1.2.0 | Both backends, both scales, translucent canvas and edges, and scene recovery. |
| `SVG-A5` | Hosted frame clipping suite | Hosted accepted, 1.2.0 | 24 positive frame exports and eight expected rejections. |
| `SVG-I1` | Inline PNG and JPEG rendering | Hosted accepted, 1.3.0 | 48 successful renders, 64 expected rejections, and verified assets, pixels, and metadata. |
| `SVG-A6` | Embedded-image Word recap | Hosted functional pass, 1.3.0 | Eight pages, two byte-identical opaque PNGs, and one nonblocking frame contrast defect. See the [Word gate](#embedded-image-word-gate). |
| `SVG-D1` | Compiler delivery scalability | Retain one compiler | Hosted recap reused a verified copy without restaging. A cold first-pass comparison remains open. See the [comparative evaluation](./compiler-delivery.md). |
| `SVG-D2` | Frame accessibility and presentation | Local validation passed in 1.3.1; hosted verification pending | [Local results](./local-frame-validation.md), [frame contrast prompt](./hosted-frame-contrast-prompt.md), and [Word recap prompt](./hosted-word-recap-prompt.md). |
| `SVG-I2` | Native image cropping and flipping | Gate passed; deferred from frame-only release | Design and fixtures are ready. Run the [feature-specific acceptance matrix](./image-crop-and-flip.md#feature-specific-acceptance-criteria) after implementation. |
| `SVG-P1` | Publication-safe export | Evaluated; not implemented | Review the [separate publication profile](./image-crop-and-flip.md#publication-safe-export). Do not change default editable exports. |

## Embedded-image Word gate

The [1.3.0 hosted Word recap](./acceptance-record.md#hosted-embedded-image-word-recap)
closes the functional gate. Its frame contrast defect remains a historical
result. The [1.3.1 Word recap prompt](./hosted-word-recap-prompt.md) retests
embedding, frame presentation, and the selected-frame contract against the
new release.
