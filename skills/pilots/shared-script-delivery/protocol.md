# Verified Script Delivery

Use this procedure for the installed Agent Toolkit `@BUNDLE@` pilot,
`@SKILL@` `@SKILL_VERSION@`. It runs the unchanged `@SCRIPT@` with the
execution environment's existing Python. The installed skill resources are
the trust root. Their hashes check transfer integrity, not publisher identity.

## Choose the delivery path

1. Read `scripts/release-manifest.json` directly from this installed skill
   for each invocation. Materialize it separately from the cache. Never take
   the expected hash from the staged script, an archive recovered from Library,
   or a manifest found beside the staged copy. Confirm the installed bundle,
   skill version, and script path before proceeding.
2. Check the execution filesystem first. The verifier uses a private cache
   keyed by bundle version, skill name, and script digest. A matching entry
   needs no source read or transcription.
3. If the cache fails, try Library only with authorization for a specific
   previously generated artifact. Use the host's supported Library picker
   or explicit retrieval capability only if it can materialize bytes in
   this execution environment without an attachment. For a known ZIP,
   read only the named script member with Python's `zipfile.ZipFile.read`;
   do not extract the archive or trust its manifest. Provide the resulting
   file as `--library-file`. If Library cannot supply bytes by a supported
   route, record it as unavailable and continue. Do not search other user
   files or save any new artifact to Library without authorization.
4. If neither path verifies, read the installed script as complete text
   if the host exposes it losslessly, then stage it as `--source`. When the
   reader exposes independent block resources, stage those instead with
   `--blocks`. Confirm actual resource reads, not just that the install
   contains the files. Copy each payload as exact UTF-8 bytes, without tool
   wrappers, BOM, CR, indentation changes, or trimming any whitespace.
   If direct byte transfer is unavailable, record text staging as such.
   If no supported transfer works, stop and report the missing capability.

The block index gives the ordinal, zero-based byte offset, byte count, SHA-256,
inclusive one-based line range, and skill-relative resource path. The build
splits the distributed source after every 64 LF-terminated lines. Every
block keeps its last LF, including the last source block. Concatenate in
ordinal order, with no separator. Always verify the assembled byte count
and SHA-256 independently before execution.

If the verifier reports failed ordinals, replace only those staged block
files when the reader can fetch them separately. Name them exactly as in
the index and supply their directory with `--blocks`; combine it with the
existing `--source` if healthy blocks came from complete text. If a complete
text copy has the wrong number of lines, the verifier cannot use its line
ranges: supply all blocks or re-read the complete source. If independent
blocks aren't readable, retry complete text and report the full transfer.
Do not infer or synthesize missing source.

## Check the verifier and run

Read `references/verify-and-run.py.txt` from this installed skill and
materialize it in the execution environment. Its expected identity is
**@VERIFIER_BYTES@ bytes** and SHA-256
`@VERIFIER_HASH@`. The loader below is an inspectable standard-library
snippet. It checks the exact bytes it loads and needs no other script.
This does not bridge separate tool environments: use only transfers the
host actually supports. Count verifier retrieval, transfer, and
verification in the measured run if performed. Reuse a cached verifier
only after the same check against the installed guide.

In the execution tool, set `bootstrap` to the materialized verifier path,
`manifest` to the separately materialized installed manifest, and
`cache` to a short, private cache path used only by this protocol. Set
`delivery_options` to an empty list for a warm probe, or provide pairs
such as `["--source", "/path/to/staged-source"]`. Set `consumer_args`
to the arguments for `@SCRIPT@`. Run the following in an existing Python
execution tool that permits the verifier to start a child process:

```python
# Verify the loader input before running any staged code.
import hashlib
import sys
from pathlib import Path

payload = Path(bootstrap).read_bytes()
if (len(payload), hashlib.sha256(payload).hexdigest()) != (
    @VERIFIER_BYTES@, "@VERIFIER_HASH@"
):
    raise SystemExit("Verifier integrity mismatch; no consumer command ran")
sys.argv = [
    str(bootstrap), str(manifest), "@BUNDLE@", "@SKILL@", "@SKILL_VERSION@",
    str(cache), *delivery_options, "--", *consumer_args,
]
exec(compile(payload, str(bootstrap), "exec"), {"__name__": "__main__"})
```

The verifier prints a JSON attempt record to standard error. It records path
checks, failed block ordinals, cache publication, whole-file verification,
the actual argument vector, the working directory, and the consumer exit
code. A blocked attempt records a null command and exit code. Its own
exit code is 2 on a verification or staging error; distinguish that from
a consumer exit by reading the JSON record. The compiler also requires its
sidecar, which the verifier supplies from the independently read manifest.
Keep the cache private: do not run parallel jobs that modify it outside
this protocol. The verifier publishes only verified replacements and
rehashes the file immediately before every invocation.

Record host discovery, retrieval or materialization, transfer to execution,
and recovery separately. The verifier measures local work only. Zero
transcription means no script or verifier text was staged into execution
for that invocation, not that manifest reads or hashing were free.
