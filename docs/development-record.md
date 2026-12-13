# Repository Development Record

## Development lifecycle policy (2026-12-11)

| Field | Result |
| --- | --- |
| Task | Set the repository-wide development lifecycle, release retention, and Codex completion policy in [AGENTS.md](../AGENTS.md). |
| Repository and worktree | `C:/Users/gregt/LocalCode/Agent-Toolkit` |
| Active branch | `main` |
| Starting commit | `6018aa55ba4881745fbda1b8affab21b04295498` |
| Ending commit | `6018aa55ba4881745fbda1b8affab21b04295498` |
| Starting working-tree status | No tracked changes; `AGENTS.md` was untracked. |
| Ending working-tree status | No tracked changes; `AGENTS.md` and `docs/development-record.md` are untracked. |
| Candidate ZIP path, version, byte count, and SHA-256 | Not applicable. No package was built or changed. |
| Build provenance | Not applicable. |
| Verification | Editorial checker, relative links and heading anchors, whitespace, and Git scope checks passed. The shared release directory and existing provenance record were present. No plugin tests or build were run. |
| Acceptance status | Pending operator review of the documentation. |
| Outstanding changes | Only the two documentation files remain uncommitted. No plugin implementation or version changes. Task 06 did not start. |
| Merge readiness | Not applicable. The changes are on `main`, not a separate feature branch. |
| Branch and worktree cleanup readiness | No task branch or worktree was created. Preserve the uncommitted documentation in the current checkout. |

Next action: Review the documentation. Commit it only if the operator explicitly authorizes that action.

## Scoped 1.3.68 acceptance and local consolidation (2026-12-12)

| Field | Result |
| --- | --- |
| Task | 05T: record the operator's scoped functional acceptance of Agent Toolkit 1.3.68 in the [1.3.68 acceptance record](./excalidraw-svg/acceptance-1.3.68.md), then fast-forward local `main` to the remediation branch. |
| Repository and worktree | `C:/Users/gregt/LocalCode/Agent-Toolkit`, with the record committed in `C:/Users/gregt/LocalCode/Agent-Toolkit.worktrees/redistribution-remediation` |
| Active branch | `agents/redistribution-remediation`, then `main` in the primary checkout for the fast-forward |
| Starting commit | Branch `a2840ebd273e6a25377dfacfd68bd6015abcedbd`, clean. Local `main` and `origin/main` at `6a6412d5f6984d657eeecd7bccd60d74c4074a58`, clean. |
| Ending commit | The commit that adds this entry. The completion record names it. |
| Candidate ZIP path, version, byte count, and SHA-256 | `C:/Users/gregt/LocalCode/Agent-Toolkit.releases/candidates/1.3.68/rights-36b0521-20261212T121532Z-a/agent-toolkit-1.3.68.plugin.zip` and its `-b` twin, version 1.3.68, 577,092 bytes, `5d1e0656b87559d71e3cfdb1e4241c4d1d6645473cf89a575fc2afa1d635b5ba`. Unchanged. |
| Build provenance | Commit `36b0521335df2267b8b74282970e4e847cb549f8`, clean at build time. Not rebuilt. |
| Verification | Documentation, Git integrity, and package identity checks only. See the completion record. |
| Acceptance status | 1.3.68 accepted as a scoped functional development baseline. Not a release. |
| Completion record | `C:/Users/gregt/LocalCode/Agent-Toolkit.releases/records/acceptance/05T-20261212T154636Z/task-completion.md` |

## Matt Pocock skills setup (2026-12-13)

| Field | Result |
| --- | --- |
| Task | Configure the repository for the Matt Pocock engineering skills: GitHub issue tracker, triage labels, and single-context domain docs. See the [Agent skills section](../AGENTS.md#agent-skills). |
| Repository and worktree | `C:/Users/gregt/LocalCode/Agent-Toolkit`, with changes in `C:/Users/gregt/LocalCode/Agent-Toolkit.worktrees/matt-pocock-skills-setup` |
| Active branch | `agents/matt-pocock-skills-setup`, created from local `main` |
| Starting commit | `0f4e8399d38c2d8de429324b40d7a626b0457094`, clean. Local `main` is 5 commits ahead of `origin/main` (`6a6412d5f6984d657eeecd7bccd60d74c4074a58`). |
| Ending commit | The commit that adds this entry, on `agents/matt-pocock-skills-setup`. Not pushed or merged. |
| Ending working-tree status | Clean after the commit. Changed: `AGENTS.md` and `docs/development-record.md`. Added: `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, and `docs/agents/domain.md`. |
| Candidate ZIP path, version, byte count, and SHA-256 | Not applicable. No package was built or changed. |
| Build provenance | Not applicable. |
| Verification | Editorial checker: no enforced issues in the new files. Advisory notes remain only in upstream template text, kept verbatim, and in existing `AGENTS.md` text. Relative links resolve, and `git diff --check` passed. |
| GitHub labels | Applied to `Greg-T8/Agent-Toolkit` and verified with `gh label list`: created `needs-triage`, `needs-info`, `ready-for-agent`, and `ready-for-human`; deleted the unused `good first issue`, `help wanted`, `question`, `invalid`, `duplicate`, and `documentation`; kept `bug`, `enhancement`, and `wontfix`. No issue or PR used the deleted labels. The commands ran as the owner account, `Greg-T8`, through a per-command token, because the active account, `q-gtate`, has read-only access. `q-gtate` remains the active `gh` account. |
| Acceptance status | Pending operator review. |
| Merge readiness | Committed on the task branch. Ready to merge into `main` after operator acceptance. |
| Branch and worktree cleanup readiness | Not ready. The branch holds the only copy of the commit until it's merged. |

Next action: Review the commit, then authorize a merge into `main` if it's acceptable.

## Project history synthesis (2026-12-13)

| Field | Result |
| --- | --- |
| Task | Summarize the 127-turn ChatGPT development transcript into the [project history](./project-history.md). |
| Repository and worktree | `C:/Users/gregt/LocalCode/Agent-Toolkit` (primary checkout; no task worktree) |
| Active branch | `main` |
| Starting commit | `0e8b23dbf41ec5630076df01e4578e938ea23a93`, equal to `origin/main`. `docs/Excalidraw Skill Development - ChatGPT Transcript.md` was untracked (added by the operator). |
| Ending commit | The commit that adds this entry, on local `main`. Not pushed. |
| Ending working-tree status | Only the operator's transcript remains untracked. |
| Candidate ZIP path, version, byte count, and SHA-256 | Not applicable. No package was built or changed. |
| Build provenance | Not applicable. |
| Verification | Five subagents each read one section of the transcript in full; the synthesis was checked against the live worktrees, branches, and 1.3.69 candidate folders. Editorial checker: no enforced issues; advisory notes remain on labeled list items. Relative links resolve. The history was not reconciled line by line against every record in `Agent-Toolkit.releases`. |
| Earlier task follow-up | The Matt Pocock skills setup entry above was fast-forwarded into `main`, its worktree and branch were removed (an empty locked folder remains), and `main` was pushed to `origin` at `0e8b23d` on the operator's instruction. |
| Acceptance status | Pending operator review. |
| Merge readiness | Not applicable. Committed directly on `main`. |
| Branch and worktree cleanup readiness | Not applicable. No task branch or worktree was created. |

Next action: Decide whether to commit the transcript and whether to push `main`.
