# Script Delivery Benchmark Schema

Record one JSON object per consumer and trial. Use one monotonic clock
for the outer trial when possible. Report units as milliseconds and
bytes. Use `null` if a value cannot be measured and `0` only if the
operation is known not to have occurred or the measured value is zero.

| Field | Meaning |
| --- | --- |
| `trial_id`, `environment_id`, `case` | Identifiers for the trial and execution filesystem. Cases: `cold`, `warm`, `library`, `indexed_repair`, `full_retry`, or `baseline`. |
| `host`, `model`, `interpreter`, `platform` | Actual tool, runtime versions, and platform. Set unavailable values to null. |
| `release` | Bundle and skill versions, installed manifest locator, exact distributed path, expected and measured SHA-256, and expected and measured byte counts. Record the verifier count and digest separately. |
| `capabilities` | Evidence for full-resource read, independent block read, direct byte transfer, and authorized Library materialization. Include tool name, read outcome, and filesystem freshness. |
| `delivery_path` | `warm_cache`, `library_file`, `installed_text`, `installed_blocks`, or `mixed` for a complete-text copy repaired with separately retrieved blocks. Include rejected path verdicts. |
| `events[]` | `phase`, `elapsed_ms`, clock or tool, scope, locator, disposition, bytes, and failed ordinals where applicable. Record separate discovery, metadata retrieval, verifier transfer, verifier hash, source retrieval, Library retrieval/materialization, archive extraction, transcription/staging, recovery, verification, and execution events. |
| `attempts[]` | One entry per source assembly or Library verification attempt, with result, bytes newly transferred into execution, failed block ordinals, and path. A missing warm cache is a path probe, not a staging attempt. |
| `source_attempt_count`, `first_pass_hash_success` | Count staged attempts and give the first attempt's whole-file verdict. Warm reuse has zero staging attempts and a null first-pass staging verdict. |
| `transcribed_source_bytes`, `transcribed_verifier_bytes`, `retransmitted_source_bytes` | Count only content actually transferred into execution by transcription for the first two fields. Count source content resent after the initial staging attempt for the third, including a complete resend. Keep resource retrieval counts separately in `events[]`. |
| `cold_staging_ms`, `end_to_end_ms` | Staging: first source transfer into execution through successful whole-file verification, including recovery and wait time. End to end: before first discovery through consumer exit or verified failure. If one clock cannot span an interval, report the measured interval by name instead. |
| `command`, `cwd`, `exit_code`, `outputs` | Actual argument vector, working directory, consumer exit code, and output validation. Use null command and exit code when no consumer ran. Keep wrapper exit codes separate. |
| `verdict`, `limitation` | `passed`, `failed`, `unverified`, or `blocked` and the reason or measurement boundary. |

Resource retrieval, transfer, and execution can occur in different tools.
Do not sum event durations to estimate total time. If phases overlap
(for example, recovery includes a block read), mark the recovery interval
as inclusive. Keep verifier diagnostics as local events in the trial record.
The verifier cannot measure hosted discovery, Library retrieval, or
transcription performed before it starts.

Compare cold trials with the same timing boundaries and transfer
conditions. Summarize median, slowest, first-pass count, and sample size.
Report Library retrieval and extraction separately. Do not compare a
local ZIP extraction with a hosted cold start.
