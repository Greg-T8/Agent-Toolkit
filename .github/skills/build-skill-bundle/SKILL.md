---
name: build-skill-bundle
description: Build, preview, or validate the Agent Toolkit or Matt Pocock plugin bundle using the repository's PowerShell packaging scripts.
---

# Build a local skill bundle

Use this project skill to build the requested local plugin bundle. Run commands from the repository root. PowerShell 7 and Git are required.

## Choose the bundle

- For the unified Agent Toolkit bundle, use the version-specific authenticated build documented in [Skill packaging](../../../skills/README.md#build-the-authenticated-agent-toolkit-candidate). The PowerShell wrapper builds from source for packaging diagnostics. Its output does not include the authenticated delivery overlay.
- For Matt Pocock's upstream bundle, use `skills/bundles/matt-pocock/matt-pocock.json` and `skills/bundles/matt-pocock/matt-pocock.changelog.md` with `skills/New-SkillArchive.ps1`. Do not run the Agent Toolkit wrapper for this bundle: it refreshes Agent Toolkit coding references and checks only the Agent Toolkit selection.
- Use `New-SkillArchive.ps1` directly for another bundle only when the user names its configuration, output directory, or archive format.

## Build the authenticated Agent Toolkit candidate

Use the documented pinned 1.3.67 baseline and the rights overlay builder for
Agent Toolkit 1.3.68. Build into two fresh candidate run directories. Check
byte identity, the exact 10-skill inventory, three host manifests, the three
generated icons, the root license and notices, the absence of retired
payloads and omitted optional members, and both consumers' installed
authentication. Do not distribute a source-only PowerShell archive as this
candidate. Local checks do not authorize installation, publication, or
redistribution.

## Check the source packaging path

- For a preview, run `./skills/New-AgentToolkitBundle.ps1 -WhatIf`. This does not synchronize references or write an archive.
- For a build, run `./skills/New-AgentToolkitBundle.ps1`. It refreshes the embedded general, PowerShell, and Shell coding references, then packages the skills selected in `skills/bundles/agent-toolkit/agent-toolkit.json`.

The default output is `skills/_bundles/agent-toolkit-<version>.plugin.zip`.
Use a distinct scratch output directory for source diagnostics, never the
authenticated candidate directories. Follow [Retain release candidates](../../../skills/README.md#retain-release-candidates)
for the authenticated output layout and verification steps.

The wrapper reports selection additions, removals, and moves and checks their release notes. Before replacement, the packager compares the staged archive with the previous local archive, ignoring ZIP timestamps and the bundle manifest's generation time. Any content change requires a newer version and a matching changelog section. Review the notes for accuracy.

If the baseline is missing or unreadable, review available Git history and report that the comparison is incomplete before using `-AllowMissingBaseline`. Preview checks the selection and inputs without writing files. It cannot compare a staged archive.

The configuration's `description` supplies the host descriptions, with a 1,024-character limit. `shortDescription` supplies the OpenAI interface short description and must be one line of at most 240 characters for package validation; public directory submission has stricter limits. The separate Copilot template supplies its own name and description fields. Preview parses and checks the template, but does not perform full host schema validation.

## Build the Matt Pocock bundle

Use this workflow when the user names Matt Pocock, the `matt-pocock` bundle, or its configuration. Its archive is `skills/_bundles/matt-pocock.plugin.zip`.

1. Read `skills/bundles/matt-pocock/matt-pocock.json`, its matching changelog, the previous local archive when present, and the current upstream checkout under `skills/community/mattpocock`. Check the configured selection, upstream remote and commit, working-tree status, and archive manifest. Do not discard source changes or assume the local archive matches the installed ChatGPT version.
2. Compare the archive's source-file hashes with the currently selected files and licenses, and review configuration and generated-entrypoint changes. If packaged content changed, including the personal adapter or upstream skill contents without a selection change, increment the version and add a matching changelog entry before building. Record the chosen upstream commit for upstream changes. `New-SkillArchive.ps1` does not enforce this version-and-changelog guard. If the archive baseline is missing or unreadable, report that the comparison is incomplete and use available Git history; do not infer that there were no changes.
3. Preview with `./skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/matt-pocock/matt-pocock.json -WhatIf`. After updating any required version and changelog, build with the same command without `-WhatIf`. Do not synchronize or modify Matt's upstream files as part of packaging.
4. Confirm `Packaged`, the expected archive path, and the reported skill and entry counts. Reopen the ZIP and check the root Copilot manifest and its icons, the OpenAI and Claude plugin manifests, their versions and skill paths, the OpenAI category and capabilities array, and the Copilot folder depth. Check root `bundle-manifest.json`, the configured peer skill inventory and provenance, file hashes, and license notices. Confirm Claude uses default skill discovery and no generated parent skill is present.
5. Report local packaging separately from import and interactive behavior in ChatGPT, Claude, and Copilot. The archive check does not prove host acceptance or that the host renders interactive questionnaires.

## Check the result

Read the command output and confirm the reported status is `Packaged`, the output path is the expected archive, and the archive exists. The packager reopens the ZIP and checks that its entries match the validated file plan. For either bundle, inspect root `manifest.json`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, their versions and referenced icons and skill folders, root `bundle-manifest.json`, and the selected skill inventory against the configuration and changelog.

Report the archive path, status, selected skill count, entry count, and any failures. Local archive checks do not establish acceptance or rendering in ChatGPT, Copilot, or Claude.

Before removing a worktree, check its ignored and untracked files for accepted ZIPs and required build inputs or evidence. Keep the verified release ZIP, checksum, and provenance outside all worktrees. Rehash the persistent copy before cleanup. Retain the worktree if required files have not been preserved.

## Scope

- Use `skills/New-AgentToolkitBundle.ps1` only for unified Agent Toolkit source diagnostics. Use the release-specific authenticated build for the local engineering candidate.
- Use `skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/matt-pocock/matt-pocock.json` for the Matt Pocock bundle and apply its manual release checks above.
- Preserve other bundles and source files. Do not commit, upload, or publish the archive unless the user asks.
- Project-maintenance skills live under `.github/skills/`; the packager only accepts explicit selections under `skills/personal/` or `skills/community/`, so these maintenance skills are not included in distributable bundles.
