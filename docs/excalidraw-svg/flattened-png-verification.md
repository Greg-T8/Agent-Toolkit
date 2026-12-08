# Flattened PNG local verification

Agent Toolkit 1.3.64 / Excalidraw SVG 1.5.0 is a local candidate. Use
`--flatten-png --png OUTPUT` to create a publication derivative. It
doesn't change the scene, existing PNG defaults, SVG output, or recap.
It doesn't redact visible or partially transparent content or detect
steganography.

## Baseline and isolation

The starting worktree had 13 tracked or untracked changes on
`agents/manifest-delivery-optimization` at the committed 1.3.62 pilot,
`3b117d6f670eb46d2e26c8c58a0233a8f8fa0366`. The local host checkpoint
`b00300825b115d300361e7455477ead984ee2594` matches the three 04J closeout
documents, the four exact overlay inputs, and the final local 1.3.63
compiler, checker, and verifier. Both packaged trust records, both
helpers and loaders, and the two manifest identities match the 04J
measurements. The 1.3.63 ZIP is 21,354,365 bytes with SHA-256
`6c7cba1add5243c61115f66e69ef4fabd1a3442db1e665a29bd139d622654f77`.

A new standalone Git worktree and branch `agents/excalidraw-svg-flattened-png`
were created from an exact Git bundle of that checkpoint, under the
assigned workspace's ignored output directory. No live edits were
copied from the dirty tree, and no commit or tag was created. The
candidate is built from a dirty implementation tree, not identified
uniquely by its checkpoint. The [release record](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/release-record.json)
pins the worktree state, overlay inputs, and per-member identities.
None of these checks proves which 1.3.63 ZIP was imported in ChatGPT.
The [1.3.60 Word acceptance](./acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360)
remains separate, and its historical evidence ZIP rehashed exactly.

## PNG contract and observed structure

Before this change, the CLI writes the selected backend's raster bytes
as produced. `--embed-scene` adds a `tEXt` chunk immediately after
`IHDR` using the key `application/vnd.excalidraw+json`. Its JSON
envelope contains the entire original scene. The compiler compresses it
with zlib and stores it as a Latin-1 byte string. That includes source
metadata and inline Base64 PNG and JPEG streams for cropped, clipped,
occluded, and off-frame assets, whether or not they were rendered. The
compiler had no flattening policy. The earlier
[publication proposal](./image-crop-and-flip.md#publication-safe-export)
was design guidance, not a CLI contract.

| Path | Chromium chunks observed | CairoSVG chunks observed |
| --- | --- | --- |
| Unflagged `--png` | `IHDR`, `IDAT` (one or more), `IEND` | `IHDR`, `bKGD`, `IDAT` (one or more), `IEND` |
| `--png --embed-scene` | `IHDR`, `tEXt`, `IDAT`, `IEND` | `IHDR`, `tEXt`, `bKGD`, `IDAT`, `IEND` |
| `--png --flatten-png` | `IHDR`, `IDAT`, `IEND` | `IHDR`, `IDAT`, `IEND` |
| Injected tagged raster, flattened | A single standard `sRGB` intent between `IHDR` and `IDAT` is preserved | Same post-rasterization path |

The flattened path checks boundaries, order, CRCs, dimensions, sample
format, filter bytes, and exact zlib stream completion. It accepts
noninterlaced 8-bit RGB or RGBA from the selected rasterizer. It
preserves a valid one-byte standard `sRGB` rendering intent. It keeps
untagged output untagged and rejects unexpected color information such as
`iCCP` or `gAMA` rather than guessing a conversion. It drops Cairo's
`bKGD` suggested matte, not the actual canvas color or alpha samples.
Viewers that consult a suggested matte may pick a different default
backdrop. The same explicit backdrop composites identically.

Pillow encodes a fresh 8-bit RGBA image without inherited metadata. The
compiler clears RGB only where alpha is zero. It reads back the staged
file and validates the strict output structure, color intent, and
decoded pixels before an atomic same-directory replacement. In a tested
failure, an existing PNG remains unchanged, and a missing destination
stays missing. No unsanitized output is written as a fallback.
`--embed-scene` and `--flatten-png` conflict. Flattening requires
`--png`, and a separate `--svg` can still disclose original
image streams. No other artifact in a multi-file export is sanitized.

## Local rendering and failure evidence

The [fixture and verification code](../../skills/tests/test_excalidraw_svg_flatten.py)
generates an asymmetric PNG crop, a rotated and frame-clipped JPEG, an
occluded PNG, and an off-frame PNG. It puts one sentinel in the scene
and a unique metadata marker in each original asset. It retains original
scene and asset bytes beside each backend's [Chromium measurements](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/chromium/measurements.json)
and [CairoSVG measurements](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/cairosvg/measurements.json).

| Dimension | Tested cases |
| --- | --- |
| Backends and dimensions | Chromium and CairoSVG, each at 120 × 80 (1×) and 360 × 240 (3×) |
| Canvas | Scene white, opaque custom `#39516a`, transparent, and translucent `#39516a80` |
| Same options per case | Current unflagged PNG, current editable PNG, current flattened PNG, repeat flattened PNG, and pinned 1.3.63 editable PNG |
| Independent measurements | PNG CRC and tail, source extraction, original PNG and JPEG markers, dimensions, alpha range, RGBA hash, fixed probes, and composites on two contrasting backdrops |

Representative outputs: [Chromium 3× transparent flattened](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/chromium/3x-transparent/flat.png)
and [CairoSVG 3× translucent flattened](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/cairosvg/3x-translucent/flat.png).
The corresponding controls are [Chromium editable](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/chromium/3x-transparent/editable.png)
and [CairoSVG editable](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/cairosvg/3x-translucent/editable.png).
The [artifact readback](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/artifact-readback.json)
independently checked all 80 recorded PNGs against their hashes.
The PNG controls and separate SVGs have synthetic source data. Don't use
their behavior as a model for publishing confidential originals.

The error tests exercised the live CLI publication path with injected
backend bytes, a simulated encoder/write failure, bad staged file CRC,
a disallowed staged chunk, a staged pixel mismatch, and a replacement
failure. Other cases include incompatible options, missing directories,
directory targets, hard-linked SVG destinations, trailing bytes,
duplicate structural chunks, malformed zlib, unsafe scanlines, a
compressed text chunk, a scene chunk, and unknown ancillary payloads.
Malformed inputs were rejected, not repaired. The explicit hidden-RGB
test changed the decoded pixel hash and preserved composites and every
nonzero-alpha sample. A valid injected standard `sRGB` intent survived.
The [injected sample readback](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/injected-zero-alpha/verification.json)
records the three expected samples, actual output, and exact hashes.

Flattening is not a backend fix. CairoSVG's known glyph fallback, 1×
frame-label spacing, and descender issues remain open. This selected-frame
fixture has no text, so it doesn't measure those issues.

Both backends show narrow cyan and magenta edge samples from the fixture's
adjacent source pixels in the archived controls. Flattening leaves those
visible samples in place.

## Release and delivery verification

Build only the local overlay with the verified 1.3.63 ZIP and
[publication overlay builder](../../skills/pilots/shared-script-delivery/build_flattened_candidate.py).
The ordinary bundle wrapper alone doesn't produce the shared-delivery
candidate. Candidate version metadata in this branch is 1.3.64 / 1.5.0.
The separate 1.3.60 baseline and its production acceptance aren't changed.

| Resource | Bytes | SHA-256 |
| --- | ---: | --- |
| Candidate and separate rebuild ZIP, each 192 entries | 21,360,929 | `303c6825b75b82a4b5105c853aa782109c6f3a6deaca8ed5b538b5736c783756` |
| Compiler | 80,103 | `f4ceb052364f3e13239b1a8856b85ce262abc9f378f7dad7aedfa944f717eb50` |
| Compiler manifest | 8,805 | `0bcc501f12f9b123f856b2dfbb22f352d5be7a2e09da3c340119c6b9e21e754b` |
| Editorial checker, unchanged | 34,604 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |
| Editorial manifest | 4,105 | `728985350b8cf8883a1fa58f022b605973e985872ee49eb7c21f385edcd04e5f` |
| Shared verifier, unchanged | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |
| Full exporter, unchanged | 2,495 | `29bf10fb189007c8d41f5e25a71a121dfe38a848d875222db8ba81db55bb212a` |
| Release helper | 15,160 | `8ef60c3ed8624087c9560b018127c46224ca65ed5fdd608d27b34f7f097a2c4e` |
| Independent trust record | 1,046 | `749880be2d7be87b7941a091a1d83f976fd4d61bd10d0cd8bc40f7cfaa71ce5c` |
| Installed loader block | 5,368 | `6da5c9f27dc8af10005f90900977cbaaca7c9123156127a82f35904583fdffd8` |

The [candidate ZIP](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-candidate-final/agent-toolkit-1.3.64.plugin.zip)
and [rebuild ZIP](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-rebuild-final/agent-toolkit-1.3.64.plugin.zip)
matched byte for byte. All 185 inventory entries and all ZIP CRCs matched,
including 26 indexed compiler blocks. The full [member record](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/release-record.json)
lists 150 entries unchanged from 1.3.63. The old delivery tooling and
archives weren't edited. The release overlay changes only the renderer
skill and blocks, version records, and the two consumers' release-bound
delivery resources. In the packaged helper, the sole change is the
compiler's skill version. In the loader, only the release and trust pin
change. Both copies agree. The checker executable, verifier, and every
Full, Lite, and recap entry match the 1.3.63 bytes. The editorial manifest
changes only its Agent Toolkit version. The delivery guide now documents
which prior bytes remain reusable.

The [candidate delivery tests](../../skills/tests/test_flattened_png_delivery.py)
used the exact installed loader, authenticated helper, and unchanged
verifier. The real checker and compiler ran. A 1.3.63 cache couldn't
supply the 1.5.0 compiler. The checker and verifier from that cache
passed current identity checks before reuse. A corrupt current
compiler and corrupt current block didn't run. Exact installed
blocks recovered the compiler, and a new six-member cache enabled a
fresh private-root launch. Both backends independently passed packaged
execution and warm PNG reuse. These are local file-backed Library
simulations, not ChatGPT Library behavior.

## Reproduce

Run from the Task 05 worktree. Set `FLATTEN_BASELINE` to the absolute
path of the pinned local 1.3.63 ZIP, `FLATTEN_CANDIDATE` to the built
candidate, and `FLATTEN_EVIDENCE` to a dedicated output directory.
Set `EXCALIDRAW_SVG_TEST_BROWSER` to the installed Chromium executable
and `EXCALIDRAW_SVG_TEST_FULL=1` for the existing Full reference
comparison. The local environment used Python 3.14.6, Pillow 12.3.0,
Playwright 1.65.2, Chromium 159.0.8154.6, and CairoSVG 2.7.1.
`PYTHONPATH` included the assigned workspace's
`.venv/crop-flip-verification/windows-cairo-site` and the installed
Azure CLI `Lib/site-packages`, both as absolute paths. `PATH` began
with `C:/Program Files/TechSmith/Snagit` for native Cairo.

```powershell
# Refresh the standalone compiler digest and build into two new directories.
python -B skills/pilots/shared-script-delivery/build_flattened_candidate.py source-manifest
python -B skills/pilots/shared-script-delivery/build_flattened_candidate.py bundle $env:FLATTEN_BASELINE skills/_bundles/replay-a/agent-toolkit-1.3.64.plugin.zip
python -B skills/pilots/shared-script-delivery/build_flattened_candidate.py bundle $env:FLATTEN_BASELINE skills/_bundles/replay-b/agent-toolkit-1.3.64.plugin.zip

# Reproduce the renderer, candidate delivery, and unchanged checker regressions.
python -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v
python -B -m unittest discover -s skills/tests -p 'test_flattened_png_delivery.py' -v
python -B skills/personal/writing/editorial-style/scripts/test_editorial_check.py
```

[Historical delivery log](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-evidence-final/historical-delivery.log):
1.3.63 ran 10 tests and 1.3.62 ran eight. Both passed. The 1.3.61
suite ran nine, with eight passes. Its old package comparison raised
`FileNotFoundError` because the exact 1.3.60 plugin ZIP wasn't available.
The separate 1.3.60 Word *evidence* ZIP is available and is not a
substitute.

The [renderer log](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/renderer-regression.log)
records 61 passes and one fixture error. Windows denied creating a
hard link inside the sandbox before the compiler ran. The focused
`python -B -m unittest discover -s skills/tests -p test_excalidraw_svg_flatten.py -k hardlink -v`
rerun outside the sandbox passed, with no code change. Early development
runs also caught test-harness mistakes and a version mismatch during
manifest regeneration. The final recorded outcomes are below. The
[packaged delivery log](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-verified/final-package-delivery.log)
and backend case folders retain invocations and output hashes.

| Gate | Result | Evidence |
| --- | --- | --- |
| Rendering, compatibility, and independent PNG verification | Pass | 16 configurations, 80 invocations with exit 0, exact baseline editable PNGs, exact flattened repeats, and exact same-backdrop composites. |
| Source preservation and fail-closed publication | Pass | Source and asset hashes unchanged. Invalid inputs and simulated errors left no new PNG and preserved existing destinations. Hard-link guard passed on the focused native rerun. |
| Renderer and checker regressions | Pass | 61 renderer tests passed in the full command, plus one focused Windows hard-link pass. The full command exited 1 for the fixture permission error. The focused test and 39-case checker suite each exited 0. |
| Candidate delivery and reproducibility | Pass | Three packaged delivery tests exited 0. Both builds exited 0 and their ZIP bytes and member inventories matched. |
| Historical delivery | Pass with an evidence gap | 1.3.62 and 1.3.63 passed 18 tests. Eight runnable 1.3.61 tests passed. The historical 1.3.61 comparison against the unavailable 1.3.60 package remains unverified. |
| Hosted acceptance and production promotion | Unverified | No hosted run, exact hosted 1.3.63 ZIP identification, native editor import, or recap integration was attempted. |

## Decision

Run the [attachment-free hosted acceptance prompt](./hosted-flattened-png-prompt.md)
against the exact candidate. Assess migration and ordinary rendering
separately. Keep recap integration, native-editor import, and production
promotion as separate decisions.
