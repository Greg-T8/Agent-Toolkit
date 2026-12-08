# Task 05E-4: Corrective recap delivery verification

Agent Toolkit 1.3.66 corrects ordinary Word recap delivery. The local tests
verified a flattened Word document and separately labeled editable sources.
The same test retained a safe Word document when the source set was
incomplete. Hosted behavior remains unverified.

## Policy change

The [recap skill](../../skills/personal/productivity/recap/SKILL.md#choose-word-delivery-mode)
now says: “Deliver the Word document and separate editable sources for every
generated Excalidraw figure. No explicit source request is needed.”
Publication-only now requires an explicit instruction. The Word format,
a downloadable Word request, and PNG flattening do not imply it.

The [final delivery gate](../../skills/personal/productivity/recap/SKILL.md#required-word-delivery-gate)
requires a per-invocation register, actual publication and source readback,
and verified response links. The source label is
**Editable Excalidraw sources (source-bearing)**. The response identifies
what the sources contain and any sensitivity. The gate says “A safe Word
document is not proof of complete delivery.” A failed source gate preserves
the valid publication and reports **Delivery incomplete**.

The [Task 05E-4-only diff](../../skills/_bundles/05e4/task05e4.patch)
contains the exact wording changes. The earlier “normal source delivery
convention” wording is gone. Word publication safety and source delivery
are now separate checks, not competing instructions.

## Evidence and candidate

The assigned checkpoint, tree, and all 21 pre-existing dirty files matched
the retained Task 05D record. The 157 archived Task 05C file pins also
matched. Of the 152 comparable worktree files, 18 differed from the archive
only in checkout line endings.

The two retained local Task 05D ZIPs were
byte-identical at 21,362,620 bytes. All 79 compared installed files for the
two consumers and their recap and design guidance matched that ZIP. Both
installed trust records matched the independent installed loader pin.

[Task 05E-3](./acceptance-record.md#task-05e-3-publication-passed-and-ordinary-delivery-failed)
passed publication integrity but failed ordinary source delivery. The
historical source and PNG identities come from the supplied inspection
record, not a fresh read of the original hosted files. The exact reason
for the omission and the exact hosted ZIP provenance remain unresolved.

| Candidate check | Result |
| --- | --- |
| Version availability | No 1.3.66 entry in the local release history, tags, output inventory, or installed Agent Toolkit cache before the build. |
| ZIP identity | 21,364,311 bytes, SHA-256 `b109e195ffbcc547acc322feebe888d358b4ebfe3388fb3ec0717e5e8d98a9de` |
| Builds | [Build A](../../skills/_bundles/05e4/a/agent-toolkit-1.3.66.plugin.zip) and [build B](../../skills/_bundles/05e4/b/agent-toolkit-1.3.66.plugin.zip) were generated independently and match byte for byte. Both have 192 entries and 12 skills. |
| Package scope | 13 changed members: recap guidance, three host manifests, the bundle inventory, and two sets of release-bound metadata. No executable or source block changed. |
| Publication and promotion | Not applicable. The candidate was not installed, uploaded, published, committed, tagged, merged, pushed, or promoted. |

## Local gates

| Gate | Classification | Evidence |
| --- | --- | --- |
| Ordinary and explicit editable-source delivery | Passed locally | The exact ordinary request is a stimulus in the test data. A source-only ZIP and individual downloads cover both final figures and the required companion asset. Verified links and source-bearing labels are distinct from Word. |
| Explicit publication-only and no generated figures | Passed locally | Word only. Publication-only rejects linked or unlinked supporting files even when private source files exist. |
| Actual delivery set | Passed locally | The [fixture register](../../skills/_bundles/05e4/e3/test_actual_delivery_sets/delivery-register.json) records figure IDs, original scene and asset hashes, render hashes, Word media parts, destinations, links, and outcomes. It includes the incomplete Word-only destination case. |
| Source rejection and preservation | Passed locally | 20 expected source or link refusals covered missing, corrupt, unsafe, incorrect, and unlinked artifacts. The valid Word file stayed unchanged. |
| PNG and Word publication | Passed locally | Genuine Chromium rendered a simple scene and a framed scene with original embedded rasters. Both used an opaque white background and the framed render used the accessible profile. Independent checks covered CRCs, chunk framing and allow list, terminal `IEND`, alpha and hidden RGB, and internally linked byte-exact media. Twelve staged DOCX faults rejected editable PNG, alternate SVG, embedded object, and source ZIP payloads in all three modes. |
| Two-consumer migration | Passed locally | Stale trust was rejected, and stale manifests blocked both consumers before execution. The new manifests allowed reuse of authenticated prior bytes without modifying the prior cache. The loader reused verified warm inputs for the second launch. The [invocations](../../skills/_bundles/05e4/e3/test_release_scope_and_cache_migration/invocations.json) record trust reads and genuine commands and exits. |
| Host mode selection, final downloadable links, and per-launch installed trust retrieval | Unverified | The local test supplies the expected modes as inputs. It inspects real local artifacts and fixture Markdown links but does not exercise hosted instruction following or delivery. The skill has no host hook that intercepts a final response or asserts recipient access. |
| Typography, pagination, full resolution, and final prose binding | Unverified | Package checks do not establish layout or editorial input binding. No new Word visual acceptance was claimed. These items remain separate in the [implementation tracker](./implementation-tracker.md). |

The local gate uses existing publication checks plus file, hash, archive,
and link readback. No new runtime executable, service, or download is part
of the skill. A table is sufficient to compare the modes and observed
results, so this report adds no diagram.

## Regression evidence

The [reproduction record](./task05e4-reproduction.md) lists the commands.
The [acceptance register](../../skills/_bundles/05e4/register.json) records
the test counts, exit codes, and attempt logs. The unchanged tests passed
the two Word publication cases, five sanitizer cases, 39 editorial cases,
and the runnable shared delivery suites.

The full renderer run had 60 passing tests, an opt-in Full skip, and a
sandbox error creating a hard link. The unchanged hard-link and opt-in
native Full checks passed in focused runs. The historical 1.3.61 package
comparison could not run without its exact 1.3.60 ZIP.

The full cross-bundle packaging regression failed because the separate
Matt Pocock upstream source directory was absent. The Agent Toolkit-only
checks passed in a disposable copy that removed only the unrelated Matt
Pocock branch and pointed to the assigned worktree. The original test was
not edited. The deterministic overlay is the candidate, not the ordinary
PowerShell packager's output.

Two initial corrective suite runs exposed mistakes in test assertions about
where helper authentication is logged and how the second launch finds warm
inputs. The final run passed all three corrective methods. The pipeline did
not change to accommodate those assertions.

Use the [proposed hosted follow-up](./hosted-recap-delivery-follow-up.md)
to test ordinary delivery without priming the agent and to test explicit
publication-only delivery separately. Retain each original result without
repairing it. The benchmark remains deferred.
