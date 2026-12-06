# Local Frame Label Bounds Validation

Agent Toolkit 1.3.59 / Excalidraw SVG 1.3.2 meets the local tight-bounds
target on both backends. The [original hosted fixture](../../skills/tests/fixtures/excalidraw-svg-frame-hosted-1.3.1.excalidraw)
is unchanged. The measurements below use the original custom style and a
transparent, zero-padding 3× export. The local before and after runs for
each backend used the same environment.

| Run | Before dimensions | Before right margin | After dimensions | After right margin |
| --- | ---: | ---: | ---: | ---: |
| Archived hosted Chromium and CairoSVG | 5,354 × 1,577 px | 1,154 px | Not run | Not run |
| Local Chromium 159.0.8154.6 | 5,354 × 1,573 px | 1,154 px | 4,191 × 1,573 px | 3 px |
| Local CairoSVG 2.7.1 | 5,354 × 1,577 px | 1,154 px | 4,191 × 1,577 px | 3 px |

The whole-scene width dropped from 1,784.67 to 1,397 scene units. The right
margin dropped from about 384.67 to one scene unit. Windows used Consolas
Bold and Ubuntu used DejaVu Sans Mono Bold for frame-label measurements.
The 32-unit padded references contained the same ink extents within
raster tolerance. All reference ink fit the tight viewBox. The compiler
calculated bounds before rendering. It did not crop raster output.

## Regression evidence

| Check | Result |
| --- | --- |
| Local renderer suite | 48 tests covered across the two explicit backend runs. Windows passed 41 and skipped seven CairoSVG cases. Ubuntu passed 40 and skipped eight Chromium cases. |
| Font and geometry probes | The focused tests cover regular sans-serif and bold monospace, several sizes, short and long labels, wide Unicode, baseline-relative overhang, fractional geometry, thick strokes, hidden labels, estimation diagnostics, and zero and nonzero padding. |
| Archived hosted frame matrix | All 38 commands replayed. Each backend preserved the three selected frame viewports and exact SVG and decoded PNG bytes across all three profiles. Inline asset data matched the source, and all 38 metadata payloads recovered the original scene bytes. |
| Invalid image and scene inputs | All 64 historical rejection cases matched their expected diagnostics and wrote no outputs. |
| Local Word media replay | Both opaque 3× PNGs embedded byte-for-byte, at 326.6 and 345.7 effective ppi. Word reopened the scratch DOCX with eight pages and two inline images. This explicit local replay does not prove automatic hosted selection. |

The [new plugin archive](../../skills/_bundles/agent-toolkit-1.3.59.plugin.zip)
contains 12 skills and 138 entries. Its SHA-256 is
`67f312c7bc25b8a56695f76440a1e431002fd890b1f6fc07a01f9074a7b8c217`.
The packaged compiler matches the [release manifest](../../skills/personal/design/excalidraw-svg/scripts/release-manifest.json):
65,905 bytes, canonical LF, SHA-256
`410ae785fddee6477810cf8ffeb7a284cfa54ab0845375e36cd930ad0faeac58`.
The prior bundle, Full exporter, and packaged recap instructions did not
change.

The candidate preserves the original accessible light palette. Dark mode,
compiler delivery changes, and image cropping and flipping are not
included. The [focused frame bounds](./hosted-frame-label-bounds-prompt.md)
and [automatic accessible Word recap](./hosted-word-recap-prompt.md) tests
must both pass before hosted acceptance.
