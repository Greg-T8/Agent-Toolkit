# Excalidraw SVG Implementation Tracker

Embedded-image rendering is hosted accepted in 1.3.0. The separate
embedded-image Word recap remains pending and blocks crop and flip
implementation. The [acceptance record](./acceptance-record.md) distinguishes
the hosted run from artifact checks. The [roadmap](./roadmap.md) describes
the next phases.

| ID | Work item | Status | Evidence or exit condition |
| --- | --- | --- | --- |
| `SVG-A1` | Automatic recap renderer and backend selection | Hosted accepted, 1.2.0 | Verified attachment-free SVG plus Chromium selection. Recheck for the image-bearing recap. |
| `SVG-A2` | Basic framed architecture rendering | Hosted accepted, 1.2.0 | Three frames, 21 member elements, and three SVG frame clips. |
| `SVG-A3` | Vector and framed Word recap | Hosted accepted, 1.2.0 | Byte-identical opaque PNGs, captions and alternative text, and all pages inspected. Does not close `SVG-A6`. |
| `SVG-A4` | Hosted alpha regression | Hosted accepted, 1.2.0 | Both backends, both scales, translucent canvas and edges, and scene recovery. |
| `SVG-A5` | Hosted frame clipping suite | Hosted accepted, 1.2.0 | 24 positive frame exports and eight expected rejections. |
| `SVG-I1` | Inline PNG and JPEG rendering | Hosted accepted, 1.3.0 | 48 successful renders, 64 expected rejections, and verified assets, pixels, and metadata. |
| `SVG-A6` | Embedded-image Word recap | Pending hosted test | Meet the [Word gate](#embedded-image-word-gate) before starting `SVG-I2` implementation. |
| `SVG-D1` | Compiler delivery scalability | Reevaluated; decision pending | Benchmark deterministic staging before changing delivery. See the [comparative evaluation](./compiler-delivery.md). |
| `SVG-D2` | Frame presentation options | Evaluated; unchanged | An optional SVG-only styling profile remains separate from native frames and image transforms. |
| `SVG-I2` | Native image cropping and flipping | Design and fixtures ready; implementation blocked | `SVG-A6` must pass. Run the [feature-specific acceptance matrix](./image-crop-and-flip.md#feature-specific-acceptance-criteria) after implementation. |
| `SVG-P1` | Publication-safe export | Evaluated; not implemented | Review the [separate publication profile](./image-crop-and-flip.md#publication-safe-export). Do not change default editable exports. |

## Embedded-image Word gate

Use installed Agent Toolkit 1.3.57 / Excalidraw SVG 1.3.0 in a fresh hosted
recap. Stage release resources without attachments. Verify the compiler
before use, log the actual renderer and backend, and report any failure
without switching either. Use a source-grounded recap with at least one
image-bearing diagram. Include real inline PNG and JPEG elements and a
selected-frame diagram that visibly clips a member.

Export opaque white 3× PNGs with scene metadata off for the ordinary Word
distribution path. Retain the editable scenes and standalone exports
separately. Verify that each Word image relationship resolves to a
byte-identical PNG. Check captions, alternative text, and at least 300
effective ppi at placed size. Report source raster resolution separately
from placement resolution. Inspect all rendered Word pages for legibility,
clipping, and pagination. Record exact release and backend versions,
hashes, commands, and visual findings. SVG or PNG acceptance alone does
not pass this gate.
