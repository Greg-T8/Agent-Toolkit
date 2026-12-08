# Agent Toolkit Shared Script Delivery Pilot

For the next hosted check, use the [1.3.63 independent loader diagnostic](./hosted-independent-loader-diagnostic.md).
The results below describe the original 1.3.61 pilot. See the
[acceptance record](./acceptance-record.md#shared-distribution-diagnostics-agent-toolkit-1361-and-1362)
for what Task 04B verified after this pilot was built.

Keep 1.3.60 as the accepted Chromium Word publication baseline.
Task 04B demonstrated one authorized recovery, not repeatability or a
performance gate.

## Candidate provenance

The [candidate ZIP](../../skills/_bundles/agent-toolkit-1.3.61.plugin.zip)
is a deterministic overlay built from the exact [accepted 1.3.60 ZIP](../../skills/_bundles/agent-toolkit-1.3.60.plugin.zip).
The baseline records build commit `a9bd8b79c323e5cddd350fbc6e6754f2390e4d36`
with several dirty skills. Both proposed checkpoints, `e30e7ee5` and
`ac45dfb3`, have the same tree and match the renderer checkpoint, not a
proof of the full package. Before branching from `f763645`, readback
matched all 135 baseline inventory hashes and exposed checkout-only
line-ending drift, including the checker and Full files.

The [pilot builder](../../skills/pilots/shared-script-delivery/build_candidate.py)
uses the accepted ZIP as the input, not a new build from that checkout.
It changes only the host version manifests, inventory, and delivery
resources for the two consumers. All other skill resources were compared
byte for byte.

The ordinary bundle configuration and packaging workflow
still target 1.3.60. The pilot changes neither skill's executable version.
The root inventory retains the base Git records and separately records the
base archive digest and the three overlay input hashes.

| Artifact | Byte count | SHA-256 |
| --- | ---: | --- |
| Agent Toolkit 1.3.61 pilot ZIP | 21,337,689 | `6ecc0c72f91a9e60ea7b32be33d0a8e0e122fc9ef8990dae0243904f526c62f7` |
| Agent Toolkit 1.3.60 accepted ZIP | 21,271,156 | `bd97b1fa71b38966a4c6ce85b7f37d7d0d2bd10238dc7535360ac8449356f473` |
| [1.4.0 Word acceptance ZIP](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.4.0.zip) | 1,245,606 | `0d85e657fbc696dfeb812e9d4752216f0d1bf6e1494c3ea664a4c94792280bb5` |
| `skills/excalidraw-svg/scripts/release-manifest.json` | 8,178 | `e7d2e14eee1541ca808728723e956ad7ff7bf9d761aa605b7e4dd18be605d61f` |
| `skills/editorial-style/scripts/release-manifest.json` | 4,105 | `aab68bdd5a87f9c530aaf95840375e06f6d7680f1a2479bb87b797f70058bde1` |
| `references/verify-and-run.py.txt` in either pilot skill | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |

## Manifest and block format

Read the manifest from the installed skill, independently of the cached
copy. Each manifest records `agent_toolkit_version`, `skill_version`, and
an exact executable identity. The compiler keeps its original
`compiler` object for startup compatibility. The checker has a matching
`checker` object. Both publish a common `delivery` object.

| Distributed path | Version | Source bytes | Blocks | SHA-256 |
| --- | --- | ---: | ---: | --- |
| `skills/excalidraw-svg/scripts/render_scene.py` | 1.4.0 | 72,872 | 24 | `dc6326982e0b85ce597e0cd3a3ad17db9bcd1f4ef90957dff99cbc7bae26a81c` |
| `skills/editorial-style/scripts/editorial_check.py` | 1.2.1 | 34,604 | 13 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |

The `delivery` object sets `schema` to 1 and `encoding` to
`utf-8-lf-final-lf`. It also contains `path`, whole-file `bytes` and
`sha256`, and ordered `blocks`. Each block contains a one-based
`ordinal`, zero-based byte
`offset`, `bytes`, `sha256`, inclusive one-based `first_line` and
`last_line`, and a skill-relative `resource` name. For the first block,
the resource is `scripts/delivery/block-001.txt`.

The builder groups 64
complete LF-terminated lines at a time, with a shorter final group.
Byte offsets count UTF-8 bytes, not characters.

Check each block, concatenate in ordinal order without separators, and
verify the final byte count and SHA-256. Never strip blank lines or try
to repair newline style by guessing. A digest checks byte integrity
against trusted installed metadata. It does not authenticate a publisher.

The distributed compiler and checker remain single executable files.
The extra block resources are uncompressed plain text before normal ZIP
packaging, not runtime modules or a compact-text transport.

## Delivery paths and evidence boundary

Check the private execution cache first, then a specific authorized
Library artifact if it can be materialized, then installed text.
The [installed protocol template](../../skills/pilots/shared-script-delivery/protocol.md)
and [shared verifier](../../skills/pilots/shared-script-delivery/verify_and_run.py)
implement the same path rules for both consumers. The bootstrap loader
hashes the verifier bytes before loading them. The verifier is an extra
10,709-byte transfer if the host cannot reuse it. Include that cost in
any end-to-end comparison.

Local ZIP entries are independently addressable. The hosted evidence
includes a complete compiler text read and one authorized Library
materialization and execution. It does not establish independent hosted
block reads or a repeatable handoff from Library to execution.

When only complete text is readable, aligned line ranges can identify
some failed blocks, but they cannot make the host fetch only those
blocks. If the line count changes and no addressed resources are
available, retry the complete source. If the host cannot transfer the
verifier or source, mark the path blocked rather than substitute another
delivery mechanism.

## Local validation

The candidate reopened with 184 entries, 12 skills, and 177 matching
inventory digests. Separate output directories yielded the same ZIP
digest. The [pilot tests](../../skills/tests/test_shared_script_delivery.py)
verify both manifests, every block, and the unchanged executable bytes
against the accepted ZIP.

The test run made 58 launcher calls. It recorded 19 consumer exits of 0,
one expected checker exit of 1, and 38 blocked attempts with no consumer
invocation. A verified compiler produced a parseable SVG with the expected
rectangle fill. The verified checker ran on both a clean draft and a
known violation.

The tests covered stale cache bytes, materialized Library fixtures
with matching and mismatched bytes, single and multiple corrupt blocks,
missing and reordered blocks, truncated source, CRLF, final-newline
discrepancies, incorrect manifests, and invalid verifier bytes. One
whole-file digest test deliberately let every block pass and still
blocked execution. Warm runs used neither a source nor a Library
input and left the cached script's modification time unchanged.

### Observed local timings

The [execution log](../../skills/_bundles/shared-script-pilot-results.jsonl)
contains exact argument vectors for the launcher and consumers, working
directories, exits, and the measured phase events. These are individual
fixture observations, not hosted samples. Fixture setup writes both the
complete resource and the block resources for test purposes.

| First clean staged case | ZIP lookup | ZIP reads | Fixture writes | Block checks | Final file read and hash | Consumer run | Fixture lookup to exit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Compiler | <0.01 ms | 2.17 ms | 27.35 ms | 11.67 ms | 0.91 ms | 324.81 ms | 795.95 ms |
| Checker | <0.01 ms | 1.41 ms | 15.64 ms | 6.14 ms | 1.45 ms | 123.33 ms | 398.31 ms |

Both clean cases passed on the first staging attempt. For the isolated
single-block retries, the local replacement was 2,437 bytes for the
compiler and 2,860 bytes for the checker. Replacement writes took
0.65 ms and 0.59 ms, respectively, followed by full verification. These
were local replacement bytes, not hosted retransmission.

Warm launcher
calls took 589.94 ms and 331.14 ms from launch to exit, with no script
restaging. Hosted resource transfer, Library retrieval, and transcription
were not measured by these tests.

### Commands and exit codes

The commands ran in the assigned worktree on native Windows. `$py`
was `C:/Users/gregt/AppData/Local/Python/pythoncore-3.14-64/python.exe`.
`$browser` was
`C:/Users/gregt/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe`.

The renderer suite used installed Playwright, Chromium, Pillow, CairoSVG
2.7.1, and Cairo 1.18.6. The suite used `EXCALIDRAW_SVG_TEST_BROWSER`
set to that browser path and `EXCALIDRAW_SVG_TEST_FULL=1`.
`PYTHONPATH` included the absolute paths to
`.venv/crop-flip-verification/windows-cairo-site` in the worktree and
`C:/Program Files/Microsoft SDKs/Azure/CLI2/Lib/site-packages`.
`PATH` started with `C:/Program Files/TechSmith/Snagit` for the Cairo DLL.
No dependencies were installed.

| Command | Exit | Result |
| --- | ---: | --- |
| `& $py skills/pilots/shared-script-delivery/build_candidate.py skills/_bundles/agent-toolkit-1.3.60.plugin.zip skills/_bundles/agent-toolkit-1.3.61.plugin.zip` | 0 | Candidate packaged and read back. |
| `& $py skills/pilots/shared-script-delivery/build_candidate.py skills/_bundles/agent-toolkit-1.3.60.plugin.zip skills/_bundles/pilot-rebuild/agent-toolkit-1.3.61.plugin.zip` | 0 | Same ZIP digest from a separate build. |
| `pwsh -NoProfile -NonInteractive -File ./skills/New-AgentToolkitBundle.ps1 -WhatIf` | 0 | Existing 1.3.60 packaging preview; no archive writes. |
| `& $py -m unittest discover -s skills/tests -p 'test_shared_script_delivery.py' -v` | 0 | Nine pilot tests passed. |
| `& $py -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v` | 0 | All 55 tests passed with no skips. Covered Chromium, CairoSVG, and the Full reference. |
| `& $py skills/personal/writing/editorial-style/scripts/test_editorial_check.py` | 0 | All 39 editorial regression cases passed. |
| `& $py skills/tests/test_excalidraw_svg_editor.py --node-modules .venv/ed/node_modules --browser $browser --scene skills/personal/design/excalidraw-svg/references/crop-flip/transform-matrix.excalidraw --png .venv/ed/crop-flip-editable.png` | 0 | Offline editor imported 13 editable images from both the scene and the PNG. |

The first pilot run hit the Windows path-length limit. The verifier now
creates temporary files higher in the same private cache, and local tests
use a shorter staging root. An intermediate test run also exposed the
Windows console encoding in checker output. The final fixture sets
`PYTHONIOENCODING=utf-8` for subprocess output only. Neither fix changed
the consumers.

The initial Chromium-only regression run skipped eight
CairoSVG cases before the existing native libraries were located.

## Original pilot benchmark plan

The original [hosted prompt](./hosted-script-delivery-prompt.md) and
[benchmark record](./script-delivery-measurements.md) remain historical.
Defer the five-session benchmark until the 1.3.63 independent loader passes
its focused hosted check. The original plan starts by confirming that
installed manifests and verifier text can reach the execution filesystem.
Independent block access and authorized Library materialization must each
be observed, not assumed.

Require verified first-pass staging in five fresh sessions, zero
unverified executions, and zero retranscription on verified warm runs.
Compare median cold staging only with a measured 1.3.60 baseline using
the same clock boundaries and host conditions. The existing single-run
timings cannot establish a 50% improvement.

Measure targeted recovery
savings separately. If transcription still dominates, recommend a
separately scoped compact-text experiment. Do not broaden adoption or
promote this candidate on local results.
