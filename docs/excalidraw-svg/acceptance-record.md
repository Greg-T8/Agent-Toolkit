# Excalidraw SVG Hosted Acceptance Record

Agent Toolkit 1.3.57 / Excalidraw SVG 1.3.0 is the known-good functional
baseline for hosted inline PNG and JPEG rendering and embedded-image Word
recaps. Both suites passed functionally on December 6, 2026. The Word
recap recorded a nonblocking frame contrast defect. Neither suite accepts
image cropping or flipping.

## Release and evidence

The [permanent hosted evidence ZIP](../../skills/tests/fixtures/excalidraw-svg-hosted-1.3.0.zip)
is a byte-for-byte copy of the supplied archive. Its SHA-256 is
`51d270d79541bdccb600943d15020c4d037a7c7edf7ec0acb8e074be7bbc23c1`.
It contains the original consolidated `ACCEPTANCE-REPORT.md`, compiler and
manifest, three editable scenes, four original assets, 32 negative fixtures,
48 SVG and 48 PNG exports, logs, pixel measurements, metadata recoveries,
and the replay harness.

The archive was delivered after execution. It was not a renderer dependency.
Leave it unchanged and replay in a scratch copy.

The hosted suite used Python 3.13.5, Pillow 12.3.0, Chromium 144.0.7559.96
with Playwright 1.57.0, and CairoSVG 2.8.2. The staged compiler matched the
release manifest at 55,573 bytes and SHA-256
`4b4105659e7dc5fee554818460be04361d4ee427417c7093d9b6dc8006cdab4d`.

Three staged copies were hash-checked. Neither mismatch ran. The interval
from the first recorded write to verification was 188.879 seconds, a lower
bound on end-to-end staging. See the [delivery evaluation](./compiler-delivery.md).

The working-tree compiler inspected during this review was 55,705 bytes.
Its Python tokens matched the archived compiler, but the raw hash did not
match the release manifest. This is a checkout observation, not a problem
with the accepted artifact. Use the archived bytes for exact release replay.
Neither the working compiler nor its manifest was changed by this review.

## Hosted results

| Measure | Result |
| --- | ---: |
| Successful rendering executions | 48/48 |
| Correctly rejected invocations | 64/64 |
| Controlled pixel measurements | 384/384 |
| Byte-exact editable PNG metadata round trips | 18/18 |
| Recorded automated assertions | 1,057/1,057 |
| Acceptance criteria | 67 passed, 0 failed, 5 unverified |

The 64 rejections cover 32 inputs on two backend selections. They include
unsupported crop and flip inputs in this release.

The 1,057 assertions
include the pixel and structural checks. They are not separate executions.
The hosted review inspected all 48 images on five contact sheets and checked
representative 3× originals. The machine-readable register is
`measurements/acceptance-criteria.json` inside the archive.

## Independent artifact verification

The supplied ChatGPT verification and a separate workspace review of the
original archive confirmed the following results:

| Check | Result |
| --- | --- |
| ZIP integrity and inventory | All 301 entries readable with valid ZIP CRCs; all 300 inventory entries match their byte counts and SHA-256 values. The inventory does not list itself. |
| Released compiler | Archived byte count and SHA-256 match the release manifest. |
| Standalone SVGs | All 48 parse; all 276 inline raster references match exact original asset bytes. The supplied verification also checked standalone behavior. |
| PNGs | All 48 decode and all chunk CRCs match. |
| Editable scene recovery | All 18 metadata-bearing PNGs decompress to their original scene bytes, including unrelated assets where present. |
| Pixel measurements | All 384 recorded coordinates resampled from the original PNGs without discrepancies. |

Artifact verification did not rerun the hosted matrix, Word recap, or an
interactive editor import. See the [supported feature inventory](./supported-features.md)
for the release scope.

## Hosted embedded-image Word recap

The [permanent Word recap ZIP](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.3.0.zip)
preserves the DOCX, the consolidated `VERIFICATION-REPORT.md`, both editable
scenes, standalone SVG and PNG files, all four original assets, the release
compiler and manifest, and supporting logs and measurements. The archived
SHA-256 is `6766b2b7526cfc0f6b8309cffcf559ade20b7c484eeaf52fb956575a4c3134bc`.

| Measure | Result |
| --- | --- |
| Functional gate | Passed. Eight pages visually inspected in the hosted run. |
| Render executions | Two successful Chromium invocations. The previously verified compiler was rechecked against a fresh manifest and reused with zero extra staging attempts. |
| Diagrams | Two opaque white 3× PNGs. Sizes: 2,123 × 1,034 px and 2,247 × 1,298 px. Effective resolution: 326.6 and 345.7 ppi at 6.5 in. |
| Editable and standalone evidence | Three actual frames, nine image elements, four original PNG and JPEG assets, and nine corresponding inline SVG payloads. The architecture figure was a whole-scene export. The separate renderer suite covers selected-frame exports. |
| Word embedding | Both image parts are exact copies of the PNGs, with inline relationships, captions, and alternative text. |
| Criteria | 24 passed, 1 failed, and 3 unverified. Separate from the 72 rendering-suite criteria. |

The workspace review checked both ZIP and DOCX integrity, both scene
digests, the compiler's exact 55,573-byte release hash, and the original
asset bytes in all nine SVG image references. It also verified both
inline Word image relationships, PNG byte identity, and complete opacity.
The workspace review did not repeat the hosted visual inspection.

**Nonblocking defect:** On white, the original `#bbbbbb` frame boundary
measures 1.92:1 and the `#999999` frame label measures 2.85:1. These fall
below the 3:1 boundary and 4.5:1 label targets.

The three unverified Word criteria are the installed automated editorial
check, exact design fonts, and interactive native Excalidraw editor
import. The hosted run used a manual editorial review and disclosed local
font substitutes. Preserve these historical verdicts when rerunning the
new profile.

## Hosted frame profile, Agent Toolkit 1.3.58

The [1.3.1 hosted frame archive](../../skills/tests/fixtures/excalidraw-svg-frame-acceptance-1.3.1.zip)
preserves the compiler and manifest, report, scene, assets, 38 SVG and PNG
pairs, pixel measurements, and staging logs. The
[editable scene](../../skills/tests/fixtures/excalidraw-svg-frame-hosted-1.3.1.excalidraw)
is also available byte-for-byte as a regression fixture. The archive
SHA-256 is `2c63ca40d674207d5e0c02bff393fdfac49c23a40544288710f15047b8da36cf`.
Local verification matched all 149 inventory hashes and the exact
62,244-byte compiler. It independently measured both original PNGs.

Hosted results were 34 passed, three failed, and seven unverified.
All 38 invocations exited successfully. Frame clipping, embedded-image
rendering, and exact metadata recovery passed. The three failures were
excessive right-side canvas, dark-background label contrast, and the first
cold staging attempt. The compiler matched its manifest on attempt two,
before execution.

The unverified checks cover exact cold retrieval-to-verification time,
final contrast for transparent and translucent canvases, contrast against
all adjacent artwork, exact requested fonts, actual CairoSVG glyph
identities, and interactive editor import.

Both custom zero-padding PNGs measured 5,354 × 1,577 px and had 1,154 px
of transparent right margin. That is 384.67 scene units, or 21.55% of
the width.

On white, the accessible border and label measured 4.76:1
and 7.58:1. On the light canvas, they measured 4.34:1 and 6.92:1.
The dark label measured 2.36:1. These are canvas measurements, not
compliance claims for arbitrary artwork or unknown backdrops.

Agent Toolkit 1.3.59 is a local candidate. Do not mark it hosted accepted
until both the [focused frame bounds test](./hosted-frame-label-bounds-prompt.md)
and [automatic Word recap test](./hosted-word-recap-prompt.md) pass.

## Open checks from the earlier rendering report

The hosted report lists five unverified criteria:

1. Exact end-to-end retrieval-to-verification time.
2. Actual CairoSVG glyph font identities. Fontconfig predictions are not
   backend observations.
3. Actual native Excalidraw editor import, including import of embedded PNG
   scenes. Extracting scene bytes does not verify editor behavior.
4. Independent network and filesystem syscall tracing. CLI evidence establishes
   the tested rejections, not an independent trace.
5. Exhaustive replay of all prior vector cases, including every elbow and
   arrowhead case. The hosted suite ran targeted regressions.

Embedded-image Word recap integration is a separate, now-passed gate,
`SVG-A6`, not a sixth unverified criterion in the rendering report. See the
[implementation tracker](./implementation-tracker.md#embedded-image-word-gate).

## Earlier accepted baseline

Agent Toolkit 1.3.55 / Excalidraw SVG 1.2.0 passed hosted automatic renderer
selection and a basic framed Word recap. The DOCX contained two unchanged
3× opaque PNGs, with captions and alternative text. Their effective resolution
was about 377 and 400 pixels per inch (ppi). The hosted review and a separate
ChatGPT rerender inspected all three pages.

That recap did not exercise native embedded image elements. The original
recap archive digest was
`306f7180f364199b9e737b2a80504fe7846fc7ba380a237283164c8fb8bbc0ed`.

The separate [1.2.0 hosted baseline report](../../skills/tests/fixtures/excalidraw-svg-hosted-1.2.0/ACCEPTANCE_REPORT.md)
closed the alpha and frame gates. It records 44 successful exports, eight
expected rejections, and 522 measured assertions across those suites.

**Publication warning:** Visual clipping and cropping do not constitute
redaction. A selected-frame PNG with scene metadata can disclose the full
scene and unrelated assets. A standalone SVG can contain the complete
original raster behind a clip.
