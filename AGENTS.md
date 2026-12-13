# Repository Agent Instructions

## Coding and development guidance

Before editing, read the [general coding guidelines](./instructions/General%20Coding%20Guidelines.instructions.md) and any applicable [specialist guidance](./instructions/). Follow the assigned worktree and the operator's environment instructions.

## Start a development task

Before editing, record the absolute repository and worktree paths, active branch, full starting Git commit SHA, and working-tree status. Identify and preserve existing changes. Use `main` as the stable baseline unless directed otherwise. Use one development branch per feature or phase, and reuse the assigned worktree when appropriate.

## Protect the shared Git directory

All worktrees share the primary checkout's `.git` directory. In a linked worktree, `.git` is a file that points into that shared directory, so Git commands run beside any copy of that file act on the real repository.

- Do not copy a worktree's `.git` file or folder into a scratch, staging, or temporary directory. Exclude `.git` as both a file and a folder: `robocopy` needs `/XF .git` as well as `/XD .git`. Alternatively, export tracked files with `git archive`. Confirm the copy has no `.git` entry before running anything in it.
- Before you run `git init` in a directory, run `git -C <directory> rev-parse --path-format=absolute --git-dir --git-common-dir`. Continue only if it reports that the directory is not in a Git repository, or if it resolves to the repository you intend to change. Otherwise, stop.
- If a command changes a shared Git directory by mistake, stop. Do not restore an old configuration wholesale. Record the incident and its read-only verification in the task's completion record, and report it to the operator.

## Retain candidate and release packages

Keep candidate and accepted plugin ZIPs in the existing shared `C:/Users/gregt/LocalCode/Agent-Toolkit.releases` directory, outside the repository and all development worktrees. Use a fresh run directory for each candidate. Retain a checksum file and build provenance beside each package, verify the retained ZIP, and never overwrite an accepted package. Store other task evidence in a new run folder under that directory's `records/` categories and add it to `records/index.md`. Follow the [release retention procedure](./skills/README.md#retain-release-candidates), including its [task record convention](./skills/README.md#store-task-records), and the [bundle build guidance](./.github/skills/build-skill-bundle/SKILL.md).

## Record task completion

Every development task, including documentation-only work, requires a completion record. Save it in the relevant development record, in the task's run folder under `records/`, or in the `build-provenance.md` beside the retained candidate. Include the same information in the final Codex response:

- **Task and checkout:** Task identifier or description, absolute repository and worktree paths, and active branch. Record the full Git commit SHA and working-tree status at the start and end. List modified and untracked files.
- **Candidate identity:** Absolute retained candidate ZIP path, package version, exact byte count, and full verified SHA-256.
- **Build provenance and verification:** Source commit, working-tree status at build time, build command, and relevant inputs, including uncommitted inputs. List the checks run and their results. Distinguish local verification from host acceptance. Do not attribute a dirty build solely to a commit.
- **Disposition:** Acceptance status (`Accepted`, `Pending`, `Failed`, or `Blocked`), outstanding changes and verification, merge readiness, and branch and worktree cleanup readiness. State the next action without starting it.

Use `Not applicable` for fields outside the task scope, including package fields when no build is required. Use `Unverified` for applicable information you cannot establish. A completion record does not imply acceptance.

## Preserve approval boundaries

After acceptance, recommend consolidation into `main` before the next major feature. Mark cleanup ready only after verifying that all required changes, artifacts, and evidence are preserved and that cleanup would not lose unique commits or uncommitted work.

Do not commit, merge, delete branches, remove worktrees, push, tag, publish, or install releases without explicit operator authorization. Do not start the next development task automatically.

## Agent skills

### Issue tracker

Issues live in GitHub Issues for `Greg-T8/Agent-Toolkit` and are managed with the `gh` CLI. See the [issue tracker guide](./docs/agents/issue-tracker.md).

### Triage labels

Labels use the canonical names for the two category roles and five state roles. See the [triage label mapping](./docs/agents/triage-labels.md).

### Domain docs

Single-context layout: one `GLOSSARY.md` and `docs/adr/` at the repository root. See the [domain docs guide](./docs/agents/domain.md).
