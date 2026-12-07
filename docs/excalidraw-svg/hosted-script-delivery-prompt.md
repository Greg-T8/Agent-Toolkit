# Hosted Script Delivery Acceptance Prompt

Test the local Agent Toolkit 1.3.61 delivery pilot, not a renderer release.
Excalidraw SVG 1.4.0 and the editorial checker 1.2.1 must run exactly as
distributed. The accepted production baseline remains Agent Toolkit 1.3.60.
Do not merge, tag, publish, or infer acceptance from local test results.

## Start with a capability check

Install the supplied candidate as a plugin before opening the test chats.
Use only installed skill resources, supported host operations, and the
execution environment's existing Python. Do not pass the plugin ZIP or
scripts into the conversation as attachments. Do not use an attachment
fallback, network requests, dependency installation, external services,
or MCP.

For each skill, read `references/script-delivery.md` and
`scripts/release-manifest.json` from the installed version. Record the
actual resource locator, tool, and outcome. Run this check in a separate
chat to avoid warming the cold benchmark.

Establish whether the reader exposes original bytes, complete text, or
independently retrievable `scripts/delivery/block-NNN.txt` resources.
A listed path does not prove
its contents are readable. Record a successful read of a named block and
its matching digest before marking independent block access as available.

Use the installed guide's verifier and independently check its bytes
against the digest and count in that guide. Before every consumer run,
independently check the exact final file against the **current installed**
manifest. Report the expected and measured byte counts and SHA-256 values.
Do not rely on the compiler's own startup check or on a hash computed from
the candidate without a trusted expected value.

## Run the cold and warm cases

1. Start five fresh conversations with clean execution filesystems and no
   preexisting Library artifact for the pilot scripts. Do not look in or use
   Library for these cases. Verify the cache is empty when each test starts.
   If you cannot establish a required precondition, mark that sample
   unverified. Start the end-to-end clock before the first resource lookup.
2. In each conversation, run the verified compiler on a small Excalidraw
   scene with one filled rectangle at `(0, 0)`, width 80, and height 40.
   Use a local scene JSON with `type` set to `excalidraw`, an empty
   `files` object, and `appState` set to an empty object. Pass the scene
   path and `--svg` with an output path to the compiler. Check that the
   output is a parseable SVG with the expected rectangle fill. Do not
   substitute a different renderer or count `--help` as rendering.
3. Run the verified checker on a draft containing `# Pilot Draft`, a
   blank line, and `The delivery check passed.`, ending in LF. Expect
   exit 0. Run it again on a draft with an em dash in a sentence outside
   a code block. Expect exit 1 and the corresponding enforced finding.
4. In the same execution environment, rerun both clean cases. Read the
   current installed manifest again, verify the cached executable, and
   use no script or verifier retranscription. Check the returned
   `warm_cache` path and actual exit codes. Treat an environment reused
   across two tool calls as warm only if it contains the same cache.

## Run the separate recovery cases

- **Indexed repair:** Outside timed cold trials, use a private copy of the
  staged resources and corrupt one block of each consumer. Require a
  blocked invocation with the expected failed ordinal and no consumer
  exit code. Fetch only the affected block from the installed resource,
  verify the complete reconstructed executable, and rerun the real
  consumer. Capture bytes retransmitted and elapsed recovery time. If the
  reader only supports complete text, test the full-resource retry and
  label targeted retrieval unverified.
- **Library recovery:** With explicit authorization for the exact prior
  generated artifact, start a different fresh conversation with an empty
  cache. Use a documented host operation to retrieve and materialize that
  artifact without attaching it. Name the operation and its availability.
  If the artifact is a ZIP, extract only the named script member.

  Verify against the current installed manifest, then run both real
  consumers. Record retrieval/materialization, extraction, and integrity
  checks separately. If Library is unavailable or only one consumer has a
  suitable artifact, report that limitation per consumer. Do not save a
  new artifact or search unrelated files.

## Report measurements and the verdict

Return one record per consumer and trial. Use milliseconds on a monotonic
clock where possible. Keep an unmeasured field null, not zero. Report the
machine and host, installed bundle and skill versions, Python version,
trial ID, filesystem freshness, source size, and delivery path.

Include
resource discovery, installed metadata retrieval, verifier transfer and
verification, full-text and block reads, Library retrieval/materialization,
archive extraction, transcription/staging, recovery, block and whole-file
verification, execution, and actual end-to-end duration. For source transfer,
report bytes per attempt, total retransmitted source bytes, attempt count,
first-pass hash success, and failed block ordinals. Report the full argument
vector, working directory, exit code, verification verdict, and output
checks. If verification blocks execution, return a null consumer command
and exit code.

Use these comparison rules:

- Count the actual interval from before discovery to the consumer exit as
  end to end. The cold staging interval starts at the first staging
  transfer and ends at successful whole-file verification, including retry
  and recovery waits. State the observed boundaries for every timing.
- Use a separately collected, comparable 1.3.60 cold staging median with
  the same compiler bytes, host, model, timing boundaries, and cache
  conditions to evaluate a 50% median reduction. The reported 288.752 s
  is a single historical first-write-to-verification observation across
  three attempts, not a median or an end-to-end duration.

  Treat the 238.031 s initial attempt, 8 ms resource read, and
  0.181 ms final hash check as historical reference. The same applies to
  the 5.3 ms extraction and check (excluding Library retrieval) and
  84.775 s checker staging.
- Target verified first-pass staging in five fresh sessions for each
  consumer, zero unverified executions, and zero retranscription on
  verified warm reuse. Show individual trials, sample size, median, and
  slowest cold staging result. Report recovery benefits separately.
- Mark each result passed, failed, unverified, or blocked. A local
  simulation, successful hash of the wrong release, or a table of
  estimated timings cannot pass a hosted gate. If transcription still
  dominates, recommend a separate compact-text experiment and do not
  promote this pilot on speed claims.
