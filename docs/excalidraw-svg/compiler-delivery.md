# Excalidraw SVG Compiler Delivery Evaluation

Keep one executable and one entry point for now. Make staging deterministic
before changing how the runtime is packaged. Organize readable repository
source into modules when their interfaces and tests justify the split.
Generate a single verified text distribution at build time if the source is
split. Separately retrieved executable modules are not the first choice.
This recommendation does not authorize or implement a delivery refactor.

## What changed

Compiler size more than doubled between Agent Toolkit 1.3.51 and 1.3.57.
The latest release added 12,679 bytes, or 29.6%, over 1.3.55.

| Agent Toolkit | Compiler bytes |
| --- | ---: |
| 1.3.51 | 24,703 |
| 1.3.52 | 35,631 |
| 1.3.53 | 36,869 |
| 1.3.55 | 42,894 |
| 1.3.57 | 55,573 |
| 1.3.58 | 62,244 |
| 1.3.59 | 65,905 |

The recurring failure is byte reconstruction, not a demonstrated host size
limit. In 1.3.55, the first staged copy had the correct size but wrong
line-break placement. In 1.3.57, a 13 ms resource read returned text rather
than a directly executable file. The initial 55,573-byte copy again had
the correct size but wrong line breaks. An incomplete correction also
failed the hash check. The third hash-checked copy passed. A separate
correction assertion produced no write. The elapsed time from the first
recorded write to verification was 188.879 seconds. Exact end-to-end time
is unknown because initial retrieval was not timestamped. The
[acceptance record](./acceptance-record.md) separates this from rendering.

The 1.3.0 Word recap retrieved a fresh manifest and reverified the
existing 55,573-byte compiler before using it for two successful renders.
It required zero additional staging attempts. This is warm-reuse
evidence, not a new cold first-pass staging measurement. Keep one
distributed compiler while collecting cold-start evidence.

The 1.3.58 hosted frame test needed two attempts and at least 243.68
seconds from manifest-file creation to the verified compiler. The first
copy had the correct byte count and canonical LF but moved a line break
within a canvas rectangle. It failed SHA-256 and did not run. The initial
retrieval start was not instrumented. This cold-stage lower bound is not
directly comparable to the 1.3.57 first-write timing.

## Block verification pilot

Keep one readable final executable and the trusted whole-file manifest.
First test direct byte transfer if the host supports it. In parallel,
build an optional manifest index from the exact distributed LF bytes.
Record each block's ordinal, byte offset, byte count, source line range,
and SHA-256. Start with complete-line blocks of about 25 lines. Hash
blocks as bytes, including their line endings. Store release identity and
the full-file digest alongside the index. Reject gaps, overlaps,
duplicate blocks, extra bytes, and mismatched release identities.

The local pilot recreated the exact failed 1.3.58 artifact, including
its recorded SHA-256, by moving the observed line break. A 50-block
index found one mismatch. Replacing only that 1,220-byte block restored
the correct 62,244-byte file. This proves the integrity and repair
mechanism for that reflow. It does not prove the host offers a reliable
range fetch or improve the measured hosted duration.

1. Independently verify the whole-file SHA-256 before execution, even if
   every block check passes. If blocks stage separately, concatenate
   verified bytes by ordinal without inserting or changing line endings.
2. If the resource reader supports verified range retrieval, retry only
   a mismatched block. If it does not, test separately addressable plain
   text blocks during staging while still running one assembled compiler.
   Never use part of a mismatched compiler to perform its own repair.
3. Compare fresh starts across single-resource copying, direct transfer
   where available, and indexed repair. Capture time from the first
   retrieval call through final SHA-256 verification: median and slowest
   run, first-attempt success, retries, resource calls, and bytes retrieved.
   Log warm verified reuse and render time separately.
4. Evaluate a compact generated text distribution only if measured
   transfer size dominates. Keep authoring source readable, preserve
   useful diagnostics and source mapping, and verify the exact generated
   entry point against the regression suite. Do not substitute encoded
   binaries or opaque model-reconstructed payloads.

No delivery architecture changes are part of the bounds correction.
Choose a new staging format only after a hosted comparison shows fewer
retries or shorter cold staging without weakening integrity.

A local, static size estimate removed blank lines and standalone comments
outside string literals from the archived compiler. That variant saved
2,275 bytes (4.1%) and produced the same Python abstract syntax tree
ignoring source locations. This was not an execution or shipping test.
Layout-only trimming is too small to justify making tracebacks harder to
read on its own.

## Compare delivery options

| Option | Retrieval and staging | Integrity and debugging | Recommendation |
| --- | --- | --- | --- |
| Current single executable with exact transfer | One compiler resource plus the manifest. Use direct bytes when the host exposes them, or a lossless tool-to-executor text handoff without model transcription. | Lowest cost; one final digest and direct line mapping. Direct handoff availability is unverified in the hosted reader. | First choice when the host exposes a byte-preserving path. |
| Independently retrievable text sections assembled into the same executable | More resource reads; smaller repair scope. Compare a single resource with a release-generated chunk index against fixed, separately retrievable text sections. | Per-section byte counts, offsets, and digests before assembly; full-file digest before execution. No new import graph. | Benchmark against the same release bytes if direct transfer is unavailable. |
| Readable source modules with a deterministic single distribution | Can retain one resource and one entry point. Modular authoring alone saves no staging bytes. | Independent build-time module digests and tests; generated line map and final hash. Build logic and packaging need tests. | Preferred architecture if image, validation, or geometry boundaries warrant modular authoring. |
| Compact generated text | Removes measured redundancy without shortening or minifying repository source. Byte savings may not repay build complexity. | Keep useful diagnostics, assertions, error messages, and source mapping; verify behavior, not only syntax. | Prefer removing duplicated shipped logic over identifier minification or broad docstring removal. Benchmark before selecting. |
| Verified core with separately staged optional modules | A simple invocation can stage fewer bytes only if the host fetches the requested closure. Image-bearing or metadata-enabled runs may need most of the code anyway. | More reads, version-pairing risks, stale imports, and harder support. Each executable file and the whole requested closure require independent verification. | Defer. Consider only for genuinely optional capabilities after measured gains. Asset checks and required render validation must never be optional. |

Exclude encoded binary delivery, runtime package downloads, and model-driven
binary reconstruction. Source packers must not emit encrypted blobs, Python
bytecode, or an encoded archive to be retyped in the host.

## Stage and verify deterministically

1. Read the trusted installed manifest first. Pin release versions, resource
   paths, byte counts, and SHA-256 digests. Derive release output using
   UTF-8 and a declared newline policy before hashing. Do not apply newline
   conversion, trimming, indentation repair, or a final-newline rewrite
   after staging begins.
2. Prefer direct bytes or a lossless tool handoff. If neither is available,
   use release-defined text sections at literal byte boundaries, with
   offsets, lengths, digests, and order recorded in the manifest. Stage
   into an isolated directory. Verify sections before concatenating
   byte-for-byte; do not insert separators.
3. Independently verify the final expected path, byte count, and digest
   before executing or importing anything. Then retain the compiler's
   existing startup verification. Stop on mismatch. Retrieve the failed
   section or resource from the same installed release. Do not regenerate
   a manifest from suspect bytes. Release integrity is not publisher
   authentication.
4. For a future build, inventory readable source modules in deterministic
   order, with individual digests, canonical paths, and dependency edges.
   Pin the build tool version and omit timestamps and absolute paths from
   output. Require byte-identical builds across clean environments and map
   generated traceback lines to source. Test both source boundaries and
   the exact generated executable. If runtime modules are ever shipped,
   verify the full requested closure before the launcher runs. Reject
   undeclared or path-escaping modules, stale bytecode, and ambient import
   shadowing.

## Benchmark and decision points

Run a fresh-session comparison with identical 1.3.57 compiler bytes and
the same host class. Compare raw or lossless text transfer, the existing
single-resource path, and fixed hashed sections if the resource API
supports them. Compare a compact build only after equivalence checks; it
is a different byte stream. Use repeated cold sessions per option and a
verified warm reuse check. Keep the experiment independent of the Word gate.

Record whether the host exposes raw bytes, resource calls and bytes,
first-pass digest success, failures recovered by chunk, and time spent
retrieving, writing, hashing, and repairing. Record cold median and tail
staging times, sample counts, and execution time separately. Use
focused mismatch cases for truncation, line endings, wrong order, missing
sections, and release mixing. No mismatch may execute. Require full
regression parity, including the accepted Word path, before changing the
shipping architecture.

Keep one runtime executable if deterministic staging closes the reliability
gap. Adopt source modules and deterministic generation if they improve
maintenance and debugging without a staging penalty. Adopt multiple
runtime artifacts only if measured cold-start and repair improvements
outweigh extra retrievals, import risks, and support cost. No hosted
comparison was run for this evaluation.
