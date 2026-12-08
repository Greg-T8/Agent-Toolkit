# Task 04F: Independent bootstrap optimization

Agent Toolkit 1.3.63 is a local shared script delivery candidate. It uses a
separate installed loader that authenticates the complete helper before
compiling it. No compiler, editorial checker, shared verifier, source block,
or Excalidraw Full exporter changed. The accepted Agent Toolkit 1.3.60
Chromium Word publication baseline is unchanged.

## Hosted evidence from Task 04E

The supplied Task 04E findings report one fresh, attachment-free conversation
that discovered, materialized, and authenticated the dedicated 1.3.62 Library
cache. All six resources matched the installed record. Both consumers ran
through the genuine verifier, and the cold and warm SVG and PNG outputs
matched byte for byte. Five isolated rejection cases blocked consumer
execution. All 37 recorded source block checks passed.

The six cached resources totaled 145,798 uncompressed bytes. The reported
archive was 45,247 bytes with SHA-256
`cf4cbe02c16f46c1605777e9796e16b289e0a591c222e369764c759f6ec1ef96`.
Neither the original Task 04E report nor the diagnostic archive was supplied
or found in the checked local evidence locations. A synthetic ZIP assembled
from the same-size local package variant has 145,798 uncompressed bytes but
does not match the reported archive digest. It is not a replay of Task 04E.

Task 04E transcribed neither consumer, the verifier, the helper, nor either
full manifest. Independent bootstrap text accounted for 7,397 of the 8,443
unique staged bytes (87.6%). The compact record accounted for the other
1,046 bytes. The model mediated nine reads of that record (9,414 bytes) and
made one staged write. These are separate from the unique staged-byte total.

Filename search missed the cache. A ZIP-filtered metadata listing found the
exact artifact, and raw materialization took 452 milliseconds. Task 04E
reported these intervals from its first instrumented execution call:

| Checkpoint | Elapsed |
| --- | ---: |
| Archive hash | 44.911 s |
| Bootstrap staging complete | 100.586 s |
| All six resources verified | 114.912 s |
| Both consumers finished | 185.444 s |

The intervals exclude earlier prompt processing and include an initial
render fixture correction. Task 04B reported 43.301 seconds to verified
scripts and 200.495 seconds to both successful consumers. The measurement
boundaries differ. Neither comparison establishes a hosted speedup.

## Architecture decision

| Option | Decision |
| --- | --- |
| Separate installed Python loader | Selected. It pins the installed record, accepts only bounded candidate inputs, and authenticates the bytes it compiles. It is independently readable and uses the host's existing Python standard library. |
| Inline launch recipe | Not selected as a replacement. A short digest-and-run recipe omits required ZIP and private path controls, or assumes a trusted extraction primitive the hosted run has not demonstrated. An inline copy of the complete loader remains possible, but it still counts as transferred executable text. |
| Retain the old bootstrap | Not needed. The old bootstrap duplicated schema validation and broad diagnostic ZIP inspection before and after the independent gate. The separate loader retains the safe-read and authentication checks without staging that full program. |

The source of authority remains the selected installed release. The
[builder](../../skills/pilots/shared-script-delivery/build_manifest_candidate.py)
validates the exact compact record and pins its SHA-256 and release in the
[separate loader](../../skills/pilots/shared-script-delivery/manifest_loader.py).
The compact record pins the full helper, not its prefix. The loader pin and the
record do not depend on a cached artifact. There is no hash cycle between
the loader, record, and helper.

The gate runs in this order:

1. Before each launch, retrieve the current installed record. Compare both
   skill copies if both are in use. A matching pin authenticates bytes and
   release consistency, not retrieval freshness. Host selection and a fresh
   installed read remain model-mediated.
2. Check the entire record against the loader pin before parsing it. Select the
   helper from the private cache, one authorized ZIP, or the exact installed
   fallback. Before any ZIP payload read, bound the physical input to 2 MiB,
   require unique exact allowlisted paths, and reject special files,
   encryption, and unsupported compression. Limit members to 1 MiB each
   and 4 MiB expanded in total. Read only the exact helper member at its
   expected size and verify its cyclic redundancy check (CRC).
3. Check the helper's full length and SHA-256 and compile the same immutable
   bytes. Do not reopen the helper's path to execute it. The host assumes
   a trusted interpreter and import environment, an exclusive cache under
   a trusted parent, and one launch at a time. It does not claim isolation
   from a process that can mutate the same private environment.
4. Use the [authenticated helper](../../skills/pilots/shared-script-delivery/manifest_host.py)
   to validate the full compact record schema, installed paths, sizes, and
   digests. The builder validates the same schema before pinning the exact
   bytes, so arbitrary altered record fields cannot reach compilation.
   Reuse the loader's inspected ZIP snapshot for the first selection
   rather than reading it again. Check each other resource before use.
5. Invoke the unchanged verifier only after authenticating its exact bytes
   and the current manifest. Retain its block index, per-block checks,
   whole-file verification, digest-keyed cache, and authenticated compiler
   sidecar. Repair partial private cache files only from verified inputs.
   Publish a new dedicated cache only after finishing the ZIP.

The revised ZIP contract accepts only the six known member paths. A subset
can supply matching individual resources. A diagnostic ZIP with any extra
entries is not a delivery input. This replaces the older permissive
diagnostic wrapper handling without weakening pre-execution checks. The
[installed procedure](../../skills/pilots/shared-script-delivery/manifest_protocol.md)
sets a three-page ZIP metadata budget per release after an exact filename
search and limits materialization to an authorized match.

## Size, transfer, and local work

The local starting branch was `agents/manifest-delivery-optimization` at
`3b117d6`. It was clean. The committed source corresponds to the pinned
1.3.62 build under `manifest-04c`. No local or remote tag reserved 1.3.63
when checked. The production configuration remains at 1.3.60.

A different local 1.3.62 build matches the 04E bootstrap and uncompressed
cache sizes. This does not establish that its exact package bytes were
installed in 04E.

| Comparison | Loader text | Trust record | Unique resource bytes before call text |
| --- | ---: | ---: | ---: |
| 04E reported, also measured in same-size local variant | 7,397 | 1,046 | 8,443 |
| Pinned committed 1.3.62 build | 8,657 | 1,046 | 9,703 |
| 1.3.63 candidate | 5,368 | 1,046 | 6,414 |

The candidate reduces unique resource bytes by 24.0% against the reported
04E transfer and 33.9% against the pinned build. The 2 KiB loader and
3,072-byte combined goals were not met. The installed code still contains
the path checks, bounded ZIP handling, fallback selection, and same-byte
execution gate. Deferring them would require an equivalent trusted host
primitive. The trust record meets its 2 KiB goal.

The exact cold invocation example adds 210 UTF-8 bytes, for 6,624 bytes
with that example sent once. Count repeated calls, candidate arguments,
any setup code, and repeated resource reads separately. The budget does
not assume zero executable text transfer if the loader is sent inline
instead of written to a file.

A compatible cache needs no transfer of the six cached resources through
the model. Warm reuse needs no additional
executable resource staging. Both claims still need hosted readback.

The [local comparison](../../skills/_bundles/loader-04f-final/release-records/local-loader-comparison.json)
measured 25 `load_host` plus `collect` iterations per package using Python
3.14.6 and synthetic local ZIPs. The median from helper start through
collection was 8.803 ms for the same-size prior variant, 12.347 ms for the
pinned prior build, and 11.547 ms for 1.3.63. These local measurements
exclude loader transfer, discovery, model orchestration, and consumer
execution. The candidate is not faster than both local variants. They do
not predict hosted latency.

## Local verification

The [candidate suite](../../skills/tests/test_independent_loader.py)
exercised exact package resources, not stand-ins for the loader, verifier,
or consumers. It tested populated and warm cache paths, missing and torn
cache inputs, stale releases, partial prior cache recovery, installed text,
and installed indexed blocks. Both consumers ran through the verifier.
Cold and warm SVG and Chromium PNG bytes matched exactly. The checker
returned exit 0 for clean and advisory cases and exit 1 for the enforced
case.

For malformed or altered records, wrong-release records, changed helper
bytes with the same size or matching prefix, and unsafe archives, tests
asserted that the candidate never reached compilation. Archive cases
covered unsafe paths, duplicate and unexpected entries, links, invalid
compression, over-limit sizes, CRC failure, and truncation. Altered
manifests, verifiers, consumers, and blocks blocked execution until a
separate verified fallback was supplied.

Replacing the helper path between authentication and compilation did not
affect the compiled bytes. Replacing the ZIP path after authentication did
not change the initial selection.
Interrupted cache creation did not leave a published partial ZIP.

The [execution log](../../skills/_bundles/loader-04f-final/execution-results.jsonl)
records 28 invocations. It shows 17 exits of 0, one expected editorial
exit of 1, and ten refusals with exit 2 and null consumer command. Additional
pre-compilation refusals are checked directly in the suite. A separate
migration run using the local 1.3.62 build with matching 04E sizes also
passed. It did not use the original hosted archive.

Commands ran in native Windows. Set `$py` to
`C:/Users/gregt/AppData/Local/Python/pythoncore-3.14-64/python.exe`.
The Python commands below ran with `-B`. Renderer environment settings
follow the [previous local run](./shared-script-delivery-pilot.md#commands-and-exit-codes).
For the loader tests, `MANIFEST_DELIVERY_TMP` pointed to the worktree's
`.venv`, and `INDEPENDENT_LOADER_LOG` pointed to the execution log.

| Command or check | Exit | Result |
| --- | ---: | --- |
| `& $py skills/pilots/shared-script-delivery/build_manifest_candidate.py BASELINE OUTPUT` | 0, 0 | Built into `loader-04f-final` and `loader-04f-final-rebuild` from the pinned `manifest-04c` ZIP. Exact ZIP bytes matched. |
| `& $py -m unittest discover -s skills/tests -p test_independent_loader.py -v` | 0 | Ten tests passed. |
| `IndependentLoaderTests.test_prior_release_requires_current_metadata` with `PRIOR` set to the matching-size local ZIP | 0 | Separate migration passed using the other 1.3.62 build. |
| `& $py -m unittest discover -s skills/tests -p test_manifest_delivery.py -v` | 0 | Eight 1.3.62 regression tests passed. |
| `& $py -m unittest discover -s skills/tests -p test_shared_script_delivery.py -v -k bad_bootstrap -k clean_blocks -k clean_complete -k corrupt_missing -k stale_cache -k targeted_overlay -k truncated -k wrong_manifests` | 0 | Eight 1.3.61 delivery regressions passed. The 1.3.61 versus 1.3.60 ZIP comparison requires the original 1.3.60 ZIP, which was unavailable. |
| `& $py -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v` | 0 | All 55 renderer tests passed, including Chromium, CairoSVG, and the Full reference. |
| `& $py skills/personal/writing/editorial-style/scripts/test_editorial_check.py` | 0 | All 39 checker cases passed. |
| JSON parse and internal reference check | 0 | All required properties and local references resolve. A separate Draft 2020-12 validator was unavailable. |

Replace `BASELINE` with `skills/_bundles/manifest-04c/agent-toolkit-1.3.62.plugin.zip`
and `OUTPUT` with a fresh path named `agent-toolkit-1.3.63.plugin.zip`.
The candidate inventory test verifies the exact base digest, host version
records, full ZIP inventory, and preserved bytes across every unaffected
entry. It also checks that each full manifest differs only in its Agent
Toolkit version.

## Candidate and migration

The [1.3.63 candidate ZIP](../../skills/_bundles/loader-04f-final/agent-toolkit-1.3.63.plugin.zip)
contains 190 entries and 12 skills. It is 21,354,365 bytes with SHA-256
`6c7cba1add5243c61115f66e69ef4fabd1a3442db1e665a29bd139d622654f77`.
A [second build](../../skills/_bundles/loader-04f-final-rebuild/agent-toolkit-1.3.63.plugin.zip)
matched byte for byte. See the
[bundle manifest](../../skills/_bundles/loader-04f-final/release-records/bundle-manifest.json),
[installed trust record](../../skills/_bundles/loader-04f-final/release-records/skills/excalidraw-svg/references/release-trust.json),
and [exact identity records](../../skills/_bundles/loader-04f-final/release-records/release-identities.json)
for both old loaders and the new release. The exact
[compiler manifest](../../skills/_bundles/loader-04f-final/release-records/skills/excalidraw-svg/scripts/release-manifest.json)
and [checker manifest](../../skills/_bundles/loader-04f-final/release-records/skills/editorial-style/scripts/release-manifest.json)
are extracted without rewriting.

A dedicated 1.3.62 cache can supply the compiler, checker, and verifier if
each matches the current installed record. Neither old manifest nor either
old helper variant matches 1.3.63. Retrieve the current manifests and helper
from the install. Build a new authorized dedicated cache without relabeling
or editing the old artifact.

If the host cannot materialize an authorized ZIP,
use exact installed resources. No manual attachment is required by either
route.

## Next decision

Run [Task 04G](./hosted-independent-loader-diagnostic.md) using the
[machine-readable timing schema](./independent-loader-timing.schema.json).
Initialize or migrate the cache separately if needed. Require one successful
fresh compatible-cache conversation before five-session repeatability testing.
Zero bootstrap staging, hosted 1.3.63 capability, repeatability, and production
acceptance remain open. No merge, tag, publication, or promotion was performed.
