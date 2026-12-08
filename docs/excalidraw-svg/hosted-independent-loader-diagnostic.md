# Task 04G: Verify the independent loader in ChatGPT

Use an installed Agent Toolkit 1.3.63 candidate in a fresh ChatGPT
conversation without user attachments. The goal is to verify the
independent loader with a compatible populated Library cache. Do not run
the five-session benchmark or infer production acceptance.

## Prepare the cache separately

If an authorized `agent-toolkit-1.3.63-delivery-cache.zip` is already in
Library, start with the next section. If it is not, use a separate
conversation to initialize or migrate it. Read the installed delivery guide,
loader, and trust record.

For migration, an authorized 1.3.62 dedicated
cache can supply the compiler, checker, and verifier after exact identity
checks. Retrieve the current manifests and helper from the installed
skills. Do not change the old cache or reuse its release identity. If
prior cache materialization is unsupported, use verified installed
resources instead.

Run both consumers, collect all six verified resources,
and retain the dedicated 1.3.63 cache only using the host's supported
artifact operation. Record this run as `initialization` or `migration`.
Do not include it in steady-state timing.

## Run one compatible-cache check

Copy this section as the task for the fresh conversation:

1. Start the first instrumented clock before discovery or installed-resource
   reads, if possible. Record the clock source, earliest checkpoint,
   and anything already elapsed or excluded. Use the same clock for
   end-to-end checkpoints. Record unavailable values as null.
2. Read the installed 1.3.63 delivery guide and loader. Start with a fresh
   private execution root. Search for the exact authorized
   `agent-toolkit-1.3.63-delivery-cache.zip`. If filename search misses,
   list ZIP metadata over at most three pages. Select an exact, authorized
   match before materializing its raw ZIP bytes once. Do not materialize
   unrelated ZIPs.

   Report the discovery path, pagination, byte count, and archive SHA-256.
   If lookup or raw materialization fails, report the
   compatible-cache check as blocked. Report any installed fallback
   separately rather than including it in steady state.
3. Retrieve the exact installed trust record before each launch. Compare
   the skill records if both are in use. Check that each fresh installed
   read agrees with any bytes already staged. Preserve its final line
   feed. Load the installed Python block once in the tool environment
   where possible. Count every model-mediated read or retransmission,
   including inline calls, even if nothing is written to a file.
4. In one instrumented action containing the installed loader call and
   authenticated invocation, run Excalidraw SVG against the fixture in
   the next section with `--svg` and `--png`. Use the installed SVG skill's
   supported Chromium PNG path. Do not download software or silently
   switch backends. Use the genuine verifier's command, resource checks,
   final integrity check, and exit code as evidence. Record first
   successful SVG/PNG completion and time to first useful output.
5. Repeat the fresh-record check and run the real editorial checker on the
   clean Markdown fixture. Record exit 0, zero enforced issues, zero
   advisory notes, the verifier evidence, and time to its first success.
   For both consumers, capture independent helper authentication and
   complete resource authentication checkpoints. Record all six exact
   installed and observed identities. Confirm that no cached resource
   or full manifest was transcribed.
6. Run both consumers again in the same private root after fresh installed
   record reads, without supplying the Library ZIP. Compare cold and
   warm SVG and PNG bytes, check both exit codes, and record any extra
   executable bytes staged. Keep the warm interval separate.
7. Report using the [timing schema](./independent-loader-timing.schema.json).
   Stop the useful-output clock before diagnostic packaging. Put any
   fixture retries, errors, later evidence exports, and report completion
   on the timeline. If a test produces a rejection, use a separate
   `negative_probe` record and a separate root. Never fold expected
   security rejections into ordinary execution timings.

### Invocation shape

After loading the installed Python block, use this invocation shape for each
cold consumer. Set `raw` to the exact installed record bytes, `root` to the
private execution path, and `archive` to the materialized ZIP path. Set
`skill` to the installed skill name and `args` to its original arguments:

```python
# Authenticate the helper and invoke the requested consumer in the same action.
host = load_host(raw, "1.3.63", root, archive=archive)
status = host["launch"](raw, "1.3.63", skill, root, args, archive=archive)
```

For warm reuse, omit `archive` from both calls. Retrieve the installed
record again before every launch. Count the bytes of these calls and any
other execution text actually transferred.

### Fixed fixtures

Save this JSON as `scene.excalidraw` and use the same bytes for cold and
warm rendering:

```json
{
  "type": "excalidraw",
  "elements": [
    {
      "id": "card",
      "type": "rectangle",
      "x": 0,
      "y": 0,
      "width": 80,
      "height": 40,
      "strokeColor": "#1e1e1e",
      "backgroundColor": "#a5d8ff",
      "fillStyle": "solid"
    }
  ],
  "appState": {},
  "files": {}
}
```

Save this text as `draft.md`:

```markdown
# Pilot Draft

The pilot passed.
```

Keep source fixture, SVG, and PNG digests. Do not compare these run times
with a historical diagnostic unless clocks, fixture, backend, source
retrieval, and exclusions match. Report whether the run demonstrated
capability, not whether it demonstrated a speedup.

## Later repeatability gate

Only after one compatible-cache run passes, perform five independent
attachment-free conversations with the same candidate, dedicated cache,
fixture bytes, backend, clock boundaries, search page limit, and warm
sequence. Count blocked runs and retries rather than replacing them.

Report first-attempt success, the transfer distribution, and warm results.
Report the median and range for useful-output and both-consumers checkpoints.
Keep initialization, migration, diagnostics, and packaging separate.
Production acceptance is a later decision.
