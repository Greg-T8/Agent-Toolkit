# GitHub Releases and a private records repository replace the local release root

Candidates and releases used to live in `Agent-Toolkit.releases`, a local folder outside the repository. It grew to 3.5 GB, but only about 23 MB of plugin ZIPs and 86 MB of records in it were unique. The rest were backups, git mirrors, and duplicates, all on one machine. Each candidate is now a draft GitHub Release in this repository, and publishing that draft makes it a release. Task records, research, and older packages that can't be tagged move to a private records repository, `Greg-T8/Agent-Toolkit-records`. Once every moved file matches its hash, the local folder is deleted. A pull request that changes the plugin's version merges with a merge commit, even though other pull requests are squashed. This keeps the commit a candidate was built from in `main`'s history, so the release tag points to the exact commit that was built and tested.

## Considered options

- **Keep the local release root.** Rejected: there's no copy off the machine, it keeps growing, and nothing outside the machine can link to a release.
- **A private repository for releases.** Rejected: releases are meant to be public, so a second repository would only add another place to keep in sync.
- **Keep releases as drafts until the 2027-01-01 publication hold ends.** Rejected by the owner, who decided to publish without waiting.
- **Squash release pull requests and rebuild from `main`.** Rejected: squashing creates a commit that was never built, so the release would rely on a rebuild being byte-identical instead of pointing to the commit that was tested.

## Consequences

- Releases 1.3.66 and 1.3.67 can't be tagged, because the history rewrite removed their source commits. Their ZIPs and provenance live in the records repository. The overlay builder still needs 1.3.67 as its pinned baseline, so builds read it from there.
- Records keep their original absolute paths. The `index.md` file in the records repository maps each old path to its new location, rather than anyone editing the evidence.
- Failed candidates leave no trace in this repository. Their draft is deleted, and their version number is never reused.
