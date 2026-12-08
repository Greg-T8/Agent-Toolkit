# Task 05D: Local Word recap verification

Agent Toolkit 1.3.65 implements flattened PNGs for every generated
Excalidraw SVG figure in Word recaps. Local renderer, Word media, and delivery
checks passed. Ordinary hosted invocation and exact hosted ZIP provenance
remain unverified. The candidate was not installed, published, or promoted.

## Candidate and provenance

The [candidate ZIP](../../skills/_bundles/task05d/build-a/agent-toolkit-1.3.65.plugin.zip)
and [independent rebuild](../../skills/_bundles/task05d/build-b/agent-toolkit-1.3.65.plugin.zip)
each contain 192 entries and 12 skills. Both are 21,362,620 bytes.
Their exact SHA-256 is
`134dcc6530c4290bd72a67b67152b48cf6ab03bb7b43aeebc4b2c7db3804e84c`.

The assigned worktree was clean at
`16014bbde3f14d4beb5db6296797f0c7de6bd9f1`. Its tree matched the archived
Task 05 checkpoint `b00300825b115d300361e7455477ead984ee2594`. All 157
files and 192 ZIP members in the retained Task 05C snapshot matched the
recorded identities.

The task copied the 14 archived working-tree changes
forward without changing the archive, including both Task 05C files outside
the protected inventory. The [register](../../skills/_bundles/task05d/register.json)
records the resulting dirty-state provenance. The
[Task 05D-only diff](../../skills/_bundles/task05d/task05d.patch) excludes that
carried-forward baseline.

The local 1.3.64 ZIP matches the Task 05 and 05C release evidence. Its compiler
and both trust records also match the retained 05B pins. The installed
plugin cache visible to this session contains 1.3.63, not a live installation
of 1.3.64 or 1.3.65. The 1.3.64 comparison uses the retained installed-record
readback, not a claim of fresh hosted retrieval.

| Packaged resource | Bytes before and after | SHA-256 before and after |
| --- | ---: | --- |
| Excalidraw SVG compiler, 1.5.0 | 80,103 | `f4ceb052364f3e13239b1a8856b85ce262abc9f378f7dad7aedfa944f717eb50` |
| Editorial Style checker, 1.2.1 | 34,604 | `607bd9a55f79244a0e861720bd691b161b0b95782ca9ef9a55cf7e2335a3b0bd` |
| Shared verifier | 10,709 | `dff8fde8d5844f43b1bfc5e8855bc106809141df775882e8cb5a668f024b877e` |
| Shared helper | 15,160 | `8ef60c3ed8624087c9560b018127c46224ca65ed5fdd608d27b34f7f097a2c4e` |
| Full export entry point, Excalidraw 0.18.1 runtime | 2,495 | `29bf10fb189007c8d41f5e25a71a121dfe38a848d875222db8ba81db55bb212a` |
| Lite renderer | 11,902 | `31a6a61770d8d299c3aca3adc85048b12f3e0970e13334da23af232a17c3dc6c` |

Package changes are limited to recap and renderer guidance, the three host
manifests, bundle inventory, and release-bound delivery records. For each
consumer, the build regenerates the installed manifest, trust record, and
independent loader pin. It updates the delivery guide's release and migration
instructions. The consumer blocks, executable members, and Full native runtime
are unchanged. The register lists exact before and after identities.

The local migration test rejected the old trust record. With the new record
but only the old cache, both consumers stopped before execution because their
manifests were stale. After the two current manifests were staged from the
candidate, the genuine verifier ran both consumers. The compiler, checker,
helper, and verifier were eligible for reuse by exact identity. The old
cache's bytes did not change.

## Word and image verification

The representative test uses a DOCX writer and the genuine packaged compiler.
The repository has no local agent recap runner. The tests simulate three
request modes without claiming hosted instruction selection. The local
adapter checks that the policy applies at all recap detail levels. Native or
non-Word modes are outside this contract.

Six genuine Chromium renders covered the unframed overview and framed
architecture figure in ordinary, publication-only, and editable-source
modes. Each used a white background and 3× scale. The architecture export
used the accessible frame profile.

An independent read checked 8-bit RGBA,
CRCs, chunk framing, complete image data, exact `IEND`, and zero RGB at alpha
zero. These white-background renders were fully opaque. Task 05C exercised
the hidden-RGB transform with nonzero hidden samples.

| Figure | Pixels | Word media part | Bytes | SHA-256 in every mode |
| --- | --- | --- | ---: | --- |
| Unframed overview | 552 × 329 | `word/media/image1.png` | 6,266 | `91b14d25155dcd12fa807a558be48b54472e39aee5ce02807c2e55605771108d` |
| Framed architecture | 360 × 240 | `word/media/image2.png` | 2,807 | `c8d689fdafaafbb025d3c4cbc29d3a0b66362d51404f51251e497b3cd86df154` |

Both embedded PNG streams matched the validated images exactly in all
three documents. Each figure had internal relationships and useful alt
text. The DOCX package contained no generated source assets, SVG alternatives,
attachments, OLE objects, or external relationships. Native Word rendered
the publication-only example as [one inspected page](../../skills/_bundles/task05d/page-1.png).
Both figures and captions were visible without clipping. The representative
fixture uses basic Word styles and does not verify hosted layout or theme fidelity.

The separate editable
archives preserved the original scene and asset bytes. The publication-only
mode delivered no source archive. The sources, editable controls, and source
archives in the evidence folder are synthetic and source-bearing. They are
not publication-safe.

Explicit editable exports recovered both source markers and all original
asset streams. The independent pixel comparison found matching dimensions,
alpha, visible RGB, and black and white composites. Pixel probes confirmed
the mirrored color bands, clipped JPEG, and white canvas. Both standalone
PNG modes remained byte-identical to the exact 1.3.64 compiler controls.
The flattened derivative isn't general redaction.

## Negative results and regressions

| Check | Result |
| --- | --- |
| Recap publication boundary | Two integration tests passed. Four injected faults each ran in absent and existing destination states: nonzero renderer exit, missing output, hidden RGB despite an apparent success, and incorrect Word media. No failed attempt published or replaced a document. |
| Task 05C sanitizer | All five unchanged test methods passed, including the six injected sanitizer publication paths. |
| Renderer | Full command exited 1: 60 passed, one hard-link fixture error, and one opt-in native Full skip. The unchanged hard-link case passed on a native rerun. The optional Full comparison also passed on a focused run. That's split-run coverage, not a clean exit for the full command. |
| Delivery regressions | Three 1.3.64, 10 1.3.63, and eight 1.3.62 tests passed. The eight runnable 1.3.61 tests passed. The historical 1.3.61 package comparison requires the unavailable exact 1.3.60 plugin ZIP and did not run. |
| Editorial checker | All 39 unchanged checker cases passed. The genuine authenticated checker also passed the final 300-byte Markdown fixture with zero issues and no advisories. The Markdown title and dated Word title were checked separately; body prose matches. |

Attempt A hit Windows path-length limits before the compiler ran. The test
adapter then used a shorter private runtime path and passed in Attempt B.

Attempt C reproduced an existing checker conflict. Set the Markdown H1 to
`2026-12-08 - Synthetic Publication Recap` to reproduce it. The unchanged
checker exits 1 for the spaced dash. Attempt D used the checked Markdown
heading and verified the dated Word title separately. The checker did not
validate Word layout. Neither the checker nor title guidance changed.

See the [reproduction record](./task05d-reproduction.md) for the exact
commands and per-attempt evidence. The [hosted acceptance prompt](./hosted-flattened-word-recap-prompt.md)
keeps cache migration separate from ordinary invocation.
