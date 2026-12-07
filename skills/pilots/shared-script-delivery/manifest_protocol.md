# Verified Script Delivery: Compact Manifest Recovery

This procedure is for the installed Agent Toolkit `@BUNDLE@` candidate.
It runs the unchanged compiler or checker through the genuine shared
verifier. Trust the selected installed skill resources, not a cache, a
Library record, or a hash printed by a staged executable.

## Select the inputs

1. Read [the compact trust record](release-trust.json) from the current
   installed skill. Check its schema and requested bundle release. If both
   pilot skills are used, confirm their installed records agree. Copy the
   record to the execution tool without substituting values from Library.
2. Set a short private execution root. Probe only the expected release
   metadata and executable paths beneath that root. Check each exact
   file against the installed byte count and SHA-256, including cached
   full manifests and the shared verifier. Run one attempt at a time
   under this root. Do not share it with other processes or place it in an
   import directory. If the root contains links or unexpected files next
   to a consumer, use a fresh private root without deleting prior files.
3. For remaining files, use an authorized Library artifact if the host
   supports raw byte materialization into this execution environment.
   Search for the release cache first. If title search misses, use a
   bounded ZIP-filtered metadata listing for the authorized cache or
   artifact. Do not require a historical filename or item ID. Never read
   unrelated Library contents. Inspect the archive, then read only the
   named members that the installed record can authenticate.
4. If a full manifest is missing or invalid, read the current installed
   `scripts/release-manifest.json` for that skill and stage its exact bytes.
   Independently check it against the compact record. A first install or
   release upgrade may require this extra work even if the executable
   bytes match a prior artifact. Keep verified executable candidates
   while replacing missing manifests. Stage the installed verifier from
   `references/verify-and-run.py.txt` only if no matching copy exists.
5. If a consumer executable is unavailable or invalid, fetch its exact
   installed source or recover indexed blocks. Preserve UTF-8 bytes,
   including final line feeds. A current full manifest is required for
   every route. If installed content cannot be transferred and verified,
   stop before invoking the consumer.

## Authenticate and invoke

Use the [independent bootstrap](manifest-host.md) as trusted execution-tool
code. Do not load the bootstrap from an artifact. It verifies the exact
host helper bytes against the installed record before loading them. Use
`load_host(raw, "@BUNDLE@", root, archive=archive_path, installed=staged_dir)`
to get the helper's functions. Supply only optional locations that exist.
The helper itself can come from the cache, Library, or the installed
`references/manifest-host.py.txt` resource. The first install or upgrade
may require staging that extra resource. Record bootstrap transfer and
helper materialization separately.

The functions below are the matching keys in the namespace returned by
`load_host`. They recheck the current trust record, then authenticate
the unchanged verifier and original full manifest before invoking the
verifier. This requires only the existing Python execution environment.

- If `load_host` cannot authenticate a local helper, try it again with
  the authorized archive or an exact installed helper staged separately.
- Use `collect(raw, "@BUNDLE@", root)` for the local probe. `raw` is the
  fresh installed compact record as bytes. `root` is the private execution
  path. Inspect the returned events and list the missing or rejected files.
- For a supported Library materialization, rerun `collect` with
  `archive=archive_path`. If Library is unavailable, record the reason
  and use the installed fallback. Pass `installed=staged_dir` for any
  exact installed manifests or verifier staged separately from the cache.
  Name staged files by the cache members in the table below.
- Call `run_verified(raw, "@BUNDLE@", skill, root, values, args)` with the
  verified mapping returned by `collect`. Use `excalidraw-svg` or
  `editorial-style` as the skill and the original consumer arguments as
  `args`. Reread the installed record and recheck the inputs for every
  launch. Retain the host gate record and the genuine verifier's JSON
  command, final integrity check, and consumer exit. If the gate refuses
  a launch, record a null consumer command and exit.
- For installed source, supply `source=source_path` for complete text or
  `blocks=block_dir` for indexed files. Name blocks exactly as listed in
  the full manifest. Replace only the failed ordinals when separate reads
  work. If the host exposes only complete text, retry that resource when
  the existing copy cannot be aligned with the block index. Never fill
  missing source by inference.

The host checks the staged manifest before it invokes the verifier.
The verifier validates the block index and every block used in fallback,
checks the complete executable immediately before invoking it, and gives
the compiler the authenticated full manifest as its sidecar. A sidecar
is never a trust source. Cache digests check byte identity against trusted
installed resources. They are not signatures.

## Cache artifact

The format is a versioned ZIP named `agent-toolkit-@BUNDLE@-delivery-cache.zip`.
Its executable and metadata members have these exact names:

| Role | Cache member |
| --- | --- |
| Compiler manifest | `manifests/excalidraw-svg/release-manifest.json` |
| Checker manifest | `manifests/editorial-style/release-manifest.json` |
| Compiler | `verified/excalidraw-svg/render_scene.py` |
| Checker | `verified/editorial-style/editorial_check.py` |
| Shared verifier | `evidence/verify-and-run.py.txt` |
| Authenticated host helper | `evidence/manifest-host.py.txt` |

Do not include the trust record, user data, test outputs, or logs in a new
cache. The reader can use matching members from an authorized diagnostic
ZIP using these same names. It checks all member metadata for unsafe paths,
special files, duplicate names, unsupported compression, and size limits.
It reads only needed members and does not extract a directory tree.
The current installed record decides whether each member can be reused.

The helper allows a populated cache to avoid staging its full source as
well as the manifests. A prior cache without the helper can still supply
matching members after the installed helper is staged and authenticated.

If authorized to create a cache artifact, call
`create_cache(raw, "@BUNDLE@", values, output)` with all six verified
current byte strings and a new output `Path` with the release cache name.
After fallback, use `collect` again to verify the recovered script from
the private cache, not the staged source. Creation does not establish that
the host saves or exposes the ZIP
to a later conversation. Use only supported artifact and Library
operations. Do not require an upload, attachment, or persistent local disk
across conversations. If discovery or direct byte materialization is
unsupported, report that limit and use installed resources.
