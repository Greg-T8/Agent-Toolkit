# Hosted acceptance report — Excalidraw SVG 1.2.0

## Verdicts

- **Alpha regression: PASSED** (16/16 required cases; 2 additional short-alpha background cases; 2 padding regression cases).
- **Frame clipping: PASSED** (24/24 positive exports; 8/8 negative rejection tests).
- **All measured assertions: PASSED** (522 individual checks across 52 invocations; 44 positive exports and 8 expected rejections).
- Actual Excalidraw editor import: **UNVERIFIED**. Native editor fidelity is not asserted.
- Actual CairoSVG glyph font selection: **UNVERIFIED**. Fontconfig predictions and visual inspection are available.

## Release integrity and staging

Source: `skills://plugins/agent-toolkit/excalidraw-svg/scripts/render_scene.py` and adjacent `release-manifest.json`, retrieved from the installed skill resource. The compiler source was staged as text in three contiguous chunks, not regenerated or replaced. The manifest was staged with the CRLF line endings returned by the resource. The compiler resource has 848 LF line endings, no CRLF. The first staging attempt had 42,894 bytes but SHA-256 `8b56e8cc1c2d9bb24ebb76a4cfd716ba50777182b711b803988c25bdb93c00d1` (failed). Freshly retrieved source block fingerprints isolated one transcription difference: placement of the line break between width, height and fill attributes of the canvas rectangle (lines 326–327). No compiler semantics were changed. The second staging attempt matched the manifest exactly: 42,894 bytes, SHA-256 `e3e95d37725333fbe29ececc349042c47bb22afe10c4b7d1487534d28de93dc9`, Agent Toolkit 1.3.55, skill 1.2.0. No failed-integrity compiler was executed. The harness independently verified the hash and versions before invoking the compiler; the compiler also verified the release at startup on every command. The manifest is integrity metadata, not a publisher signature.

## Alpha regression

| Criterion | Status | Evidence |
|---|---|---|
| 16 required background/backend/scale combinations | Passed | Chromium and CairoSVG, 1× and 3×, white, custom #fef3c7, transparent, #dbeafe80 |
| Fractional geometry | Passed | Original scene has fractional coordinates and dimensions; SVG/PNG dimensions checked |
| Four- and eight-digit alpha notation | Passed | Short #f008 fill, #0f08 stroke, long #0000ff80 fill; extra #abc8 background in both backends |
| Alpha-bearing fills/strokes and group opacity | Passed | Expected sampled RGBA, SVG opacity attributes, 0.75 group opacity |
| Source-over composition | Passed | Independent source-over calculation at isolated red, blue, stroke and overlapping interiors; per-channel tolerance ±3 for quantization |
| Translucent background edge alpha | Passed | Exact 128 on every pixel of all four edges in all four required translucent cases |
| No pixels below background alpha | Passed | Exhaustive alpha-floor count of zero for every positive export |
| No double background paint | Passed | Exactly one SVG canvas rectangle when applicable; unpainted RGBA agrees with single background paint, edge alpha exact |
| Ordinary rectangle preserved | Passed | Opaque orange interior exact RGBA (245,158,11,255) |
| SVG color/opacity normalization | Passed | Canvas, short/long fills, stroke, patterns and group opacity independently checked |
| Patterned fills, rotated geometry and curved connectors | Passed | Hachure and cross-hatch definitions, pattern stroke alpha, quadratic SVG path, rendered visual inspection |
| Scene metadata integrity | Passed | PNG chunk CRCs validated; decompressed source matches original bytes exactly |

Alpha PNG dimensions: 512 × 314 at 1×; 1535 × 942 at 3×. Fractional SVG bounds mean the 3× width is not exactly three times the rounded 1× raster width; each is ceil(viewBox dimension × scale). The translucent unpainted RGBA reads (219,233,253,128), versus nominal (219,234,254,128), a one-channel-unit premultiplication/quantization difference. Alpha remains exactly 128. Short-alpha extra cases have edge alpha 136. No alpha test failed.

## Frame clipping

The scene has three actual `frame` elements at x=100,350,600 and y=100, each 200 × 140, with member and nonmember elements distinguished by diagnostic colors. Whole-scene output is tested at both scales and both backends. Selected f1 is tested on white, transparent and translucent backgrounds at both scales and both backends; f2/f3 are each tested on transparent backgrounds at both scales and both backends. Padding is 0 at 1× and 37 at 3× for selected exports; the exact same scene-unit viewBox is required regardless of padding. Whole-scene padding is 24. The selected output omits frame labels and outlines as well as unrelated elements; unused clip definitions may remain in the SVG. Selected metadata intentionally contains the entire original 19-element scene, not merely its visible cropped contents, consistent with the documented full-source metadata contract.

| Criterion | Status | Evidence |
|---|---|---|
| Three independent axis-aligned frames and membership | Passed | Three clip paths, 11 member groups; selected groups reference only target frame |
| Correct clip path geometry | Passed | userSpaceOnUse, frame x/y/w/h, rx=8 |
| Fully contained members | Passed | Interior sample tests and full-color masks |
| Overflowing members and rounded corners | Passed | Outside samples clear, corner cut/inside samples, color mask containment |
| Rotated members | Passed | Blue rotated member inside/outside probes and full-color mask |
| Nonmember overlap and crossing connectors | Passed | Nonmember magenta and black connector visible inside/outside in whole scene, absent in selected frame; cyan member connector clipped |
| Whole-scene export | Passed | 4 exports, expected visible members/nonmembers |
| Selected-frame crop and unrelated content exclusion | Passed | 20 exports; selected root contains only target member groups, exact crop 200 × 140 or 600 × 420 |
| Scale/padding behavior | Passed | exact viewBox at both scales despite distinct padding values |
| Opaque, transparent, translucent selected exports | Passed | Both backends, both scales, f1; exact sampled background and alpha floor |
| Selected-frame scene metadata | Passed | Original full-scene bytes, all 19 elements, valid CRC |
| Full-color pixel masks | Passed | Every opaque exact-color member pixel inside its own rounded frame within 1 scene-unit raster tolerance; target colors absent for unrelated frames |

Whole-scene PNG dimensions: 771 × 258 at 1×, 2313 × 773 at 3×. Selected frames: 200 × 140 and 600 × 420. Saturated colors deliberately distinguish test probes rather than serve as a production diagram palette.

## Negative tests

Each invalid input was invoked independently with both backends; all eight exited 1 before creating either SVG or PNG. These verify validation behavior, not backend-specific rendering of unsupported scenes.

| Configuration | Status | Exact error (common to both backends) |
|---|---|---|
| Nested frames | Passed | Render failed: element f2: nested frames are unsupported; use Full |
| Rotated frames | Passed | Render failed: element f1: rotated frames are unsupported; use Full |
| Nonexistent selection | Passed | Render failed: No visible frame has ID 'not-a-frame' |
| Invalid membership | Passed | Render failed: element corner-red: missing visible frame missing |

## Regression preservation and visual inspection

| Criterion | Status | Evidence |
|---|---|---|
| Tight canvas bounds | Passed | Zero-padding alpha scene nonzero-alpha bounding-box margins: 1,2,1,2 pixels on both backends |
| Configurable padding | Passed | 24 scene units each side; viewBox expands exactly 48 units in each dimension |
| Sans-serif and monospace roles | Passed | SVG font roles 6/3, distinct visible typography, Chromium CDP confirms glyph fonts |
| Curved connectors and patterned fills | Passed | Quadratic path and two pattern definitions, visually present |
| Original editable scene files | Passed | Original JSON preserved; metadata round trip byte-exact in all 44 PNGs |
| Standalone SVG generation | Passed | 44 SVGs parsed; 44 PNGs preserved unmodified |
| Native Excalidraw import | Unverified | Editor not experimentally opened; non-native approximation |
| CairoSVG actual glyph font identity | Unverified | Backend provides no glyph diagnostic; fontconfig predicts substitutions |

Chromium 144.0.7559.96 with Playwright 1.57.0 and CairoSVG 2.8.2 were used explicitly with no fallback. Nunito substituted by Noto Sans; Cascadia Code substituted by DejaVu Sans Mono. Chromium confirmed these actual glyph fonts via CDP. CairoSVG reported predictions only. No font files are bundled.

All 44 PNG exports were visually inspected via five labeled inspection-only contact sheets. The sheets composite transparency over white for viewing and resize only the inspection copies; the original PNGs were not modified. Alpha scenes show the expected overlap, stroke, opaque orange rectangle, both patterns, rotated elements, curved connector, and readable text. The zero-padding examples retain the complete drawing with little whitespace. Whole frames display their independent outlines, contained elements, visibly clipped red/blue/cyan/brown/magenta members and uncut external connectors; selected frames correctly omit unrelated content and crop overflowing members. Selected-frame images show the intended clipped right/bottom edges and rounded top-left corner. No unintended clipping or missing labels was observed. The saturated purple/green diagnostic fills reduce label contrast; this is an intentional test-fixture design choice, not evidence of a rendering defect. Contact sheets are visual inspection evidence, not independent alpha measurements; the original PNGs supply the exhaustive measurements.

## Reproducibility and evidence

- `compiler/`: exact verified compiler and release manifest.
- `scenes/`: original alpha and frame scenes, plus negative fixtures.
- `exports/`: 44 standalone SVGs and 44 PNGs, unchanged.
- `logs/integrity.json`: both staging attempts and correction.
- `logs/commands.txt`: exact commands and exit codes, run from the acceptance directory.
- `logs/executions.json`: machine-readable command records, output existence and elapsed time.
- `logs/*.stdout.txt`, `logs/*.stderr.txt`, `logs/runner.txt`: raw execution logs.
- `pixel_measurements.json`: per-case checks, expected and actual sampled RGBA, alpha floors and edge ranges, geometry, full-color masks, output SHA-256 hashes and PNG metadata checks.
- `inspection/`: five visual review contact sheets.
- `run_acceptance.py`, `measure.py`, `supplemental_measure.py`: test fixture creation, invocation and independent measurement harnesses, not replacement renderers.

No attachments, downloads, dependency installation, external infrastructure, MCP services, image generation, alternate renderer, silent backend switching or post-render modification of original output was used. The installed skill was retrieved via the supported skill resource reader; the supplied compiler was staged and verified before execution. All positive and negative tests were allowed to run independently. This acceptance is scoped to the exercised configurations and does not establish native Excalidraw editor fidelity or universal SVG equivalence.
