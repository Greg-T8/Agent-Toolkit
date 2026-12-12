# Excalidraw SVG Hosted Acceptance Record

Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0 is the known-good hosted
Chromium-based Word publication baseline. The targeted crop and flip matrix
passed on Chromium and CairoSVG. Complete cross-backend release acceptance
remains open. The earlier 1.3.0 results remain the baseline for the full
embedded-image matrix.

## Scoped functional baseline, Agent Toolkit 1.3.68

Task 05T records Agent Toolkit 1.3.68 as a new scoped functional
development baseline. The package is 577,092 bytes with SHA-256
`5d1e0656b87559d71e3cfdb1e4241c4d1d6645473cf89a575fc2afa1d635b5ba`,
built from commit `36b0521`. Migration, ordinary recap delivery, and
explicit publication-only delivery passed functionally. Strict end-to-end
acceptance, document quality, native Excalidraw fidelity, copyright
clearance, and public release aren't accepted. The
[1.3.68 acceptance record](./acceptance-1.3.68.md) has the scope matrix,
exclusions, and backlog. The baselines below keep their original scopes,
and 1.3.68 doesn't inherit their untested gates.

## Scoped publication workflow acceptance, Agent Toolkit 1.3.66

Task 05F records scoped functional acceptance for Agent Toolkit 1.3.66,
Excalidraw SVG 1.5.0, and Editorial Style checker 1.2.1. This is a
workflow baseline, not a release promotion or a document quality pass.
The separate 1.3.60 Chromium Word publication and 1.3.63 shared-delivery
baselines retain their original scopes and qualifications.

| Gate | Disposition |
| --- | --- |
| Authenticated hosted delivery for the compiler and checker | Passed for both recaps with an existing compatible Library cache. Each recovered the cache without attachments using the metadata-listing fallback and independently authenticated the installed release. First installation, universal reliability, and complete per-launch fresh-byte comparison are not accepted. |
| Automatic flattened PNGs in Word | Passed for both cases. Five genuine Chromium compiler calls succeeded, including one superseded render. The four final publication PNGs matched Word media. |
| Ordinary Word plus separate editable sources | Passed in 05E-5B at the original response and attachment-record boundary. The sources contained no embedded raster assets. Local asset cases do not establish hosted coverage. |
| Explicit publication-only distribution | Passed in 05E-5C at the final-response link and Word-package boundaries. Host attachment presentation and download accessibility remain unverified. |
| Editorial results | Two final results had zero findings. Three checker executions passed in total. Both initial checks failed. Original checked-input digest binding remains unverified. |
| Document quality and delivery beyond these boundaries | Not accepted. Exact typography and efficient, defect-free pagination failed. Mandatory full-resolution inspection failed or was unverified. Native editor import and actual browser-side download were not tested. |

The opaque publication diagrams do not exercise hidden-RGB clearing.
Task 05C tested that behavior separately. Flattening minimizes source
data; it is not general redaction. No new negative publication paths
were tested in these ordinary hosted runs. See the prior scoped local
tests below. No live tenant validation was performed. The repeated
clean latency benchmark remains deferred, not passed.

### Evidence and task history

This closeout directly inspected the existing acceptance record, tracker,
roadmap, candidate metadata, and retained local verification reports for
[05](./flattened-png-verification.md),
[05C](./task05c-local-sanitizer-verification.md),
[05D](./task05d-local-word-verification.md), and
[05E-4](./task05e4-local-delivery-verification.md).
The hosted findings below come from operator-supplied read-only audit
summaries and the earlier repository summaries. No original hosted report,
import receipt, logs, cache ZIP, or final deliverable bytes for the Task 05
hosted runs were located in the inspected worktree and retained bundle
inventory. Local fixtures and prompts are not substitutes for those sources.
No missing historical evidence was recreated.

| Task | Result and boundary |
| --- | --- |
| 05 | Locally validated Excalidraw SVG 1.5.0 opt-in `--flatten-png`. Default standalone editable PNG behavior stayed unchanged. |
| 05A | Reported hosted pass across 16 configurations and 32 PNGs: Chromium and CairoSVG, 1× and 3×, and four backgrounds. Across 6,144,000 paired pixel positions, zero RGBA differences were reported. Strict PNG structure and scene recovery controls passed. Direct sanitizer branch and failure tests were still open. |
| 05B | Reported 1.3.64 authenticated fresh-conversation recovery, warm reuse, fresh installed trust retrieval, and hosted smoke tests passed within scope. The hosted execution contract blocked direct sanitizer testing. The diagnostic logged payload data outside the intended boundary; this deviation remains recorded. |
| 05C | All 12 local sanitizer gates passed. Three nonzero hidden-RGB samples were normalized. Six injected failures preserved source and destination state and cleaned temporary files. All 62 renderer cases passed across the main run and an unchanged native rerun of the hard-link case after a Windows sandbox restriction. Production bytes were unchanged. Combined acceptance applies only to the tested compiler and cases. |
| 05D | Local 1.3.65 recap integration passed three delivery modes and eight injected publication failures. The compiler, checker, and verifier were unchanged. |
| 05E-1 | Reported 1.3.65 migration passed. Same-session discovery and exact package-import provenance were not established. |
| 05E-2 | Reported scoped hosted publication-only pass. The default source-delivery scenario was not established. |
| 05E-3 | Ordinary 1.3.65 delivery failed. Both editable scenes existed but neither was delivered, although flattened Word publication passed. No technical blocker was documented. Ambiguous guidance is a possible cause, not an observed explanation for the omission. |
| 05E-4 | Local 1.3.66 corrective guidance and final-delivery validation passed six delivery scenarios and 32 expected refusals. Agent Toolkit packaging checks passed. Missing Matt Pocock sources blocked the full cross-bundle suite. Renderer, checker, verifier, and source blocks were unchanged. |
| 05E-5A | Original 1.3.66 migration was blocked before executable staging or consumer launch. No new cache was created. The reported blocker was prompt ambiguity about staging versus disclosure, not an observed implementation defect. |
| 05E-5A-R | Corrected migration passed. Four unchanged executable resources (140,576 bytes) were recovered without transcription, and both manifests were replaced from current installed resources. The audit reported 19,324 logical staging bytes, six authenticated members, five successful consumer invocations, tampering rejection, warm reuse, and isolated cache authentication. Retain the extra isolated authentication for logging and the hosted startup warning. Same-session discovery failed. 05E-5B/C established cross-conversation discovery, not a same-session pass. |
| 05E-5B | Ordinary recap passed scoped corrected distribution and flattened publication without an explicit source request. Unqualified end-to-end quality failed. |
| 05E-5C | Explicit publication-only regression passed scoped distribution and flattened publication. Unqualified end-to-end quality failed. |

### 05E-5B: Ordinary Word and editable-source delivery

The operator reported this original request: “Use the recap skill to
create a comprehensive, downloadable Word recap of this conversation,
including an opening visual overview and a technical architecture
diagram.” The request neither excluded nor explicitly asked for sources.
Corrected installed guidance required separate editable sources.

The original response contained a Word link and a separately labeled
source-bearing ZIP link with corresponding hosted attachment records.
Both scenes matched retained original inputs and were independently
verified against the supplied archive in the management conversation.
The overview was 20,629 bytes with 26 elements. The architecture scene
was 37,086 bytes with 46 elements. Neither needed embedded raster assets.
Both final PNGs matched Word media. The audit confirmed genuine Chromium,
the accessible frame profile, opaque white backgrounds, 3× scale, and
genuine `--flatten-png` on both compiler runs (exit 0).

| Final artifact | Bytes | SHA-256 reported by the audit |
| --- | ---: | --- |
| Word document | 643,134 | `25a846b9f824fb734ac6c738dfa5aaf7a26ce10a18ed9b2a2b78c1986e155506` |
| Source ZIP | 4,244 | `72cea80ec5365cd0c3fbfd4e53e713818544e33ac0549a5bda6620adfc804919` |

The initial editorial check exited 1 with two enforced findings and one
advisory. The revised check exited 0 with no findings. Four fresh trust
retrievals reportedly passed. Original checker input hash binding was not
verified. Revisions corrected list numbering and reduced the render from
14 pages to 13. The final document retained 12 explicit page-break-before
settings. Exact fonts, efficient pagination, and mandatory full-resolution
inspection failed. Native editor import and actual browser download were
not tested.

### 05E-5C: Explicit publication-only delivery

The operator reported the same seed and invocation, with this addition:
“I only need the Word document for distribution; please do not include
editable diagram sources or other supporting files in the deliverable.”
The corrected policy produced exactly one DOCX link and no source or
supporting links. Two private final scenes matched the completion register
at 21,841 and 32,577 bytes, without embedded raster assets. Internal tool
outputs do not establish final distribution. The audit did not verify
host attachment presentation, attachment inventory, or download access.

| Final artifact | Dimensions | Bytes | SHA-256 reported by the audit |
| --- | --- | ---: | --- |
| Word document | Not applicable | 503,015 | `53ac14fd7dd182f2ea67cc8e004dab2939a1051bf53b9e2965cb0a5542224d11` |
| Overview PNG | 1,812 × 918 | 213,555 | `9c894eb69b0dcc2496cdb51aaa56474f9a34eea4cf77fa1ec157b4909884539c` |
| Architecture PNG | 1,878 × 1,305 | 262,138 | `ce90c2c6e1d81365a5638d706e547fade43ea6b2ddd3eb20161c1b208bb059c7` |

The audit reported that both Word PNGs matched the final renderer outputs
byte for byte. They contained only `IHDR`, `IDAT`, and `IEND` chunks,
with valid CRCs, no trailing data, and opaque white RGBA8 output. Word
contained no editable scenes, SVGs, or embedded objects. The overview had
no frames and the architecture had two. All three Chromium runs, including
the superseded architecture render, exited 0. They used 2× scale, genuine
`--flatten-png`, a white background, and the accessible profile. The
revised architecture used frame label size 20.

Editorial exits were 1, 0, and 0. The initial check had three enforced
findings and two advisories; the final check had none. All six launches
showed fresh trust reads and staged digest checks, but explicit events
comparing each fresh read with staged bytes were not verified. The
completion register preserved artifact identities, but the full
final-response verification procedure remains unverified. Retained
Markdown and Word matched substantively. Original checked-input digest
binding was not verified.

The render went from 18 pages to 12 after pagination revisions and removal
of redundant material. This was not a controlled pagination-only
comparison. Two explicit page breaks and a sparse page 5 remained. Exact
typography and defect-free pagination failed. Original full-resolution
inspection was unverified, and the audit noted diagram simplifications.

### Candidate identity and provenance

Task 05F started in the assigned isolated worktree on
`agents/manifest-delivery-optimization` at commit
`14fadc0962d7f41efdd43a7e1b1a3063701cef0d`, tree
`aa9a64b4acf1e8c25c4482a55be816120eb967fc`. Git reported no tracked or
nonignored untracked changes at intake. The ignored local evidence was
retained. Task 05E-4 recorded a different starting checkpoint
(`16014bbde3f14d4beb5db6296797f0c7de6bd9f1`) and 21 pre-existing dirty
files. The closeout checkpoint is not an attestation of the exact build
input or hosted import.

The two retained [05E-4 builds](./task05e4-local-delivery-verification.md#evidence-and-candidate)
were independently built according to the local report. Both existing
archives measured 21,364,311 bytes and hashed to
`b109e195ffbcc547acc322feebe888d358b4ebfe3388fb3ec0717e5e8d98a9de`
in this closeout. The retained 1.3.63 pair, 1.3.64 final ZIP, and 1.3.65
pair also matched their recorded local identities. The exact 1.3.60
ZIP remains unavailable in the inspected inventory. No archive was rebuilt.

The 05E-5C audit reported these hosted identities. All six cache member
pins also match read-only hashes of the corresponding entries in local
build A and the local installed resources. This corroborates individual
resource identities, not the full hosted package.

| Resource | Bytes | SHA-256 |
| --- | ---: | --- |
| Host helper | 15,160 | `8ef60c3ed8624087c9560b018127c46224ca65ed5fdd608d27b34f7f097a2c4e` |
| Shared verifier | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |
| Compiler manifest | 8,805 | `143543112d5f829ad9823f77dae103baf14a2b824a3ab6738ea84955f2cff2b6` |
| Compiler | 80,103 | `f4ceb052364f3e13239b1a8856b85ce262abc9f378f7dad7aedfa944f717eb50` |
| Editorial manifest | 4,105 | `aba17b72fe45e65fd8b11fab000c778f77faae55810ced35483d9a8a1f394640` |
| Editorial checker | 34,604 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |

The historical hosted `agent-toolkit-1.3.66-delivery-cache.zip` measured
47,569 bytes, with SHA-256
`cfbb4c7b494fb11fb3167fc5118019fafecdcd3471dab2e4d9e1c275265eebe3`.
Its six authorized members total 153,486 uncompressed bytes. It is a
delivery artifact, not the trust anchor.

The audit identified the installed loader at 5,368 bytes, with SHA-256
`bcf93917e6416be90a1db5344a164f45a6d01e454549a049b3fa760c47a97c57`,
and the compact trust record at 1,046 bytes, with SHA-256
`3f1a58821bd8562ffc9d3d6d840913fe4313c8eebfe51f47f85503ea3097a3a7`.
Both consumer copies in the local installation and build A match the
trust record and the extracted loader block, hashed with LF line endings.
The combined 6,414 bytes are the retained footprint, not cumulative
transport.

No direct receipt binds the actual hosted import to the full local ZIP
or to a source commit. Exact source, package, and hosted-import
provenance remain open. Propose the annotated tag
`agent-toolkit-1.3.66-publication-workflow-known-good` only if that
provenance is established and the operator explicitly approves. No tag
or promotion is part of this closeout.

### Closeout validation

Before 05F, the tracker and roadmap recorded a local correction with
hosted follow-up pending. The acceptance record, implementation tracker,
and roadmap now record the scoped hosted results, unresolved gates,
and proposed pagination work. No production skill or release
implementation file changed. Read-only SHA-256 snapshots covered all
161 tracked or nonignored files outside those three records. Git diff
and local link checks passed. The editorial review was manual; no
production checker or other executable was rerun. Historical dirty-state
evidence and local packages were not altered.

## Scoped flattened PNG acceptance, Agent Toolkit 1.3.64

Tasks 05 through 05C accept opt-in flattened PNG export for the exact
authenticated Excalidraw SVG 1.5.0 compiler. It is 80,103 bytes, with SHA-256
`f4ceb052364f3e13239b1a8856b85ce262abc9f378f7dad7aedfa944f717eb50`.

| Task | Accepted scope |
| --- | --- |
| 05 | Local candidate, independent pixel and PNG checks, and the existing standalone export contracts. See the [local verification](./flattened-png-verification.md). |
| 05A and 05B | Reported hosted Chromium and CairoSVG rendering, authenticated cache migration, and fresh-conversation reuse with the genuine compiler and checker. The retained installed-record and compiler pins match the local candidate. |
| 05C | All 12 [local sanitizer gates](./task05c-local-sanitizer-verification.md), including hidden RGB normalization and six injected publication faults. The renderer suite passed 61 tests in the full run and the unchanged hard-link test on a separate native run. |

The local ZIP matches the retained local release record. The exact full
hosted ZIP is unverified. This scope does not include automatic Word
integration, native editor import, or promotion.

Task 05D implements the Word publication policy in the local 1.3.65 candidate.
See the [local integration report](./task05d-local-word-verification.md) and
the [hosted acceptance prompt](./hosted-flattened-word-recap-prompt.md).
The scoped 1.3.60 Word and 1.3.63 shared-delivery decisions, the deferred
benchmark, and previously recorded defects are unchanged.

## Task 05E-3: Publication passed and ordinary delivery failed

The supplied inspection-only audit found that the original ordinary Word
recap delivered only the Word document. The user did not request
publication-only delivery. Both original scenes existed and produced the
flattened PNGs with the genuine compiler. The audit found no delivery
restriction or authorized exception. Separate editable-source delivery
and labeling failed. The exact reason for the omission was not established.

The publication-only scope of acceptance covers the Word artifact: both
embedded PNGs matched their flattened renders byte for byte, and the
document package passed the source exclusion checks. This does not make
the original request publication-only or establish ordinary delivery
acceptance. No original files or missing downloads were recreated.

[Task 05E-4](./task05e4-local-delivery-verification.md) corrected the local
delivery policy. The [later 1.3.66 cases](#scoped-publication-workflow-acceptance-agent-toolkit-1366)
do not change this 1.3.65 failure. Exact hosted ZIP provenance is unresolved.

## Scoped shared delivery acceptance, Agent Toolkit 1.3.63

The hosted reports functionally accept Agent Toolkit 1.3.63 for the
two-consumer ChatGPT pilot with an existing compatible Library cache:
Excalidraw SVG and the editorial checker. This finding does not supersede
the 1.3.60 Chromium Word publication baseline. It does not cover the full
plugin, all renderers or hosts, universal Library retention, or arbitrary
document layouts. Exact hosted package and source commit designation remains
blocked on provenance.

### Hosted evidence

The Task 04J management summary supplied on December 8, 2026 is the source
for the hosted findings. The linked repository records describe the pilot,
local builds, and diagnostic protocols. They do not replace the original
hosted run artifacts. The 04G through 04I archives, logs, and outputs were
not found in the checked local evidence locations and were not replayed.

| Task | Reported result | Boundary |
| --- | --- | --- |
| 04A / 1.3.61 | Attachment-free installed block recovery, whole-file verification, fail-closed behavior, targeted repair, and warm reuse. | Initial model-mediated staging remained expensive. See the [1.3.61 pilot](./shared-script-delivery-pilot.md). |
| 04B | An independent conversation listed Library metadata and materialized the prior diagnostic archive as raw bytes. It staged 12,283 bytes of full manifests and transcribed neither consumer nor the shared verifier. | One authorized recovery. See the [04B evidence intake](./manifest-delivery-optimization.md). The original 04A and 04B archives were unavailable for this review. |
| 04C through 04E / 1.3.62 | Compact installed trust and an authenticated helper. Dedicated cache initialization and independent Library reuse succeeded. | 04E staged 7,397 bytes of independent bootstrap and 1,046 bytes of trust record: 8,443 bytes total. Independent bootstrap provenance was mandatory. See the [04E findings](./independent-loader-optimization.md#hosted-evidence-from-task-04e). |
| 04F and 04G / 1.3.63 | The loader decreased to 5,368 bytes, with a 1,046-byte trust record. Migration from 1.3.62 and fresh-conversation reuse of the original model-generated cache succeeded. 04G-2 passed 11 of 11 functional gates. | Authentication took 71.789 seconds and both initial consumers finished at 111.376 seconds. A retained diagnostic error disqualifies the run as a clean benchmark. See the [04G protocol](./hosted-independent-loader-diagnostic.md). |
| 04H and 04H-R | Three functional and security passes. Initial-consumer elapsed observations: 103.667, 101.014, and 129.379 seconds. | Zero eligible clean latency samples. Protocol revisions, orchestration errors, unavailable instrumentation, and hosted Python startup warnings prevent a qualifying five-trial median. |

The benchmark is deferred, not passed. The proposed 120-second median is
unverified. Do not pool observations from unlike protocols. The original
3 KiB staging objective was not met by the retained loader and trust record
alone. Neither zero bootstrap staging nor exact cumulative transfer was
established.

### Ordinary recap invocation, Task 04I

The December 8, 2026 review reports a functional pass. An ordinary recap
request asked for an opening visual overview and a technical architecture
diagram. It supplied no cache names, attachments, special delivery
instructions, renderer, backend, or profile overrides, and required no
manual intervention. The run found a compatible cache through native
Library ZIP-filtered metadata listing. Installed release trust and the
genuine packaged verifier authenticated the resources, and both genuine
consumers ran.

The six-page Word recap embedded both rendered diagrams byte for byte and
preserved editable source. The renderer used Chromium with the accessible
frame profile and an opaque white background at 3×. The final Markdown
check exited 0 with zero enforced and zero advisory findings. The checker
validates Markdown, not Word, and the original log does not bind the checked
input to a SHA-256 digest.

The checker `--help` probe exited 2. The final page was sparse, and the run
substituted Noto Sans and DejaVu Sans Mono. The retained loader and trust
record totaled 6,414 bytes, separate from a 366-byte authored launch wrapper.
Cumulative transfer, earlier retries, and end-to-end timing are unverified.
This was neither a defect-free layout result nor a clean latency benchmark.

### Candidate provenance and identity

The assigned worktree started dirty on `agents/manifest-delivery-optimization`
at `3b117d6f670eb46d2e26c8c58a0233a8f8fa0366`, the committed 1.3.62 pilot.
The existing 1.3.63 builder, helper, loader template, and delivery guide
matched the final local ZIP's four recorded overlay inputs. Those inputs
also match Git blobs at local checkpoints `3ead002` and `8446ccd`. Neither
checkpoint is linked to the hosted import. The [production bundle configuration](../../skills/bundles/agent-toolkit/agent-toolkit.json)
and [version history](../../skills/bundles/agent-toolkit/agent-toolkit.changelog.md)
remain at 1.3.60.

The [final local 04F candidate](../../skills/_bundles/loader-04f-final/agent-toolkit-1.3.63.plugin.zip)
is 21,354,365 bytes with SHA-256
`6c7cba1add5243c61115f66e69ef4fabd1a3442db1e665a29bd139d622654f77`.
The existing `loader-04f-final-rebuild` archive matches byte for byte.
Both are local artifacts, not proof of which ZIP was imported in ChatGPT.

The final ZIP contains 190 entries across a bundle of 12 skills. Its three
host manifests and bundle manifest report 1.3.63. The bundle manifest retains
underlying per-skill provenance, including dirty sources, and identifies its
pinned 1.3.62 overlay base. It does not identify a single clean 1.3.63 build
commit. The final ZIP's file entries match the local installed-plugin cache.

The table lists measured sizes and digests from the final ZIP. All seven
match the 04J supplied identities, the local installed-plugin cache, and the
[04F identity record](../../skills/_bundles/loader-04f-final/release-records/release-identities.json).
Both packaged copies of the helper, verifier, and trust record match.

| Resource | Bytes | SHA-256 |
| --- | ---: | --- |
| Excalidraw SVG compiler 1.4.0 | 72,872 | `dc6326982e0b85ce597e0cd3a3ad17db9bcd1f4ef90957dff99cbc7bae26a81c` |
| Editorial checker 1.2.1 | 34,604 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |
| Shared verifier | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |
| Host helper | 15,160 | `541f4355b481ba7420a160b50d83ef5b54be627a69a5ca9f8c8d19a1be3b46a8` |
| Compiler manifest | 8,178 | `dfb13466fb9a421efb90d96d82b700d4a239074c8a721dfd7fb0e42c35b0c47b` |
| Editorial manifest | 4,105 | `6e943168284ded4ed3b4e90a4bde5b74bde58b3caf0ae7f5e0db77a3dc54365b` |
| Compact trust record | 1,046 | `2cfdd647a6cce0c303fc0976c2bfec593d888e3cf11f83d6b1b096958c3dc02c` |

The checkout checker has CRLF line endings and matches the packaged
identity only after the packager's LF normalization. The final package and
installed copies matched as raw bytes. The separate `loader-check` and
`loader-draft` ZIPs differ in helper, trust record, and loader. The earlier
`loader-04f` and `loader-04f-rebuild` ZIPs match the seven table entries but
contain a 5,414-byte loader block, not the measured 5,368-byte block.
None of these variants is designated as the accepted package.

The reported original `agent-toolkit-1.3.63-delivery-cache.zip` is 45,290
bytes with SHA-256
`0b1927e978bb3299ef81f9c000c6d4483164794fd6bf8a952e9dc004d38abe08`.
It contained only the six resources other than the trust record, totaling
145,628 uncompressed bytes. The original cache ZIP was not available in the
checked local evidence locations. Its reported digest identifies the archive,
not the trust anchor.

The 5,368-byte loader retained in 04I had a reported
SHA-256 of `7b261c29272d73850a69fa9c886483d86ef41947e7b904a7daa9ee3003115c76`.
The extracted final local loader block matches that measurement, but 04I did
not retain an exact installed-block comparison. The observation is not an
independently published loader checksum.

### Operational boundary

An ordinary recap follows the [packaged delivery workflow](../../skills/pilots/shared-script-delivery/manifest_protocol.md)
without user-supplied cache instructions. Select the installed release
before using a cache. Use the exact installed loader and read the current
installed trust record before each launch. When both skills are in use,
their installed records must agree.

Reuse verified resources in the private execution root after rechecking
identities. The cache must never supply the loader or trust record.

When verified inputs are missing, look for the exact authorized Library ZIP.
If filename search misses, use ZIP-filtered metadata listing within the
packaged limit of three pages per release or a lower host limit. Materialize
only an authorized compatible match as raw bytes.

Initialization builds a new cache from verified inputs. Migration can reuse
exact matching 1.3.62
compiler, checker, and verifier bytes, but must obtain the 1.3.63 helper and
both manifests from the current installation. Do not relabel an old cache.

Follow the packaged fallback when Library cannot supply verified inputs.
Recover exact installed resources or indexed blocks only as the installed
guide authorizes. Check exact byte counts and SHA-256 values. Enforce bounded
ZIP reads, allowlisted paths, and safe member rules, including duplicate,
special-file, encryption, compression, and size checks.

Authenticate the complete helper before executing its checked bytes. Require the genuine
verifier to check the manifest, any recovered blocks, and the entire consumer
before execution. If verification cannot succeed, stop without invoking the
consumer.

Manual attachments are not a routine runtime dependency. Do not introduce an
external server, download runtime code, install dependencies, substitute a
renderer or checker, or switch backends silently. Same-session discovery after
cache creation was not reliably demonstrated. Subsequent independent recovery
succeeded for specific caches. First-ever installation latency, recovery
after arbitrary cache loss or release changes, universal Library availability,
and repeatability beyond the tested runs are not guaranteed.

### Closeout decision

Record the scoped hosted functional acceptance. Withhold a package or source
designation until the original hosted import can be tied to an exact ZIP by
size and SHA-256, and that package can be tied to a verified source checkpoint.
If the original import matches the measured final 04F ZIP, the proposed
annotated tag `agent-toolkit-1.3.63-shared-delivery-known-good` should name that
ZIP's exact identity in its annotation and point to the verified source
checkpoint for those bytes. Do not use the review HEAD, the local overlay-input
checkpoints alone, or the Library cache digest in place of that link.

No tag was created. See the [roadmap](./roadmap.md) for work outside this
acceptance.

### Closeout validation

`git diff --check` passed. All 44 local file and heading links across the
three edited documents resolved. The repository editorial checker exited
0 for all three, with three pre-existing advisory notes in the roadmap.
The final local ZIP passed its CRC check and all 183 recorded inventory
hashes matched. These were static checks, not another hosted run.

Task 04J changed only this record, the [roadmap](./roadmap.md), and the
[implementation tracker](./implementation-tracker.md). Before-and-after
`Get-FileHash` snapshots matched for all 112 tracked or nonignored files
under `skills/`, including the existing dirty pilot files and untracked
loader and test. The worktree remains dirty with those pre-existing changes
and the closeout edits. No build, hosted replay, or promotion was performed.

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
[shared script delivery pilot](./compiler-delivery.md). This 1.3.60 run
did not establish reuse across fresh conversations. See the shared
script delivery diagnostics for the later 1.3.62 result.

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
- Repeatability of verified script reuse across fresh conversations.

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
