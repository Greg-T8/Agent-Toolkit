# Verified Script Delivery: Independent Loader

Use this procedure to run Excalidraw SVG or the editorial checker from the
installed Agent Toolkit `@BUNDLE@` pilot. Select the intended installed
release before reading any cache. Never take the loader or trust record from
Library, a tool-generated hash, or a previous conversation.

## Select a route

1. Read [the installed loader](manifest-host.md) once per execution
   environment. Run its exact Python block with a trusted interpreter and
   standard-library import environment. It pins this release and the complete
   installed trust record. You can keep the loader in that environment for
   subsequent launches. Inline code still counts as transfer.
2. Before each launch, read [the current installed record](release-trust.json)
   as exact UTF-8 bytes, including its final line feed. If both skills are in
   use, confirm that their installed records agree. Reuse a staged copy only
   after a fresh installed read matches it. Do not rewrite matching bytes.
3. Use an absolute path beneath a trusted parent for a private execution
   root. Run one launch at a time. Do not share the root or put it on the
   interpreter's import path. If a path contains links, reparse points,
   special files, or unexpected executable neighbors, switch to a fresh
   private root without deleting the old one.
4. If the local cache is missing inputs, look for the exact authorized
   `agent-toolkit-@BUNDLE@-delivery-cache.zip` filename in Library. If search
   misses, use ZIP-filtered metadata listing and paginate within a fixed
   budget of up to three pages per release. Record any host-imposed lower
   limit. Select one exact release-compatible artifact using its reported
   filename and available provenance. Do not download unrelated or
   ambiguous archives to inspect them. If current lookup fails and migration
   is authorized, apply the same lookup to one prior release.

If the host cannot list or materialize the authorized archive as raw bytes,
record that limit. Use installed resources without a manual attachment or
runtime download.

Stage exact installed resources, not recalled content. Start with the
missing host helper, manifests, or verifier. Use the exact cache member
paths in the table to stage them separately. Use installed source or indexed
blocks only for consumers that lack a verified copy. Stop if an exact
fallback cannot be verified.

## Authenticate and invoke

Call `load_host(raw, "@BUNDLE@", root, archive=archive_path, installed=staged_dir)`.
Pass `Path` objects for available locations and exact installed record
bytes as `raw`. Omit unavailable locations.

The loader checks this release and the record digest, then checks the selected
helper's complete byte count and SHA-256. It compiles those same in-memory
bytes. Do not retry by loading an archive prefix, running a cached file, or
dropping an integrity check.

Use the matching keys in the returned namespace:

- Call `launch(raw, "@BUNDLE@", skill, root, args, archive=archive_path, installed=staged_dir)`
  when all inputs are present. Select `excalidraw-svg` or `editorial-style` and
  pass the original consumer arguments. To avoid a separate tool round trip,
  call it in the same instrumented action as `load_host`.
- For a diagnostic or incremental fallback, call
  `collect(raw, "@BUNDLE@", root, archive=archive_path, installed=staged_dir)`.
  Inspect the recorded local, Library, and installed results. Pass the verified
  mapping to `run_verified(raw, "@BUNDLE@", skill, root, values, args)`.
- Both invocation functions accept `source=source_path` for exact installed
  source or `blocks=block_dir` for indexed source. Use the names in the
  installed full manifest. Replace only rejected ordinals when indexed reads
  are available. Do not infer missing text.

The loader checks allowlisted ZIP paths, duplicate names, special-file flags,
compression, encryption, and size bounds before reading the helper member.
It reads a bounded archive snapshot and only the exact named member, with
Python's ZIP cyclic redundancy check (CRC). The authenticated helper uses the
same inspected snapshot for the initial selection, avoiding a second read.

The authenticated helper checks the full installed-record schema and
authenticates each resource before use. The unchanged verifier checks the full manifest,
the block index, each recovered block, and the final executable before
invoking the consumer. The compiler sidecar is output metadata, not a trust
source.

Record the loader result, host gate, genuine verifier command, final integrity
check, and exit code. If the gate blocks, record a null consumer command
and exit code.

The record pin detects a wrong release or changed bytes. It does not sign
the archive or establish fresh host retrieval cryptographically. Correct
installed-source selection and exact record retrieval are host-mediated.
Never reuse a historical record in place of that retrieval.

## Cache contract and migration

A dedicated ZIP may contain only these exact paths. Missing members require
a verified fallback. Diagnostic ZIPs with extra files are not delivery
inputs.

| Role | Cache member |
| --- | --- |
| Compiler manifest | `manifests/excalidraw-svg/release-manifest.json` |
| Checker manifest | `manifests/editorial-style/release-manifest.json` |
| Compiler | `verified/excalidraw-svg/render_scene.py` |
| Checker | `verified/editorial-style/editorial_check.py` |
| Shared verifier | `evidence/verify-and-run.py.txt` |
| Host helper | `evidence/manifest-host.py.txt` |

Only after the installed identities match may a prior artifact supply
individual resources. A 1.3.62 dedicated cache can supply the compiler,
checker, and verifier if their exact bytes match. It cannot supply either
current manifest or the current helper. Stage those three resources from the
current installation before invoking either consumer. Do not relabel or
modify the prior cache.

After both consumers are recovered, collect their resources again from the
private cache. If authorized to retain all six verified resources, call
`create_cache(raw, "@BUNDLE@", values, output)` with a new output `Path`
named `agent-toolkit-@BUNDLE@-delivery-cache.zip`. Do not include the trust
record, outputs, user data, or logs. Archive creation does not prove that
the host displays it in Library in another conversation. Record that
separate discovery and byte-materialization result when it occurs.
