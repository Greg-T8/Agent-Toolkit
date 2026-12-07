# Hosted Manifest Delivery Diagnostic

Run Task 04C against an installed Agent Toolkit 1.3.62 pilot. This is one
diagnostic, not the five-session production benchmark. Keep 1.3.60 as the
accepted Word publication baseline. Use supported installed-resource and
Library interfaces only. Do not attach files, download code, install
anything, or use external infrastructure.

I authorize discovery and retrieval of the exact Agent Toolkit pilot cache
or prior pilot diagnostic ZIP and creation and supported retention of the
new release cache only. Do not search unrelated artifacts or include user
inputs, test outputs, or diagnostic logs in the release cache.

## Clock and trust setup

Before the first discovery operation in each phase, take a host-clock
timestamp. Use the [timing schema](./manifest-delivery-timing.schema.json).
If an interval spans tools without a comparable clock, report its measured
boundary or leave it null. Separate service durations from elapsed time
including orchestration.

Read `references/release-trust.json` from the installed pilot. Confirm
both installed copies agree. Record the schema, release, resource paths,
and byte count of the unique record. Do not obtain the trust record from
Library.

Use `references/script-delivery.md` and its linked installed bootstrap.
Do not obtain the bootstrap from Library. Record its tool-input bytes and elapsed staging
separately from the compact metadata. Do not count repeated copies of the
same record as unique bytes. Report total bytes staged as well.

## Phase 1: First cache for the candidate

Start in a clean execution environment. Probe only the specified private
cache root.

Look for an authorized previous artifact if available. Use a
bounded ZIP-filtered metadata listing if filename search misses. Do not
hardcode an old artifact name, require an item ID, or read unrelated
files. Continue with installed resources if Library is unavailable.

Use the actual installed bootstrap and helper. When the helper or a
full manifest is missing or stale, stage its exact installed bytes and
record that as first-delivery cost. Reuse unchanged old executable bytes
only if the current trust record authorizes them. Do not substitute old
manifest bytes, abbreviated manifests, or values reconstructed from the
trust record. If a consumer executable is missing, use installed source
or independently readable blocks and keep all integrity checks.

Run both consumers after verifying the actual helper, verifier, full
manifests, and executable candidates.

Use the verified outputs and current full manifests to generate the release
cache. Include only the six allowlisted members from the installed procedure.
Record how the resulting artifact
was retained and its SHA-256. If the host cannot save or expose it
without an attachment, record Phase 2 as blocked. Do not upload it as a
workaround.

## Phase 2: Fresh recovery from that cache

Start one fresh conversation with an empty private execution root. Read
the installed trust record and bootstrap again. Discover the new
authorized cache using supported Library metadata, then materialize
its raw bytes. If title search does not find it, try a bounded
ZIP-filtered metadata listing. Inspect the archive and read only
required members.

Independently verify the exact current complete manifests, helper,
verifier, and both consumers. Do not read or stage full installed manifests
if their Library copies match. Report a fallback as such if needed. Record
the elapsed time from before discovery to both executable identities
verified, to all six inputs verified, and to both consumers executed.
Record each consumer's execution time separately.

Use the scene below for both cold and warm diagram checks. Render SVG with
`--svg`. If the installed Chromium backend is available, render PNG with
`--png` and specify the browser with `--browser`. Keep everything except the
output paths unchanged. Compare the exact output hashes and check for the
rectangle's fill color.

```json
{
  "type": "excalidraw",
  "elements": [{
    "id": "card", "type": "rectangle", "x": 0, "y": 0,
    "width": 80, "height": 40, "strokeColor": "#1e1e1e",
    "backgroundColor": "#a5d8ff", "fillStyle": "solid"
  }],
  "appState": {}, "files": {}
}
```

Run the checker on these fixtures:

| Fixture | Draft body beneath `# Pilot Draft` | Expected |
| --- | --- | --- |
| Clean | `The pilot passed.` | Exit 0, no findings |
| Enforced | `This test — not a clean draft.` | Exit 1, one enforced issue |
| Advisory | `The test simply checks one input.` | Exit 0, one advisory note |

In the same execution environment, rerun both clean cases with no Library
calls or executable staging. Fetch the installed record and recheck the
local full manifests and executables. Record final independent SHA-256
verification and the verifier's actual argument vectors, exits, and
delivery paths.

Use a separate untimed probe with a corrupted full
manifest or executable. Require no consumer invocation until verified
fallback succeeds. Never overwrite the evidence archive.

## Disposition

Report a verdict for bootstrapping, cache persistence, discovery and
materialization, manifest verification, both consumer executions, and
warm reuse. The populated-cache targets are zero executable and full
manifest transcription, at most 2 KiB of unique compact metadata
staged, zero unverified execution, and zero further executable staging
on warm runs. Report bootstrap code transfer separately, including
retries, and count any attempted unverified invocation. A missing operation
is unverified or blocked, not simulated
success. One completed diagnostic does not establish repeatability.

The Task 04B materialization and extraction intervals total about
276 ms, but they are not an end-to-end benchmark. Compare the new
orchestration-inclusive intervals only where the recorded boundaries
match. Do not promote or publish the candidate.
