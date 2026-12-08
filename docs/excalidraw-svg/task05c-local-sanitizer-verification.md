# Task 05C: Local sanitizer safety verification

All 12 local gates passed for Agent Toolkit `1.3.64` / Excalidraw SVG `1.5.0`.
Recommend scoped acceptance of opt-in flattened PNG export for the exact
authenticated compiler, combining this run with the hosted 05A and 05B
results supplied for this task. No production code, release artifact, or
recap default changed. This report does not authorize promotion.

## Candidate identity

The existing Task 05 worktree, `agents/excalidraw-svg-flattened-png` at
`b00300825b115d300361e7455477ead984ee2594`, had the exact candidate and the
dirty status recorded by [Task 05](flattened-png-verification.md). It was
reused without changing its checkpoint, editing its candidate files, or
replacing its package. The checkpoint alone does not identify the candidate.

The compiler and trust hashes matched the supplied 05B pins before any
compiler import or execution. The local ZIP also matched the prior Task 05
release record. The full hosted ZIP identity remains unverified.

| Resource | Bytes | SHA-256 |
| --- | ---: | --- |
| Local candidate ZIP and prior rebuild ZIP | 21,360,929 | `303c6825b75b82a4b5105c853aa782109c6f3a6deaca8ed5b538b5736c783756` |
| Source and packaged `render_scene.py` | 80,103 | `f4ceb052364f3e13239b1a8856b85ce262abc9f378f7dad7aedfa944f717eb50` |
| Source compiler manifest | 1,265 | `cc382ef4bae1da88866b02fe259f4e83db21fc8a91d9f7b1064100dd2ef209db` |
| Packaged compiler manifest | 8,805 | `0bcc501f12f9b123f856b2dfbb22f352d5be7a2e09da3c340119c6b9e21e754b` |
| Both packaged `release-trust.json` records and prior local readback | 1,046 | `749880be2d7be87b7941a091a1d83f976fd4d61bd10d0cd8bc40f7cfaa71ce5c` |

## Acceptance gates

| Gate | Status | New evidence |
| --- | --- | --- |
| Exact hosted compiler identity | PASS | Source and packaged bytes match the 05B compiler pin, and both consumer trust records match the 05B trust pin. |
| Hidden RGB transformation | PASS | Raw decoded input proved three nonzero RGB values at alpha zero. All three became `(0, 0, 0, 0)`. The already-black transparent sample stayed black. |
| Nonzero-alpha and dimensions preservation | PASS | All 10 samples in the 5 × 2 RGBA fixture matched the explicit reference, including alpha values 1, 127, 128, 254, and 255. Black and white composites matched byte for byte. |
| Positive controls | PASS | RGB input converted to opaque RGBA. Tagged and untagged output passed the checker and repeated byte for byte. An independent chunk oracle checked order, cyclic redundancy checks (CRCs), the exact `IEND` boundary, and a complete `IDAT` stream with no extra bytes. |
| Direct input validation negatives | PASS | The parser and input validator rejected 19 distinct framing, sample-format, ordering, singleton, and compressed-data faults with the expected diagnostics. |
| Direct output validation negatives | PASS | Ten decodable fixtures reached the checker. It rejected five prohibited ancillary chunks and five dimension, sample, or color-intent mismatches. The metadata variants preserved the positive control's image data. |
| Existing regular-file preservation | PASS | Under each of the three injected faults, the valid 70-byte destination retained its exact bytes and SHA-256. |
| No final output when absent | PASS | All three injected faults left the destination absent when it started absent. |
| Temporary-file cleanup | PASS | All six exception paths left only the original source and, where present, the original destination. Source bytes matched before and after. |
| Successful replacement | PASS | The system replacement call ran once. The replacement passed the checker and matched all expected pixels. |
| Regression suites | PASS | The renderer command passed 61 tests and hit one sandbox fixture error. The failed fixture passed on a native rerun. Candidate delivery passed three tests; prior delivery passed 18; the editorial checker passed 39. |
| Unchanged production and release identities | PASS | Before and after snapshots matched for 157 pre-existing files and all 192 candidate ZIP members. |

## What the direct tests prove

The prior local report records CLI-level injection, metadata rejection, and
failure-path results. The hosted runs established rendering and delivery
behavior but did not authorize calls to internal functions. This run reused
the repository's local harness and added
[direct safety tests](../../skills/tests/test_flattened_png_safety.py). It
did not add a hosted endpoint or repeat the hosted matrix. The local
renderer regression reran the existing Chromium and CairoSVG cases against
the pinned `1.3.63` baseline.

The direct fixtures use handwritten pixels and an independent fixture
encoder. A separate Pillow decode compared every raw sample against a
handwritten reference. The RGB-only control exercised the path with no
zero-alpha pixels. The resulting pixel changes show the transformation
branch was reached. No coverage percentage is claimed.

The identical valid `bKGD` fixture passed backend input validation and
failed publication output validation. The checker compares the staged
file with trusted, expected RGBA samples supplied by the publisher. It
rejected hidden RGB against that sanitized reference. This does not make
the checker a standalone redaction tool with an arbitrary reference.

| Injection boundary | Observed result in both destination states |
| --- | --- |
| Pillow `Image.Image.save` | Wrote and flushed the eight-byte PNG signature to the staged file, then propagated the injected `OSError`. Validation and replacement did not run. |
| Staged readback | Wrote a complete, structurally valid PNG with nonzero hidden RGB. The unmodified `check_flattened_png` raised `ValueError` for different pixels. Replacement did not run. |
| `os.replace` | The staged file passed the unmodified checker. The injected `OSError` propagated when replacement was called. |

## Regression and evidence records

The [machine-readable register](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/register.json)
includes all 41 direct observations across five test methods. It records
fixture identities, expected and actual results, diagnostics, and injection
events. See the [exact runner commands](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/runner-commands.txt),
[synthetic fixtures](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/fixtures-reviewed/),
[focused runner log](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/focused-reviewed.log),
and [before](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/identity-before.json) and
[after](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/identity-after.json) identity snapshots.

The [renderer run](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/renderer-regression.log)
exited `1` because Windows denied `os.link` before the compiler ran.
The [sandbox retry](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/hardlink-sandbox.log)
confirmed the same error. The [native retry](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/hardlink-native.log)
ran the unchanged hard-link test and exited `0`. This is split-run coverage,
not a claim that the full renderer command exited `0`.

The earlier focused logs remain intact. The historical `1.3.61` comparison against the unavailable
`1.3.60` ZIP was not rerun and is not a condition of this decision.

## Scope of the recommendation

Accept the opt-in flattened PNG path for the authenticated compiler only.
The evidence covers ordinary exceptions on the tested filesystem. It does
not establish complete redaction, crash or power-loss durability, universal
filesystem atomicity, native editor fidelity, safety of separately exported
SVG or Excalidraw sources, or full hosted ZIP provenance. Keep recap
integration and release promotion separate.
