# Excalidraw SVG implementation tracker

Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0 is the known-good Chromium-based
Word publication baseline. The [acceptance record](./acceptance-record.md)
separates that result from the targeted two-backend matrix and the open
release and delivery gates.

| ID | Work item | Status | Evidence or exit condition |
| --- | --- | --- | --- |
| `SVG-A1` | Automatic recap renderer and backend selection | Hosted accepted, 1.2.0 | Verified attachment-free SVG plus Chromium selection. Recheck for the image-bearing recap. |
| `SVG-A2` | Basic framed architecture rendering | Hosted accepted, 1.2.0 | Three frames, 21 member elements, and three SVG frame clips. |
| `SVG-A3` | Vector and framed Word recap | Hosted accepted, 1.2.0 | Byte-identical opaque PNGs, captions and alternative text, and all pages inspected. Does not close `SVG-A6`. |
| `SVG-A4` | Hosted alpha regression | Hosted accepted, 1.2.0 | Both backends, both scales, translucent canvas and edges, and scene recovery. |
| `SVG-A5` | Hosted frame clipping suite | Hosted accepted, 1.2.0 | 24 positive frame exports and eight expected rejections. |
| `SVG-I1` | Inline PNG and JPEG rendering | Hosted accepted, 1.3.0 | 48 successful renders, 64 expected rejections, and verified assets, pixels, and metadata. |
| `SVG-A6` | Embedded-image Word recap | Hosted functional pass, 1.3.0 | Eight pages, two byte-identical opaque PNGs, and one nonblocking frame contrast defect. See the [Word gate](#embedded-image-word-gate). |
| `SVG-D1` | Shared script delivery | 1.3.63 scoped hosted functional pass; package designation blocked | [Task 04J closeout](./acceptance-record.md#scoped-shared-delivery-acceptance-agent-toolkit-1363): two consumers with an existing compatible ChatGPT Library cache. Exact hosted package provenance remains open. The benchmark is deferred. |
| `SVG-D2` | Frame accessibility and presentation | 1.4.0 hosted Chromium Word accepted | The [publication evidence](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360) covers automatic profile selection, contrast against white, and publication pixels. |
| `SVG-D3` | Cross-backend frame typography | Open | [CairoSVG text investigation](./cairosvg-frame-text-investigation.md): 1× whitespace, Unicode fallback, missing-glyph diagnostics, and descender spacing. |
| `SVG-I2` | Native image cropping and flipping | Scoped hosted acceptance, 1.4.0 | Targeted Chromium and CairoSVG matrix plus Chromium Word publication passed. See the [regression evidence inventory](./regression-evidence.md). |
| `SVG-R1` | Complete cross-backend release acceptance | Open | Retest CairoSVG text, crosshatch, and remaining aggregate resource-limit boundaries. |
| `SVG-E1` | Hosted native Excalidraw editor import | Open | Verify import and editing in the hosted native editor. Exact scene recovery and local editor tests do not close this gate. |
| `SVG-P1` | Publication-safe export | Next proposed feature; not implemented | Review the [feature decision gate](./roadmap.md#next-feature-decision) for an opt-in flattened PNG. Keep default editable outputs unchanged. |

## Embedded-image Word gate

The [1.3.0 hosted Word recap](./acceptance-record.md#hosted-embedded-image-word-recap)
closes the functional gate. Its frame contrast defect remains a historical
result. The [1.3.2 accepted run](./acceptance-record.md#hosted-chromium-word-publication-agent-toolkit-1359)
retested embedding, frame presentation, and automatic profile selection.
The [1.4.0 run](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360)
also verified crop and flip integration and the final Markdown prose.
