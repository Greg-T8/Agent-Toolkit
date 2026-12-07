# Excalidraw SVG Hosted Acceptance Record

Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0 is the known-good hosted
Chromium-based Word publication baseline. The targeted crop and flip matrix
passed on Chromium and CairoSVG. Complete cross-backend release acceptance
remains open. The earlier 1.3.0 results remain the baseline for the full
embedded-image matrix.

## Shared distribution diagnostics, Agent Toolkit 1.3.61 and 1.3.62

Task 04B recovered the 1.3.61 compiler, checker, and verifier in one
fresh conversation through authorized Library materialization. It staged
12,283 bytes of full manifests from current installed resources and
executed both consumers. This confirms one authorized Library recovery,
not repeatability. The original Task 04A and Task 04B archives were not
available for direct replay during final local verification.

The [Task 04C local candidate](./manifest-delivery-optimization.md) adds
an installed compact record that authenticates full manifests recovered
from Library. It preserves the consumers, verifier, and source block
index. The [next hosted diagnostic](./hosted-manifest-delivery-diagnostic.md)
separates first cache creation from a fresh compatible-cache run. Neither
that mechanism nor its hosted timing targets are accepted yet.

## Scoped hosted acceptance, Agent Toolkit 1.3.60

The December 7, 2026 hosted runs establish separate renderer, Word
publication, and editorial results. See the [regression evidence inventory](./regression-evidence.md)
for archive hashes, verification scope, and source provenance.

| Gate | Disposition | Evidence |
| --- | --- | --- |
| Targeted crop and flip matrix | Accepted on Chromium and CairoSVG | 54/54 exports (27 per backend), 994/994 sampled pixel comparisons, 23/23 expected rejections, and 54/54 byte-exact editable scene recoveries. |
| Automatic Word publication | Accepted on Chromium | Automatic selection of Excalidraw SVG 1.4.0, Chromium, and the accessible frame profile. Seven-page recap with two byte-identical PNG embeddings, fully opaque backgrounds, and 18/18 additional publication pixel measurements. |
| Publication scene and assets | Accepted within the tested scope | Four original assets preserved. The architecture scene contains three actual Excalidraw frames, 20 member elements, five embedded image elements, and four native crop records. |
| Accessible frame contrast | Accepted against white | 4.76:1 border and 7.58:1 label. No contrast claim for arbitrary adjacent artwork. |
| Editorial checker | Accepted for final Markdown prose | Zero enforced issues, zero advisory findings, and exit code 0. |

Independent ChatGPT verification confirmed archive integrity, compiler
identity, original image asset hashes, and inline SVG image payloads.
It also confirmed all 18 publication pixel measurements, PNG opacity,
and exact Word image embedding. The Word publication run did not rerun
CairoSVG. Exact scene recovery does not establish native editor import.

### Compiler delivery

The Word run recovered the previously verified compiler from a generated
artifact bundle in the ChatGPT Library. The compiler matched the installed
manifest: 72,872 bytes and SHA-256
`dc6326982e0b85ce597e0cd3a3ad17db9bcd1f4ef90957dff99cbc7bae26a81c`.
The run made zero additional compiler transcription attempts. Archive
extraction and integrity verification took 5.3 milliseconds. This interval
does not include complete Library retrieval or measure end-to-end cold
start.

The prior cold staging interval was 288.752 seconds from first write
to verification. The prior run succeeded on the third attempt.

Evaluate Library-based verified reuse in the
[shared script delivery pilot](./compiler-delivery.md). Reuse across fresh
conversations is not established.

### Editorial checker delivery

The installed checker was manually staged in 84.775 seconds from first
write to integrity verification. The staged script measured 34,604 bytes,
with Adler-32 `1603433420` and SHA-256
`607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd`.

The byte count and Adler-32 verified source transfer. No published checker
release SHA-256 was available to the hosted run for independent comparison.
The recorded SHA-256 identifies the staged bytes, not a release-manifest
verification. Checker release provenance remains a delivery requirement.

### Open acceptance gates

The successful Word workflow does not close these gates:

- Complete cross-backend release acceptance.
- CairoSVG Unicode glyph fallback and 1× Latin frame-label whitespace.
- Remaining aggregate resource-limit boundaries.
- Crosshatch regression.
- Hosted native Excalidraw editor import.
- Cold script staging performance and first-attempt staging reliability.
- Verified script reuse across fresh conversations.

## Hosted Chromium Word publication, Agent Toolkit 1.3.59

The [67-file Word evidence archive](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.3.2.zip)
contains the DOCX, editable scenes, original PNG and JPEG assets, renderer
outputs, seven rendered Word pages, execution logs, and both reports.
The archive SHA-256 is
`d9a089172979a46c5099c473421e2cde413da6026f6f7d08310fbf7f840fe119`.
The archive preserves evidence after execution; it was not a renderer input.

| Check | Hosted result |
| --- | --- |
| Automatic selection | Excalidraw SVG 1.3.2, Chromium, and the accessible frame profile |
| Execution and integrity | Eight successful compiler invocations. The warm copy matched the installed manifest at 65,905 bytes and SHA-256 `410ae785fddee6477810cf8ffeb7a284cfa54ab0845375e36cd930ad0faeac58`. Zero additional staging attempts. |
| Diagrams and Word embedding | Two fully opaque PNGs: 2,208 × 789 px and 2,352 × 1,106 px. Effective resolution: 339.69 and 361.85 ppi at 6.5 in. Word embeds both PNGs byte for byte. |
| Scene and original assets | Three actual frames and four embedded image elements. The two original PNG and JPEG asset files retained their bytes in the scene and SVG. |
| Frame styling | 4.76:1 boundary contrast and 7.58:1 label contrast on white. These ratios apply to the canvas, not every adjacent color. |
| Viewport | At most 2.67 additional scene units beyond the requested padding. No visible ink from the padded references fell outside the tight viewports. |
| Final pages | The hosted run visually inspected all seven final Word pages. |
| Automated editorial checker | Unverified. The script resource was readable as text but not staged to the execution filesystem. No checker run or exit code was recorded. Manual review does not close this criterion. |

Independent ChatGPT verification confirmed archive integrity, the compiler
digest and byte count, frame styling, original asset integrity, PNG opacity,
exact Word embedding, and canvas margins. A local recheck confirmed all 67
ZIP entries and the nested DOCX CRCs, the compiler and fixture digests, SVG
asset references, the two Word image parts, opacity, canvas contrast, and
the tight-versus-padded viewport measurements. It also reviewed the seven
supplied page images as a contact sheet. This was not a rerun of Word or
the hosted workflow.

The preceding focused bounds report in the same archive is a separate
gate: 35 passed, two failed, and six unverified. Chromium passed the
controlled Latin whitespace check at 1× and 3×. CairoSVG passed at 3×
(1.33 scene units right margin), but at 1× it measured 10 scene units
against an 8-unit limit. CairoSVG also drew boxes for six wide Unicode
characters.

The descender stress case exposed spacing against the border, not
clipping at the canvas edge. Track those issues independently of the
Chromium publication baseline.

## Embedded-image release and evidence, Agent Toolkit 1.3.57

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

Agent Toolkit 1.3.59 supersedes this result for
[Chromium Word publication](#hosted-chromium-word-publication-agent-toolkit-1359).
It does not close the cross-backend [focused frame bounds test](./hosted-frame-label-bounds-prompt.md).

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
