# Excalidraw SVG hosted acceptance record

Agent Toolkit 1.3.55 / Excalidraw SVG 1.2.0 passed automatic renderer selection,
basic framed architecture rendering, and Word recap integration in the
December 6, 2026, hosted run. Output is non-native.

## Evidence reviewed

The supplied `Agent-Toolkit-1.3.55-Recap-Artifacts.zip` contains
`verification-report.txt`, one Word document, and two matching sets of
editable scenes, SVGs, and PNGs. Archive SHA-256:
`306f7180f364199b9e737b2a80504fe7846fc7ba380a237283164c8fb8bbc0ed`.
The ZIP is evidence delivered after the run. It was not an input to the hosted
renderer.

| Check | Evidence and result |
| --- | --- |
| Automatic selection | The hosted report records Excalidraw SVG with Chromium 144.0.7559.96 and Playwright 1.57.0. The host staged installed skill text without attachments or a directly mounted compiler. It used no substitute renderer or backend. |
| Compiler integrity | The report records a 42,894-byte source file matching SHA-256 `e3e95d37725333fbe29ececc349042c47bb22afe10c4b7d1487534d28de93dc9` before execution. The first staged copy had the correct length but a different digest and did not run. A source-block check isolated a line-break difference. The corrected source passed an independent hash check and the compiler's self-check. The compiler is not in the ZIP. The local installed resource and committed Git blob independently match the release manifest. |
| Invocations and outputs | The report lists four zero exits: two initial renders and two final renders after layout revisions. The ZIP contains two final editable scenes and two standalone SVGs. Local ZIP inspection matched their SHA-256 values to the report and confirmed three actual frame elements, seven members per frame, and three corresponding rounded frame clip paths in the architecture SVG. |
| PNGs | The report records 3× scale and alpha extrema of 255–255 for both final PNGs. Local inspection confirmed both files are RGB without a transparency chunk and all eight corner pixels are opaque white. The final sizes are 2,358 × 1,236 px and 2,397 × 1,542 px. |
| Word package | Local inspection matched the DOCX digest to the report. Both inline image relationships resolve to PNG parts that are byte-identical to the standalone files. Their display widths are 6.25 and 6.00 inches, for 377.28 and 399.5 pixels per inch (about 377 and 400 ppi). The document contains both figure captions and alternative text. |
| Visual and font checks | The report records visual inspection of both final figures and all three final Word pages. The user reports a separate ChatGPT rerender and inspection of all three pages with no observed layout defects. Chromium reported Noto Sans for Nunito and DejaVu Sans Mono for Cascadia Code. The Word render used disclosed sans-serif and monospace substitutes. |

## Open acceptance gates

The recap does not exercise translucent backgrounds, the CairoSVG alpha
matrix, or the full frame suite. The package does not contain embedded scene
metadata in its PNGs. This review inspected the archive contents and document
structure. It did not rerun the hosted compiler or render the Word pages again.
The recap run did not verify native editor import or compare against Full.

| Gate | Status | Required evidence |
| --- | --- | --- |
| `SVG-A4`: Full hosted alpha regression | Pending | [Alpha regression prompt](./excalidraw-svg-alpha-hosted-prompt.md): both backends and scales, opaque and translucent backgrounds, fractional edges, element compositing, and scene metadata recovery. |
| `SVG-A5`: Full hosted frame clipping suite | Pending | [Frame clipping prompt](./excalidraw-svg-frames-hosted-prompt.md): both backends, overlap and scene order, crossing and fully clipped members, selected-frame export, invalid input diagnostics, and metadata recovery. |

Run each gate against the intended release with its manifest. Record static,
hosted, and editor evidence separately. See the
[Word recap acceptance prompt](./excalidraw-svg-recap-hosted-prompt.md) to
reproduce the accepted path and the
[implementation tracker](./excalidraw-svg-implementation-tracker.md) for next
steps.
