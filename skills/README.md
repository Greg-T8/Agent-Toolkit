# Skill packaging

If you maintain ChatGPT skills in this repository, use this guide to configure and build their archives. It covers packaging and importing skills, not authoring individual skills. The unified build refreshes embedded coding guidance and packages the selected skills as the Agent Toolkit plugin.

## Before you begin

Install PowerShell 7 and Git. Run the commands in this guide from the Agent-Toolkit repository root.

## Build the authenticated Agent Toolkit candidate

For 1.3.68, use the [rights candidate builder](./pilots/shared-script-delivery/build_rights_candidate.py)
with the retained final 1.3.67 candidate as its baseline. It verifies the
baseline's bytes and SHA-256, then applies the reviewed
[rights overlay](./bundles/agent-toolkit/rights-overlay.json): it adds the
root license, license scope, and third-party notices, and omits the approved
optional Avoid AI Writing members. It then replaces the plugin icons with the
output of [generate_icons.py](./bundles/agent-toolkit/generate_icons.py) and
regenerates the release-bound records: host manifest versions, both consumer
manifests, trust records, loader pins, and delivery guides. The build fails
if any other member would change. Skill guidance, executables, and community
files come from the baseline. No community checkout, dependency install, or
network download is needed.

Run with Python 3.14 from the repository root of a checkout with
`core.autocrlf=true`, because the provenance records working-tree bytes.
Choose a fresh run directory and repeat the build with another run ID to
verify byte equality.

```powershell
# Build the authenticated local candidate without changing the retained baseline.
$recordsRoot = 'C:/Users/gregt/LocalCode/Projects/Agent-Toolkit-records'
$baseline = "$recordsRoot/candidates/1.3.67/retire-excalidraw-lite-full-338648a-20261211T113257449Z-a/agent-toolkit-1.3.67.plugin.zip"
$runId = 'r-' + [guid]::NewGuid().ToString('N').Substring(0, 8)
py -3.14 -B ./skills/pilots/shared-script-delivery/build_rights_candidate.py `
    $baseline "./skills/_bundles/candidates/1.3.68/$runId/agent-toolkit-1.3.68.plugin.zip"
```

The 1.3.67 baseline ZIP is the one exception kept from the retired local release
root: it lives in the private records repository solely because this builder
pins it as the overlay baseline. See [docs/adr/0001-github-releases-and-private-records-repository.md](../docs/adr/0001-github-releases-and-private-records-repository.md)
and [issue #13](https://github.com/Greg-T8/Agent-Toolkit/issues/13), which may
remove the need for a pinned baseline ZIP entirely.

To change the icons, edit the generator, run it to rewrite the three PNG
files, and run it again with `--check` to confirm the tracked files match.

Retain the checksums and build evidence beside the candidates. This produces
an unpublished engineering candidate. Local verification does not establish
host acceptance or permission to redistribute.

## Check source packaging

To preview the build without refreshing references or creating files, run:

```powershell
# Preview the unified build without copying references or creating files.
./skills/New-AgentToolkitBundle.ps1 -WhatIf
```

To refresh the coding guidance and create the plugin archive, run:

```powershell
# Refresh coding guidance, then package the Agent Toolkit bundle.
./skills/New-AgentToolkitBundle.ps1
```

The source build writes `_bundles/agent-toolkit-<version>.plugin.zip`. It does
not generate the authenticated overlay. Do not upload, install, or retain that
source archive as the authenticated candidate. The `_bundles/` directory is
excluded from Git. For another bundle or output format, use
[New-SkillArchive.ps1](./New-SkillArchive.ps1) directly.

## Publish a release candidate

Release artifacts live as GitHub Releases on this repository, not in a local directory. Keep `_bundles/` for local builds that don't need to survive worktree cleanup; it never holds a retained candidate or release.

1. Build into a fresh local run directory under `_bundles/candidates/<version>/<worktree>-<short-commit>-<run-id>/`, repeating the build with a new run ID to confirm the two outputs are byte-identical, per the [build-skill-bundle guidance](../.github/skills/build-skill-bundle/SKILL.md).
2. Run [`New-AgentToolkitRelease.ps1`](./New-AgentToolkitRelease.ps1) against the verified build. It tags the exact source commit as `v<version>`, and creates a **draft** GitHub Release with exactly three assets: the plugin ZIP, `SHA256SUMS.txt`, and `release-provenance.md`.
3. Hosted acceptance tests that draft's assets directly. Record the result in the pull request that introduced the change, using the [pull request template](../.github/PULL_REQUEST_TEMPLATE.md).
4. On full or scoped acceptance, merge the pull request (with a merge commit, so the tagged commit stays on `main`) and publish the draft release. Publishing is a separate, explicit action the operator takes every time; it is never automatic on acceptance alone. On failure, delete the draft and never reuse that version number.

### Draft release notes

Run [`Get-AgentToolkitReleaseNotesData.ps1`](./Get-AgentToolkitReleaseNotesData.ps1) to gather, deterministically, every pull request merged and every commit landed since the previous tag. Hand that output to an agent to draft the new [`agent-toolkit.changelog.md`](./bundles/agent-toolkit/agent-toolkit.changelog.md) section and the release body, listing any open strict gates for a scoped acceptance. The gathering step never reasons about the content; drafting the notes always does.

### Store task records

Task evidence that isn't a release asset — licensing reviews, development records, acceptance evidence, repository maintenance, environment restoration, and research — lives in the private [`Agent-Toolkit-records`](https://github.com/Greg-T8/Agent-Toolkit-records) repository, cloned locally at `C:/Users/gregt/LocalCode/Projects/Agent-Toolkit-records`, under `records/`. `records/index.md` lists every run folder and maps old paths (including paths under the retired `Agent-Toolkit.releases` local directory) to current ones.

1. Create a new run folder in the matching category: `records/licensing/`, `records/development/`, `records/acceptance/`, `records/repository-maintenance/`, `records/environment-restoration/`, or `records/research/`. Don't add new top-level folders to the records repository.
2. Use a short, collision-safe name: the task ID, a brief slug, and a UTC timestamp, such as `05Q-remediation-20261212T120000Z`.
3. Before creating or moving files, check the deepest full Windows path. Keep every path under 260 characters, because long-path support is off on this machine. Don't change system long-path settings to make a path fit. Confirm that the tools you'll use can open the path.
4. Don't edit existing evidence to repair its links. If a move breaks relative links, record each old link and its current target in a resolution table, as Task 05P-C did and as [`Export-ReleaseRecords.ps1`](./Export-ReleaseRecords.ps1) did when it migrated the retired local release root.
5. Add a row for the run to `records/index.md`, then check that each new link resolves.

See [docs/adr/0001-github-releases-and-private-records-repository.md](../docs/adr/0001-github-releases-and-private-records-repository.md) for why this replaced the local `Agent-Toolkit.releases` directory.

## Agent Toolkit bundle

The **Agent Toolkit** bundle combines technical documentation, editorial style, Google Workspace design, conversation recaps, and coding guidance. Its selected skills and version are defined in [agent-toolkit.json](./bundles/agent-toolkit/agent-toolkit.json); its release history is in [agent-toolkit.changelog.md](./bundles/agent-toolkit/agent-toolkit.changelog.md). The shared document-and-checkmark icon identifies the combined workflow. [generate_icons.py](./bundles/agent-toolkit/generate_icons.py) draws it from basic shapes.

Excalidraw SVG has been the only bundled Excalidraw renderer since the 1.3.67
candidate. Mermaid remains available as a separate format. If SVG rendering
can't run or meet the request, preserve the editable scene and report the
limitation instead of substituting a renderer.

The editorial-style skill is the house style for every piece of writing the bundle produces, including emails and messages. Its [decision register](./personal/writing/editorial-style/references/decision-register.md) resolves the Microsoft Writing Style Guide, Google developer documentation style, plain-language guidance, and the Chicago Manual of Style into one set of rules, ranks above the community writing skills, and adds Greg's house rules. Its [`editorial_check.py`](./personal/writing/editorial-style/scripts/editorial_check.py) checks Markdown and plain-text drafts, and the Google Docs audit runs the same checks.

The Google Workspace design skill applies only to native Google Docs and Sheets. Its [shared palette](./personal/documents/google-workspace-design/references/palette.md), [Docs specification](./personal/documents/google-workspace-design/references/docs-spec.md), and [Sheets specification](./personal/documents/google-workspace-design/references/sheets-spec.md) define the fonts, colors, and components. The [master Doc](https://docs.google.com/document/d/1kIyDWS-94bJnd8DMOh0CyuT0KQCYLdX8f-RK_UPj5kY/edit) and [master tracker](https://docs.google.com/spreadsheets/d/1wqDjwWAfDV8x-0xfHKqttQSARyZORg2QpGeIzEgxdRw/edit) show the designs; both are in the [Agent Toolkit Templates folder](https://drive.google.com/drive/folders/1gm07fxx16bvRZuDfAH5idGONyFDXbZiw).

## Build and import the plugin

For an authorized import, upload the verified versioned plugin archive in
ChatGPT's New Plugin dialog. Don't use an Agent Toolkit source diagnostics
archive or an unpublished candidate without separate authorization. Previous
local archives do not define the active configuration.

The Agent Toolkit archive contains a Copilot manifest at its root, OpenAI and Claude manifests in their respective plugin folders, and selected peer skills under `skills/`. Claude discovers skills in its default directory. Use Copilot's plugin publishing flow for this multi-skill archive: the separate skill upload flow requires exactly one `SKILL.md`. Test discovery and invocation in each app after packaging; local checks do not establish app compatibility.

To create the previous standalone `.skill` format, pass `-Format Skill` to [New-SkillArchive.ps1](./New-SkillArchive.ps1). That format supports `-Layout Folder`. Plugin format requires the root layout. Local archive validation does not test ChatGPT's importer, so verify acceptance in your account.

The package preserves each selected skill's relative file structure and bytes. It does not resolve references outside selected directories, provide tool integrations, install other skills, or adapt machine-specific paths. Packaging never executes source scripts. Review platform assumptions and select any additional guidance the destination needs.

See [OpenAI's skills guidance](https://learn.chatgpt.com/docs/build-skills) for skill metadata and progressive loading. See [plugin packaging](https://developers.openai.com/plugins/build/plugins) for the plugin manifest and skill directory structure.

## Refresh coding guidance

The unified build first refreshes the general, PowerShell, and Shell instruction copies in `personal/code/coding-guidelines/references`, then packages the skills selected in [agent-toolkit.json](./bundles/agent-toolkit/agent-toolkit.json). To refresh those embedded references without building an archive, run [Sync-CodingGuidelines.ps1](./Sync-CodingGuidelines.ps1). The lower-level [New-SkillArchive.ps1](./New-SkillArchive.ps1) uses the configured selections but does not refresh the instruction copies.

The build compares the current skill selection with the existing local archive before replacing it. If skills were added, removed, or moved, it requires a newer version and a changelog section for that version naming each added and removed skill. Update the version and changelog before rebuilding; review the notes for accuracy because the name check does not interpret their meaning. If the previous archive is missing or unreadable, the build warns that no comparison is available. The archive reflects the last local build, which may differ from an uploaded version.

The build reports the output path, status, selected skill count, archive entry count, and file size. Each version gets a distinct archive filename, so earlier local builds remain in the output directory. Rebuilding the same version replaces that version's archive. Removing a skill from a configuration removes it from that bundle on the next successful build.

## Choose skills

Edit [agent-toolkit.json](./bundles/agent-toolkit/agent-toolkit.json) to maintain the bundle selection. A configuration requires `name`, `version`, `description`, and `skills`; unknown keys are rejected. The optional `routingSkill` names a selected skill that the generated standalone entry point instructs the host to read first. The optional `icon` names a PNG in a bundle directory under `skills/bundles/`, relative to `skills/`. Plugin builds use it as the plugin logo and composer icon. Standalone skill archives do not use it. The optional `composerIcon` follows the same path rules and overrides the composer icon without changing the plugin logo.

For example, this configuration selects two personal skills:

```json
{
  "name": "azure-authoring",
  "version": "0.1.0",
  "description": "Use for Azure infrastructure authoring and Mermaid architecture diagram styling.",
  "skills": [
    "personal/devops/bicep-azure",
    "personal/design/mermaid-styling"
  ]
}
```

Skill paths are relative to the `skills/` directory, regardless of the configuration file's location. Each path must identify an exact physical skill directory under `personal/` or `community/`. The packager rejects wildcards, path traversal, and duplicate skill names. Each selected directory must contain a root `SKILL.md` whose `name` matches the directory name.

Personal skills are grouped under their matching Skills Atlas theme folder:

| Theme | Personal skills |
| --- | --- |
| `code` | `coding-guidelines` |
| `design` | `mermaid-styling` |
| `devops` | `bicep-azure`, `package-skill-bundles`, `terraform-ad-lab`, `terraform-azure` |
| `documents` | `google-workspace-design` |
| `productivity` | `matt-pocock-adapter` |
| `writing` | `editorial-style`, `markdown-link-resolver` |

Use lowercase letters, digits, and single hyphens for the bundle name; the name can contain up to 64 characters. Set the version to `major.minor.patch`. Write the description to describe the selected skills and trigger their use.

The following table shows example source paths:

| Source | Selection path |
| --- | --- |
| Personal | `personal/devops/bicep-azure` |
| Personal | `personal/devops/terraform-azure` |
| Personal | `personal/devops/terraform-ad-lab` |
| Personal | `personal/design/mermaid-styling` |
| Personal | `personal/writing/markdown-link-resolver` |
| Wondel.ai | `community/wondelai/technical-documentation` |
| Matt Pocock | `community/mattpocock/skills/engineering/to-spec` |
| Anthropic | `community/anthropic/skills/doc-coauthoring` |

Community sources must already be local Git checkouts with a license file in the skill or one of its ancestor directories. The packager does not clone, update, install, or modify these sources. It retains license text for attribution, but does not determine whether redistribution is permitted. Review each selection's suitability and license before distribution.

## Package a custom bundle

To build a different selection or choose another output directory and layout, run these commands from the repository root:

```powershell
# Package a plugin using a custom bundle configuration.
./skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/my-bundle/my-bundle.json

# Create a standalone skill archive in a folder layout.
./skills/New-SkillArchive.ps1 -Format Skill -OutputDirectory ./release -Layout Folder
```

## Release the Matt Pocock bundle

The [Matt Pocock configuration](./bundles/matt-pocock/matt-pocock.json) packages a small selection from the [upstream repository](https://github.com/mattpocock/skills). Its [changelog](./bundles/matt-pocock/matt-pocock.changelog.md) records the bundle's releases. This is Greg's independent packaging, not an upstream publication. It does not change the Agent Toolkit bundle.

The archive contains six peer skills, including the personal [`matt-pocock-adapter`](./personal/productivity/matt-pocock-adapter/SKILL.md). The adapter loads `grilling` for `grill-me`, both `grilling` and `domain-modeling` for `grill-with-docs`, and `to-spec` for specification requests. Documentation workflows need access to the relevant project and files. Interactive questionnaires depend on host capabilities. Test skill discovery, routing, and behavior in the destination.

For each release:

1. Inspect the upstream checkout's remote, commit, and working-tree status. Review upstream changes, licenses, skill dependencies, host requirements, and the proposed selection before updating to a chosen commit. Do not discard local changes. Exclude experimental skills unless they have been reviewed for the destination.
2. Compare the previous local archive's manifest and embedded file hashes with the selected source files, licenses, and configuration. The archive is only the last local build, not evidence of the installed version. If it is missing or unreadable, state that the comparison is incomplete and use available Git history; never assume there were no changes.
3. Update the bundle version and matching changelog before packaging. Use a new version whenever packaged content changes, even when the selection is unchanged. Describe additions, removals, moves, relevant upstream changes, and the selected upstream commit. Do not reuse a version already built with different content.
4. Preview and build only this bundle with PowerShell 7:

   ```powershell
   # Validate the selection without creating an archive.
   ./skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/matt-pocock/matt-pocock.json -WhatIf

   # Package the reviewed Matt Pocock selection.
   ./skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/matt-pocock/matt-pocock.json
   ```

5. Reopen `_bundles/matt-pocock-<version>.plugin.zip` and verify the Copilot, OpenAI, and Claude manifests, icons, host skill paths, root bundle manifest, version, source commit and dirty status, selected files and hashes, and license notices. Check Copilot folder depth and the OpenAI category and capabilities fields. The shared packager's archive check is a structural check, not an import test.
6. Test the same archive in ChatGPT, Claude, and Copilot's plugin publishing flow. Check discovery, adapter routing, whole-round interaction or the Markdown fallback, and workflows loading their dependencies. Check `grill-with-docs` against an accessible project and its glossary and ADR formats. Record each host's results and unavailable tools. Only add other engineering workflows after reviewing their setup, repository, issue-tracker, and tool requirements.

The selection and version guard in `New-AgentToolkitBundle.ps1` applies only to the Agent Toolkit build. Custom bundles use the manual comparison and release checks above; `New-SkillArchive.ps1` does not enforce a version increase when content changes.

## Validation and provenance

Before creating an archive, the packager validates the full selection and enumerates its files. It checks `SKILL.md` frontmatter delimiters and the required `name` and `description` fields. It accepts single-line scalar values or a block description; it does not validate all YAML syntax.

The packager preserves hidden supporting files and excludes Git metadata, GitHub automation, Python caches and bytecode, virtual environments, Node dependencies, and operating-system metadata. It rejects links and junctions with the offending path. Materialize any required linked content in a maintained physical directory before packaging.

The packager copies ancestor `LICENSE`, `LICENCE`, `COPYING`, and `NOTICE` files into each embedded skill's `licenses/` directory. It retains files inside the selected skill at their original relative paths. The generated manifest records source-relative selections, repository URLs, commits, selected-directory dirty status, and SHA-256 hashes for every embedded source and license file. A commit identifies the checkout base; hashes identify the packaged bytes when local changes exist.

The packager builds the archive in a unique temporary file, reopens it, and checks its entries against the validated plan before replacing the previous output. It removes the temporary file on success or failure. The `-WhatIf` option performs a read-only preflight and reports the target without creating an output directory. Custom output directories must remain outside `personal/` and `community/`.

Use [New-AgentToolkitBundle.ps1](./New-AgentToolkitBundle.ps1) with `-WhatIf` to preview the unified build. When reviewing a release, verify the plugin manifest, embedded bundle version, selected skill inventory, file hashes, and changelog. Local archive checks do not verify acceptance by ChatGPT's importer.
