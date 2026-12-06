# Local validation for Excalidraw SVG 1.3.1

Agent Toolkit 1.3.58 is a frame accessibility candidate. The
[1.3.0 acceptance record](./acceptance-record.md) remains the hosted
functional baseline. Local checks do not close the new hosted contrast
or Word recap checks.

| Validation | Local result |
| --- | --- |
| Chromium regression suite | 38 passed on Windows with Chromium 159.0.8154.6. Six CairoSVG cases were skipped in this environment. |
| CairoSVG regression suite | 37 passed across the Ubuntu run and a targeted retry with an absolute dependency path. Seven Chromium cases were skipped in Ubuntu. CairoSVG version: 2.7.1. |
| Contrast and alpha | Both backends produced the expected opaque frame paint on white and pale custom canvas colors. Both preserved the transparent and translucent backdrops. White ratios: 4.76:1 border and 7.58:1 label. |
| Historical positive matrix | All 48 cases rendered with the accessible profile. The 384 historical pixel probes passed at their recorded coordinates and tolerances. All 18 metadata-bearing PNGs recovered the exact editable scene. |
| Historical rejections | All 64 recorded invocations rejected the same inputs with the expected diagnostics and no output files. |
| Known-good profile comparison | For the two archived Word scenes, the candidate's native-like SVGs matched those produced by the verified 1.3.0 compiler on the same host byte-for-byte. With the accessible profile, only the frame colors changed. |
| Word replay | The two accessible 3× figures were opaque, held no editable scene metadata, and embedded byte-for-byte in a scratch DOCX. Microsoft Word opened it read-only, repaginated to eight pages, and reported two inline images. Pages were not visually inspected in this local replay. |
| Packaged compiler | 62,244 bytes, canonical LF, SHA-256 `7c5dec17a4ae91f4464a267a43aebc797fd12a04ae187d92449c8f984873e6f3`. The archive matches the manifest and checkout exactly. Reusing the independently verified extracted compiler passed. |
| Scratch rebuild | The compiler and 134 other entries were byte-identical. Three generated manifests were equivalent after ignoring JSON key order or the generation timestamp. The outer ZIP was not byte-reproducible. |

The regression tests cover frame paint controls, bounds, selected-frame
geometry, rounded clipping, scene integrity, image validation, background
alpha, connector geometry, and typography. CairoSVG used isolated test-only
dependencies. Neither runtime backend downloaded or installed anything.
No hosted first-pass staging time or interactive editor import was measured.

The [versioned plugin](../../skills/_bundles/agent-toolkit-1.3.58.plugin.zip)
contains 12 skills and 138 entries. Its SHA-256 is
`892c6c782bdb10403f5ab67c77233c4771e5ead2ea837e6e26cc8c252f42a870`.
The 1.3.57 archive and the packaged Full exporter files were unchanged.

Run the [hosted frame contrast prompt](./hosted-frame-contrast-prompt.md)
and [hosted Word recap prompt](./hosted-word-recap-prompt.md) to verify the
candidate in the host.
