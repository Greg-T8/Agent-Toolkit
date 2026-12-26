# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --json number,title,body,labels,comments`.
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Make an issue a sub-issue of a parent**: `gh issue create --parent <parent> ...`, or `gh issue edit <parent> --add-sub-issue <child>` afterwards (`gh` 2.94+). Older `gh`: `gh api --method POST repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>` (database id, as in **Blocking** below). Without sub-issues, put `Part of #<parent>` at the top of the child body.
- **Blocking**: GitHub's **native issue dependencies**, the canonical, UI-visible representation. Add an edge with `gh issue create --blocked-by <n>,<n> ...` or `gh issue edit <child> --add-blocked-by <blocker>` (`gh` 2.94+). Older `gh`: `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`, where `<blocker-db-id>` is the blocker's numeric **database id** (`gh api repos/<owner>/<repo>/issues/<n> --jq .id`, _not_ the `#number` or `node_id`). Where dependencies aren't available, fall back to a `Blocked by: #<n>, #<n>` line at the top of the child body. A ticket is unblocked when every blocker is closed.
- **Count open blockers**: `gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by` (open blockers only; 0 means startable). `gh issue view <n> --json blockedBy` also lists closed blockers, so filter it: `--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`.
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: post the explanation with `gh issue comment <number> --body "..."`, then `gh issue close <number>`. On an already-closed issue, `gh issue close --comment` drops the comment and still exits 0.

Infer the repo from `git remote -v`; `gh` does this automatically when run inside a clone.

File issues only into the user's own repo. Never file into `mattpocock/skills` (the repo these skills come from) unless the user owns it. In a fork, `gh` can default to the upstream parent, so before the first `gh issue create` of a session, check the target with `gh repo view --json nameWithOwner` and confirm it with the user if it is not their repo.

## Project board

The [Agent Toolkit Development](https://github.com/users/Greg-T8/projects/6) project (user project 6, public, linked to this repository) tracks every issue. It reads hierarchy and dependencies from the native sub-issue and blocked-by links, so record those on the issues, not in project fields.

| Field        | Values                                         |
| ------------ | ---------------------------------------------- |
| `Status`     | `Todo`, `In progress`, `In review`, `Done`     |
| `Priority`   | `P0`, `P1`, `P2`                               |
| `Release`    | Target plugin version as text, such as `1.4.0` |

Triage state stays in labels (see the [triage label mapping](./triage-labels.md)). `Status` tracks delivery only.

| View             | Layout | Filter                          |
| ---------------- | ------ | ------------------------------- |
| Development Map  | Table  | None; shows the sub-issue tree  |
| Ready for Agent  | Table  | `is:open label:ready-for-agent` |
| Blocked Work     | Table  | `is:open is:blocked`            |
| Implementation   | Board  | None; columns by `Status`       |
| Release Planning | Table  | `is:open`; grouped by `Release` |
| Backlog          | Table  | `is:open status:Todo`           |
| Recently Closed  | Table  | `is:closed closed:>=@today-14d` |
| Stale            | Table  | `is:open updated:<@today-30d`   |

GitHub sets the built-in `Created`, `Updated`, and `Closed` timestamp fields; you can't edit them. Every view shows `Updated`. Ready for Agent and Backlog also show `Created`, so you can see how long an item has waited. Filters accept relative dates such as `@today-7d`.

- **Add an item**: `gh project item-add 6 --owner Greg-T8 --url <issue-or-pr-url>`. The project's auto-add workflow adds new issues and pull requests from this repository.
- **List items**: `gh project item-list 6 --owner Greg-T8 --format json --limit 200`.
- **Set a field**: find the field and option IDs with `gh project field-list 6 --owner Greg-T8 --format json`, then run `gh project item-edit --project-id <project-id> --id <item-id> --field-id <field-id> --single-select-option-id <option-id>`. Use `--text` instead of `--single-select-option-id` for `Release`.

### Mark an issue in progress

When you start work on an issue, assign it and set its `Status` to `In progress` before doing anything else. Assignment alone doesn't change the board. In Bash:

```bash
gh issue edit <n> --repo Greg-T8/Agent-Toolkit --add-assignee @me
item=$(gh project item-add 6 --owner Greg-T8 --url https://github.com/Greg-T8/Agent-Toolkit/issues/<n> --format json --jq .id)
gh project item-edit --project-id PVT_kwHOAUFYGc4BvrzH --id "$item" --field-id PVTSSF_lAHOAUFYGc4BvrzHzhtrEmo --single-select-option-id 3c9f2981
```

`item-add` returns the existing item's ID when the issue is already on the board. If an ID is rejected, look up the current ones as in **Set a field**.

- **Pausing**: leave the issue `In progress` while it stays assigned.
- **Abandoning**: remove the assignee and set `Status` back to `Todo` (option `b86f342c`).
- **Finishing**: close the issue. The board's workflow sets `Done`.

## Pull requests as a triage surface

**PRs as a request surface: no.** _(Set to `yes` if this repo treats external PRs as feature requests; `/triage` reads this flag.)_

When set to `yes`, PRs run through the same labels and states as issues, using the `gh pr` equivalents:

- **Read a PR**: `gh pr view <number>`, then `gh pr view <number> --comments` (off a TTY, `--comments` prints only the comments, not the body), and `gh pr diff <number>` for the diff.
- **List external PRs for triage**: `gh api --paginate 'repos/{owner}/{repo}/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`.
- **Comment / label / close**: `gh pr comment`, `gh pr edit --add-label`/`--remove-label`, `gh pr close`.

GitHub shares one number space across issues and PRs, so a bare `#42` may be either: resolve with `gh pr view 42` and fall back to `gh issue view 42`.

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Read it as in **Read an issue** above.

## Wayfinding operations

Used by `/wayfinder`. The **map** is a single issue with **child** issues as tickets.

- **Map**: a single issue labelled `wayfinder:map`, holding the Notes / Decisions-so-far / Fog body. `gh issue create --label wayfinder:map`.
- **Child ticket**: an issue linked to the map as a GitHub sub-issue (see **Make an issue a sub-issue of a parent**). Where sub-issues aren't enabled, add the child to a task list in the map body and put `Part of #<map>` at the top of the child body. Labels: `wayfinder:<type>` (`research`/`prototype`/`grilling`/`task`). Once claimed, the ticket is assigned to the driving dev.
- **Blocking**: see **Blocking** under Conventions.
- **Frontier query**: list the map's open sub-issues with no assignee and no open blocker, in map order; the first wins. `gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'`. Without sub-issues, read the children from the map's task list instead, and drop any with an assignee or an open issue in its `Blocked by` line.
- **Claim**: assign the ticket and set its board status, as in **Mark an issue in progress**. These are the session's first writes.
- **Resolve**: `gh issue comment <n> --body "<answer>"`, then `gh issue close <n>`, then append a context pointer (gist + link) to the map's Decisions-so-far.
