# Local crop and flip validation

The Excalidraw SVG 1.4.0 candidate passed local Chromium and CairoSVG crop and flip
validation against the unchanged official Full exporter. For the later
hosted results, see the [1.4.0 acceptance record](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360).

## Native comparison

The [crop and flip suite](../../skills/tests/test_excalidraw_svg_crop_flip.py)
uses the [approved pixel oracle](../../skills/personal/design/excalidraw-svg/references/crop-flip/expected.json).
The official reference was Excalidraw 0.18.1 through Full, with Chromium
158.0.8127.108. The local candidate used the same Chromium executable
through Playwright 1.65.2. For CairoSVG 2.7.1, the local run used native
Windows Cairo 1.18.6 and the same Pillow 12.3.0 decoder.

| Check | Local result |
| --- | --- |
| Native 3× transform matrix | 52/52 direct comparisons passed on each backend. All outputs measured 1,494 × 1,143 px. Largest difference: one channel level. Both candidate backends received the same standalone SVG. |
| Independent oracle | 208/208 passed: 52 probes per backend at each of 1× and 3×. |
| Rotated fractional crop | Candidate measured 99 × 81 px at 1× and 296 × 241 px at 3×. Full matched the 3× dimensions. |
| High-contrast crop | All 168 center-row sample positions on each backend matched Full within four channel levels at 3×. The alpha bounds were exactly the 144 × 144 px crop viewport. |
| Selection and opacity | Exact 96 × 76 scene-unit selected view, with clear rounded corners, scene-order compositing, and no nonmember or frame chrome. Verified transparent, opaque white, and translucent output cases. |
| Source and metadata | Original PNG and JPEG bytes in all 13 matrix image references. Exact scene bytes recovered from opt-in whole and selected PNG metadata. |
| Native editor import | The offline editor loaded all 13 matrix images from both the original scene and the embedded PNG. It loaded all seven elements, including four images, from both the frame fixture and its selected PNG. Crop records, scale signs, asset bytes, and an image placement edit were verified. |
| Invalid transforms | 16 malformed off-frame records rejected on both backend selections before output. |

The Windows verification reused available local libraries without installing
or downloading dependencies. It does not verify a hosted CairoSVG runtime
or its fonts.

## Earlier suites

The combined local unittest run passed all 55 tests with neither backend
skipped. The editor harness ran separately.

The archived 1.3.0 fixture replay ran 48 successful renders each with the
verified archived compiler and the candidate, 24 per backend. The candidate
passed all 384 archived pixel measurements. The 1.3.0 compiler predates
the changes to frame label fonts and hidden chrome bounds.

Against the verified 1.3.59 compiler, the same 48 candidate SVGs matched
exactly. All 24 CairoSVG images and 22 Chromium images matched on the initial
decoded-pixel comparison. Two Chromium 1× images had small RGB differences
with identical alpha and SVGs. Both pairs matched pixel for pixel on two
serial repeats.

Both Word figures and their padded references matched the 1.3.59 compiler
byte for byte in local Chromium. This checks the accepted render path,
not a new Word run.

The exact 1.3.0 compiler rejected all 64 archived negative invocations.
The candidate rejected the 58 still-invalid invocations and accepted the
three now-supported crop and flip fixtures under both explicit CLI backend
selections for standalone SVG. Only those three cases changed expectation.
The immutable archive retains the original expectations.

## Package verification

The Agent Toolkit 1.3.60 candidate contains 12 skills and 142 ZIP entries.
All 135 inventory hashes match. Its SHA-256 is
`bd97b1fa71b38966a4c6ce85b7f37d7d0d2bd10238dc7535360ac8449356f473`.
The compiler matches its [release manifest](../../skills/personal/design/excalidraw-svg/scripts/release-manifest.json).
Every previously shipped skill resource outside Excalidraw SVG matches the
1.3.59 archive byte for byte. This check predates scoped hosted acceptance.

## Reproduce the local comparisons

Use an environment with Pillow, Playwright, Chromium, CairoSVG, and native
Cairo already available. For the local native reference, keep Node.js and the
unmodified Full runtime available. Set `EXCALIDRAW_SVG_TEST_BROWSER` to the
Chromium executable and `EXCALIDRAW_SVG_TEST_FULL` to `1`. From the repository
root, run the renderer suites:

```powershell
# Run explicit backend checks and the optional Full reference comparison.
python -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v
```

Report skipped backends separately. The native reference is a local test,
not a dependency of the installed SVG renderer or hosted crop and flip tests.

## Hosted acceptance boundary

The [regression evidence inventory](./regression-evidence.md) keeps the
hosted crop and flip matrix separate from the hosted Word recap.
The editor checks used an offline local editor, not a hosted editor session.
Neither local raster checks nor a packaged artifact closes the
[CairoSVG text gate](./cairosvg-frame-text-investigation.md).
