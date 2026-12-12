# Agent Toolkit 1.3.68 Scoped Functional Acceptance

Task 05T records the operator's acceptance of Agent Toolkit 1.3.68 as a
**scoped functional development baseline** on 2026-12-12. It isn't a strict
end-to-end pass, a document quality acceptance, legal clearance, or a public
release. Acceptance covers only the gates named as passed below. 1.3.68
doesn't inherit any gate that was untested in Task 05S.

The 1.3.60 Chromium Word publication baseline, the 1.3.63 shared delivery
baseline, and the 1.3.66 publication workflow baseline keep their original
scopes and qualifications in the [acceptance record](./acceptance-record.md).

## Candidate identity

| Field | Value |
| --- | --- |
| Accepted package | `C:/Users/gregt/LocalCode/Agent-Toolkit.releases/candidates/1.3.68/rights-36b0521-20261212T121532Z-a/agent-toolkit-1.3.68.plugin.zip`, with a byte-identical twin in the matching `-b/` folder |
| Version | 1.3.68 |
| Size | 577,092 bytes |
| SHA-256 | `5d1e0656b87559d71e3cfdb1e4241c4d1d6645473cf89a575fc2afa1d635b5ba` |
| Build source | Commit `36b0521335df2267b8b74282970e4e847cb549f8`, clean at build time |
| Later commits | `a2840eb` changed only `AGENTS.md`. The commit that adds this record changes only documentation. Neither is the build source. |
| Superseded build | The `rights-3b8dbde-20261212T121138Z` pair, 577,047 bytes, SHA-256 `ad4a45ab…329f`. Retained as evidence and not accepted. |

The package wasn't rebuilt or relabeled for this acceptance. The 1.3.68
changelog entry still says hosted acceptance is pending, because that text
ships in the accepted package. This record supersedes that statement
without changing the package.

## Evidence sources

The hosted findings below are operator-supplied summaries of Task 05S and
of a separate management conversation that inspected one deliverable.
Task 05T didn't rerun any hosted test. It didn't inspect the original hosted
reports, logs, cache ZIPs, or deliverables, and none were found in local
storage. Local evidence comes from the
Task 05R records in `C:/Users/gregt/LocalCode/Agent-Toolkit.releases/records/licensing/05R-candidate-20261212T121138Z/`.

## Scope matrix

| Area | Disposition |
| --- | --- |
| Historical 1.3.66 cache migration (05S-1) | Functional pass with qualifications. Three gates failed and six are unverified. |
| Ordinary default recap (05S-2A) | Functional pass. Strict acceptance failed. |
| Explicit publication-only recap (05S-2B) | Functional pass. Strict end-to-end acceptance and the document quality gate failed. |
| Attachment-free recovery of the current cache | Established for the two ordinary sessions only |
| Publication boundary of the 05S-2B DOCX | Corroborated by independent inspection, within the limits below |
| Local candidate verification (05R) | 65 passed, 0 failed, 9 blocked on CairoSVG, 39 skipped for missing historical inputs. Other gaps are as recorded in 05R. |
| Document quality: pagination, typography, full-resolution page review, diagram quality | Not accepted. Failed in 05S-2B. |
| Native Excalidraw fidelity and editor import | Not accepted. Untested. |
| Copyright clearance and redistribution | Open. Not accepted. |
| Public release or push of this branch | Not authorized |

## Task 05S-1: historical cache migration

Functional migration pass with qualifications: 22 passed, 3 failed, 6
unverified, and 1 not applicable.

- **Passed:** The historical 1.3.66 cache was recovered. Four executables
  were reused without retranscription, and six resources were authenticated.
  Chromium and checker execution succeeded. Flattened and editable control
  pixels were equal. Warm reuse succeeded, a mutation was rejected, and the
  new cache was independently authenticated.
- **Failed:** Current-first ordering, retention of the original collection
  evidence, and same-session Library visibility. Same-session visibility
  remains a failed historical gate.
- **Unverified:** Exact reconstruction of the manifest delta matched the
  trusted identities, but explicit authorization for it is unverified.

## Task 05S-2A: ordinary default recap

Functional pass. Strict acceptance failed.

- **Passed:** The Word document and the exact final editable scenes were
  delivered separately without special prompting. Both flattened images
  were exact retained media, and the DOCX contained no editable diagram
  representations. There were seven authenticated launches and five
  renders. The editorial checker exited 0 with four advisory findings. The
  page count went from 20 to 13.
- **Failed:** The required label `Editable Excalidraw sources (source-bearing)`
  was omitted. Response-level verification evidence is incomplete.
- **Unverified:** Fresh trust comparison evidence and the final editorial
  input binding. Correspondence of the final sources rests on retained
  hashes, paths, and timestamps, not on scene hashes taken at execution
  time.

The management conversation didn't independently inspect the 05S-2A
deliverables.

## Task 05S-2B: explicit publication-only recap

Functional pass. Strict end-to-end acceptance and the document quality gate
failed.

- **Passed:** The final response linked only the Word document, with no
  source or supporting download links. Two flattened images were
  authenticated, private sources were retained, and the Word publication
  boundary was verified. There were six consumer launches: four compiler
  launches, including help, and two checker launches.
- **Failed:** The checker exited 1 both times. The final run enforced a
  spaced-dash title finding and reported no advisories. That result isn't
  waived or relabeled. Full-resolution page review failed, because only
  contact sheets were reviewed. Intended font fidelity failed. Technical
  diagram quality and pagination quality failed. The page count went from
  22 to 15, then 14, then 14.
- **Unverified:** A fresh dual trust comparison before every launch,
  reconciliation of the original final links, and binding of the original
  editorial and scene inputs.

The checked prose, normalized after the run, corresponds to the final Word
prose. That doesn't prove which bytes the checker read at execution time.
Intermediate references generated by tools during the run aren't final
links. This record doesn't claim that private material was never visible
through any interface.

## Current-cache recovery

Both ordinary sessions independently recovered the current cache without
attachments, historical migration, or executable reconstruction.

| Field | Value |
| --- | --- |
| Cache size | 47,569 bytes |
| Cache SHA-256 | `954f8ef2a2184fc679dce9813aa6e3d6e8ecce45afa64e0d0ed5c1f78463ee39` |
| Resources | Six, 153,486 bytes uncompressed |
| Retained bootstrap | 6,414 bytes: loader 5,368 plus one trust record 1,046. This is retained size, not cumulative transport. |

Current-cache retention is established for these two sessions only. The
provenance of the exact imported plugin ZIP remains unverified.

## Independent inspection of the 05S-2B DOCX

The management conversation inspected the uploaded 05S-2B DOCX.

| Field | Value |
| --- | --- |
| Size and SHA-256 | 724,377 bytes, `7ad22e5c96dd379cd0ed3ca85417a0f3833f392f9eb4df40ca210b61124bea62` |
| Package | 20 ZIP members with good CRCs |
| Images | Exactly two inline PNGs with alternative text and no floating drawings |
| Image 1 | `f15a451bf9f9f86c6d933d84b9297b4a2e141fe375143d73404559959e571e53`, 2436 × 1416 |
| Image 2 | `62f689075f2dea7384bd9351f6d29ced90fe88b3fec62bee7cd3dfc72f6a59a8`, 2436 × 2568 |
| Image structure | Both RGBA8 with alpha 255 and white corners. Valid CRCs, only `IHDR`, `IDAT`, and `IEND` chunks, and no trailing bytes. |
| Other content | No embedded scene, ZIP, SVG, OLE, or alternate representation was identified. An empty standard bibliography custom XML part, a normal JPEG thumbnail, and eight external documentation hyperlinks. |

This inspection corroborates the reported publication boundary. It doesn't
independently establish the original executions, equality with the private
PNGs, or a full-resolution review of the original pages. Flattening isn't
general redaction.

## Exclusions

- Native Excalidraw fidelity and native editor import aren't accepted.
- Copyright clearance remains open. Open items include terms for *The
  Elements of Style* in countries with longer copyright terms, the optional
  O4 and O5 decisions, and the other rights qualifications retained in the
  05Q and 05R decision registers.
- 2027-01-01 doesn't automatically authorize redistribution.
- Don't push this branch to the public GitHub repository until
  source-publication rights are reviewed and the operator separately
  authorizes it.
- First installation, actual browser-side download, and universal hosted
  reliability aren't accepted.

## Prioritized backlog

These items are recorded, not implemented. Plan each as a separate task.

1. **Task 06, Word pagination:** Let content paginate naturally. Prevent
   orphaned table rows, keep multi-page code blocks continuous, and remove
   excess whitespace. Require full-resolution review with page-level
   evidence. Judge layout by readability and content integrity, not an
   arbitrary page count.
2. **Recap delivery and editorial reliability:** Use the exact
   source-bearing label. Reconcile the original final response. Resolve the
   conflict between date-prefixed display titles and the enforced
   spaced-dash rule, for example with a colon or a separate date line,
   while keeping the filename convention. Don't silently suppress enforced
   findings. Require a final editorial exit 0 bound to an input digest.
3. **Typography fidelity:** Verify intended font selection and fallback in
   the rendered document.
4. **Diagram semantics and staging:** Improve connector and boundary
   semantics, and make staging prerequisites clear.
5. **Launch evidence:** Record a fresh dual trust comparison for each
   launch, with immutable input and run evidence. Keep fail-closed
   integrity unchanged.

The [roadmap](./roadmap.md#follow-up-priorities) keeps the longer list of
open rendering and delivery items.
