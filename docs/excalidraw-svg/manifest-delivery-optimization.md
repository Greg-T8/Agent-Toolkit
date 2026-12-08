# Verified Manifest Delivery Optimization

This document records the 1.3.62 candidate from commit `3b117d6`. Use that
revision for the historical build commands. For the current pilot, see the
[Task 04F findings](./independent-loader-optimization.md) and
[Task 04G diagnostic](./hosted-independent-loader-diagnostic.md).

Agent Toolkit 1.3.62 authenticates recovered full manifests against a
1,046-byte installed trust record. The compiler, checker, and shared
verifier remain byte-identical to 1.3.61. Run the
[hosted diagnostic](./hosted-manifest-delivery-diagnostic.md) once before
testing repeatability. Local ZIP tests do not establish ChatGPT support
or a speedup.

## Prior diagnostic evidence

Branch `agents/manifest-delivery-optimization` points to
`8392f07914bcca99725b7ad5875d4024ee667fce`, the 1.3.61 pilot checkpoint.
The assigned worktree already contained an uncommitted Task 04C draft
and local 1.3.62 draft archives. No release tag or published configuration
uses 1.3.62. The final build uses a separate output directory so those
drafts and the 1.3.61 pilot stay untouched. No tag, merge, or publication
was made.

| Input | Verification and limitation | SHA-256 |
| --- | --- | --- |
| `task04b-diagnostic.zip` | Unavailable for direct replay. Prior Task 04C notes record CRC verification of this 93,213-byte archive and matching 1.3.61 manifests and executables. | `4380559c0ccfbd390a28d82b56153696865da8a885b077d60fe955845f271cb2` (recorded) |
| `report.md` in the Task 04B ZIP | Prior notes and the Task 04C prompt record one authorized Library recovery and execution of both consumers. | `3e536710d09024c39a9d65e91cbc03ab15304820ca508449aa264901c51694f5` (recorded) |
| `timing.json` in the Task 04B ZIP | Unavailable separately. The attached prompt supplied the measured intervals below. | `637a14a1c9fa84719044a124d3e75472247146af12826861331d32ff611758f7` (recorded) |
| `task04a-diagnostic.zip` | Unavailable. Prior notes cite the Task 04B `artifact-identity.json`: 169,908 bytes and 154 entries. | `c51af0ae5c83ef5126a047f4d042ab3f0f30735cb92f4f1e2d47da01e7ccc9e9` (reported) |
| [1.3.61 pilot ZIP](../../skills/_bundles/agent-toolkit-1.3.61.plugin.zip) | Read and verified the exact 21,337,689-byte overlay input. | `6ecc0c72f91a9e60ea7b32be33d0a8e0e122fc9ef8990dae0243904f526c62f7` |
| Accepted 1.3.60 plugin ZIP | Unavailable. The 1.3.61 manifest and pilot record identify this exact overlay base. | `bd97b1fa71b38966a4c6ce85b7f37d7d0d2bd10238dc7535360ac8449356f473` (recorded) |
| [1.4.0 Word acceptance ZIP](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.4.0.zip) | Rehashed the original 1.3.60 publication evidence locally. | `0d85e657fbc696dfeb812e9d4752216f0d1bf6e1494c3ea664a4c94792280bb5` |
| `04C-manifest-delivery-optimization.md` | Rehashed the supplied prompt attachment. | `9b64afb709e780358705544d617bf371778024c70c2783d3260879f2ef7c68f6` |

Task 04B's filename search missed the ZIP. A bounded ZIP-filtered
listing found it and raw materialization took 264 ms. Archive inspection,
restricted reads, and integrity checks took 12.141 ms. It recovered
118,185 bytes of executables without transcribing them and verified all
37 source blocks. No direct installed-resource byte-transfer interface
was found in that run.

Task 04B staged 12,283 bytes of complete manifests in a 72.833-second
observed window including orchestration. The elapsed time to both
consumer scripts verified was 43.301 seconds. That checkpoint counted
executable identities, not completed full-manifest staging. The time to
both consumers executed was 200.495 seconds. These observations have
different boundaries and do not form a controlled speedup comparison.

## Candidate and trust record

The [1.3.62 candidate ZIP](../../skills/_bundles/manifest-04c/agent-toolkit-1.3.62.plugin.zip)
contains 190 entries, 12 skills, and 183 file inventory digests. The
[builder](../../skills/pilots/shared-script-delivery/build_manifest_candidate.py)
updates the release field in each otherwise unchanged full manifest,
then computes digests over the final distributed bytes. It serializes
the single trust record as sorted compact JSON with UTF-8 and a final LF.
Identical copies appear under each skill at `references/release-trust.json`.
The copies total 2,092 distributed bytes but only 1,046 unique bytes.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| 1.3.62 candidate ZIP | 21,358,037 | `e421169c1e479aa0d1557c3e6dbfa4d8ee8551c4f729ddf540f43d9e924b6f11` |
| Shared compact trust record | 1,046 | `dd17d8dbf537e2ad26dc3ee3eb30eebde1e45f8cd9d2ff6566e8d6e2590c41cc` |
| Compiler full manifest | 8,178 | `fe593aecd0996f7c43c8026669232f088cfe7020099122c1cac69d09f1f35f60` |
| Checker full manifest | 4,105 | `9e13ccacbf7fc83c42f0aad67b068e2fe895cd83f8860a27df29c93f88f19b67` |
| Compiler 1.4.0 | 72,872 | `dc6326982e0b85ce597e0cd3a3ad17db9bcd1f4ef90957dff99cbc7bae26a81c` |
| Checker 1.2.1 | 34,604 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |
| Shared verifier | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |
| Host helper | 17,801 | `8c18bc7533201ee78bf78d4953ded9782078a1547c77e313105f8d24ae7d604a` |
| Installed bootstrap guide | 8,828 | `8ba5f268588a87ec58be03a53f08107e1e1ac79e73f41b611a205a464304eeac` |
| Installed delivery guide | 7,249 | `071913e1bf1c7207c76f17fa8e1d61dbd21c4b5dacd1317a438706bd5aa1797c` |
| Full native exporter entry point | 17,363 | `5c6eb690e8168ba4a3d67d363f1f0aca43323b633b07a6d2bd260a3d9903c8ac` |
| Full native runtime payload | 20,215,193 | `895421dc3b196bd023ac3abea395faf4c3b2d595ac782f740f7b914bdd28981e` |

The fixed-order ZIP uses fixed member timestamps, permissions, and
compression. The two output directories produced byte-identical ZIPs on
Python 3.14.6 and zlib `1.3.1.zlib-ng`. The packaged `bundle-manifest.json`
records all file SHA-256 digests. Cross-runtime reproducibility was not tested.

### Release binding

The top-level `schema` is 1 and `release` is the bundle version.
The `skills` object binds each pilot skill's `version`, `manifest`,
and `script`. The top-level `verifier` and `host` entries identify
the shared resources.

The parser rejects missing, unknown, or duplicate fields at any level.
Every byte identity gives `path`, `bytes`, and `sha256`. `bytes` is a
positive integer no greater than 1 MiB. `sha256` is a 64-character
lowercase hex string. Consumer paths are exact package-relative paths
under `skills/<skill>/scripts/`.
The shared verifier and helper paths are relative to either installed
skill under `references/`. Their bytes are identical in the two copies.

The independently retrieved installed record supplies the expected
identities. A Library-sourced record cannot replace it.

The host bootstrap validates the record, then checks the exact helper
bytes before loading them. The helper checks the full manifest, release
binding, and genuine verifier before invoking that verifier. The
unchanged verifier still checks the block index, validates the final
executable before execution, and writes the full compiler sidecar.
A stale manifest cannot pass by referring to an unchanged executable.
The helper and full manifest bytes do not depend on the trust record
digest, so this process does not create a hash cycle.

### Cache format and bootstrap cost

The [installed protocol](../../skills/pilots/shared-script-delivery/manifest_protocol.md)
defines the six exact cache members: both full manifests, both consumers,
the shared verifier, and the host helper. The helper is the only addition
to the five release payloads. Including it avoids transcribing its
17,801 bytes again when a populated cache is available. The reader can
also reuse allowed members from a previous authorized archive. The old
artifact still needs the new helper and exact current manifests from the
installed resources if they are missing or stale.

Warm bytes come first, then an authorized Library archive, then installed
resources. Only safe regular members at the expected paths are read.
The host rejects unsafe names, duplicate names, symlinks, unsupported
compression, and oversized archives before reading payloads. Limits
are 2 MiB compressed, 4 MiB declared expanded, 1 MiB per member, and
256 entries. It never extracts a directory tree or reads unrelated
member contents.

The local cache is private to the execution session. The host rejects
links and unexpected files beside the consumer. The trust boundary
assumes a trusted Python interpreter and import environment and no
other writer to the cache during verification or execution. Hashing
cannot defend against an attacker controlling that runtime or filesystem.

The installed bootstrap's runnable snippet is 8,657 bytes. It enforces
the record schema and independently checks both archive safety and host
helper bytes before loading the helper. It is separate from the compact
metadata budget, but it is executable tool input if the host must copy it.
Zero transcription for the cached payloads does not mean zero executable
input overall.

A first install, upgrade, or unavailable Library route can also incur the
helper and full manifest transfer costs. Local tests do not prove automatic
Library retention, discovery, or a speedup.

## Local verification and reproduction

The [Task 04C suite](../../skills/tests/test_manifest_delivery.py) tests
the actual installed bootstrap and helper against archive, local cache,
and installed fallback inputs. It distinguishes blocked host checks
from the unchanged verifier's own blocked attempts. The compiler
produced matching cold and warm SVG and Chromium PNG bytes. The
checker returned the expected dispositions for clean, enforced, and
advisory fixtures.

The [local execution log](../../skills/_bundles/manifest-04c/execution-results.jsonl)
records 21 launcher invocations. Fourteen exited with 0, and the checker
returned the expected exit 1. Six exited with 2 and no consumer command.
Other adversarial subcases checked the host gate directly without launching
either consumer. The log SHA-256 is
`787db9c554fcf64a3f3b4f2db176c7b4d0cec14c22ff246332787d9a139f711b`.

Commands ran in native Windows. Set `$py` to
`C:/Users/gregt/AppData/Local/Python/pythoncore-3.14-64/python.exe`.
The new suite used `MANIFEST_DELIVERY_TMP` set to the absolute path of
the worktree's `.venv`, `MANIFEST_DELIVERY_CANDIDATE` set to the candidate
ZIP, and `MANIFEST_DELIVERY_LOG` set to the execution log path above.

The 1.3.61 suite used `SHARED_DELIVERY_CANDIDATE` set to the exact 1.3.61
ZIP, `SHARED_DELIVERY_TMP` set to the same `.venv`, and
`PYTHONIOENCODING=utf-8`.

`EXCALIDRAW_SVG_TEST_BROWSER` pointed to
`C:/Users/gregt/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe`.
The existing renderer suite also used `EXCALIDRAW_SVG_TEST_FULL=1`,
the same CairoSVG dependencies as the [1.3.61 run](./shared-script-delivery-pilot.md#commands-and-exit-codes),
and no dependency installs.

| Command | Exit | Result |
| --- | ---: | --- |
| `& $py skills/pilots/shared-script-delivery/build_manifest_candidate.py skills/_bundles/agent-toolkit-1.3.61.plugin.zip skills/_bundles/manifest-04c/agent-toolkit-1.3.62.plugin.zip` | 0 | Candidate built and read back. |
| `& $py skills/pilots/shared-script-delivery/build_manifest_candidate.py skills/_bundles/agent-toolkit-1.3.61.plugin.zip skills/_bundles/manifest-04c-rebuild/agent-toolkit-1.3.62.plugin.zip` | 0 | Independent rebuild with identical ZIP bytes. |
| `& $py -m unittest discover -s skills/tests -p 'test_manifest_delivery.py' -v` | 0 | Eight tests. Both consumers executed from a fresh archive, a warm cache, installed text, and current manifests with 1.3.61 executable bytes. |
| `& $py -m unittest discover -s skills/tests -p 'test_shared_script_delivery.py' -v -k bad_bootstrap -k clean_blocks -k clean_complete -k corrupt_missing -k stale_cache -k targeted_overlay -k truncated -k wrong_manifests` | 0 | Eight unmodified 1.3.61 delivery regressions. |
| `& $py -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v` | 0 | 55 cases with no skips, including Full reference comparison. |
| `& $py skills/personal/writing/editorial-style/scripts/test_editorial_check.py` | 0 | 39 editorial cases. |
| `& $py -m json.tool docs/excalidraw-svg/manifest-delivery-timing.schema.json` | 0 | Timing schema parsed as JSON. |

The original 1.3.61 versus 1.3.60 packaging regression needs the exact
1.3.60 plugin ZIP and was not rerun. The ordinary bundle preview could
not start because the local PowerShell 7 executable alias was inaccessible.
Neither is a dependency of the pinned pilot overlay. The new package test
compared every 1.3.61 entry with 1.3.62 and verified all current inventory
digests. The consumers, verifier, source blocks, Full exporter, and
unrelated skills are byte-identical.

The local upgrade test used the five 1.3.61 payloads from the pinned
plugin ZIP in an independent archive fixture. It verified the release
transition but did not replay the hosted artifact retrieval.

## Next decision

Run the [attachment-free hosted diagnostic](./hosted-manifest-delivery-diagnostic.md)
with the [machine-readable timing schema](./manifest-delivery-timing.schema.json).
Prepare the first release cache, then test one fresh compatible-cache
conversation. Include discovery and orchestration in the elapsed totals.
Do not start the five-session benchmark or promote the release until the
new mechanism has actually run in the host.
