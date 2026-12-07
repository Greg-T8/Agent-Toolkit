# Excalidraw SVG Regression Evidence Inventory

The December 7, 2026 evidence supports scoped hosted acceptance for Agent
Toolkit 1.3.60 / Excalidraw SVG 1.4.0. It does not certify the full release
across backends. See the [acceptance record](./acceptance-record.md) for the
verdict and open gates.

## Hosted evidence

| Evidence | Provenance | Verification boundary |
| --- | --- | --- |
| [Word recap acceptance ZIP](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.4.0.zip) | Byte-for-byte copy of the supplied `2026-12-07-Crop-and-Flip-Acceptance-Bundle.zip` | 1,245,606 bytes; SHA-256 `0d85e657fbc696dfeb812e9d4752216f0d1bf6e1494c3ea664a4c94792280bb5`. All 44 ZIP entries and the nested DOCX passed CRC checks. Both Word media parts matched the PNGs byte for byte. |
| Prior crop and flip matrix | The hosted Word run recovered the original generated matrix bundle from the ChatGPT Library. The supplied Word ZIP preserves its report, execution records, pixel measurements, original assets, and editable scenes. | The standalone matrix ZIP was not available for this repository review. Its container SHA-256 is unverified. The included records establish historical results, not a fresh renderer replay. |
| [Earlier Word recap ZIP](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.3.2.zip) | Historical Agent Toolkit 1.3.59 / Excalidraw SVG 1.3.2 publication evidence | SHA-256 `d9a089172979a46c5099c473421e2cde413da6026f6f7d08310fbf7f840fe119`. This is not the prior 1.4.0 matrix archive. |

Use these archive entries to distinguish the two runs:

| Run | Entries | Coverage |
| --- | --- | --- |
| Prior two-backend matrix | `evidence/ACCEPTANCE-REPORT.md`, `evidence/execution.json`, `evidence/pixel-measurements.json`, and `evidence/negative-results.json` | Exports, sampled pixels, validation rejections, and exact scene recovery. |
| Chromium Word publication | `VERIFICATION-REPORT.md`, `logs/publication-checks.json`, `logs/docx-embedding.json`, and `evidence/word-layout-inspection.pdf` | Publication measurements, scene and asset integrity, exact embedding, and seven-page layout inspection. |
| Script delivery and editorial checks | `evidence/prior-delivery.json`, `scripts/release-manifest.json`, `logs/execution.json`, and `logs/editorial-final.log` | Compiler cold staging and Library reuse, script identity, execution, and the final Markdown verdict. |

Repository readback matched the embedded inventories for four original
assets, five prior editable scenes, and six publication files. It also
matched all five inline SVG image payloads to the original assets. This
readback did not rerun the hosted matrix or the Word workflow.

## Package and Git provenance

The local candidate `agent-toolkit-1.3.60.plugin.zip` has SHA-256
`bd97b1fa71b38966a4c6ce85b7f37d7d0d2bd10238dc7535360ac8449356f473`.
All 135 package inventory hashes matched.
The verified Word archive compiler, renderer manifest, and editorial checker
match their corresponding package entries byte for byte. This local
comparison does not provide a published checker release SHA-256 or change
the hosted source-transfer verdict.

The candidate package's `bundle-manifest.json` records build checkout
`a9bd8b79c323e5cddd350fbc6e6754f2390e4d36` and marks Excalidraw SVG dirty.
That commit alone does not contain the accepted renderer. The matching
candidate source checkpoint is `e30e7ee5ce4971517cf484e9449b56ee9ad158e7`.
The later checkpoint `ac45dfb3e4c1d43d7b002735574a10150105919b` has the
same Git tree, `b93a1faae45daa9a07f91797a0484ce402f85ff8`. Both contain
the exact packaged compiler, release manifest, and four crop and flip
reference files. Neither is proof of a clean, fully reproducible package
build from Git alone.

Recommend the annotated tag `agent-toolkit-1.3.60-word-known-good` on
`e30e7ee5ce4971517cf484e9449b56ee9ad158e7`. The annotation should identify
the candidate ZIP digest, the dirty build origin, and the scoped hosted
Chromium Word verdict. Do not treat it as a full cross-backend release tag.
No tag was created or published.
