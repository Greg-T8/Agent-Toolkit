# Matt Pocock Skills bundle changelog

## 0.3.14 - 2026-12-01

- Add `triage` and its agent brief and out-of-scope references to the bundle.
- Extend the adapter to configure category labels, read project triage settings, and handle local Markdown issues.

## 0.3.13 - 2026-12-01

- Clarify the setup review instruction and specification delivery guidance.

## 0.3.12 - 2026-12-01

- Add `setup-matt-pocock-skills` and its tracker and domain templates to configure engineering workflows in a project repository.
- Route setup requests through the adapter and use existing project configuration when preparing specifications.

## 0.3.11 - 2026-12-01

- Refresh the selected upstream skills from `mattpocock/skills` at commit `fe3b143d813e0d9f0b22531e4e4c5f239745d643`. The included `domain-modeling` skill now removes optional ADR Status metadata and defines how to replace an ADR when a decision changes.

## 0.3.10 - 2026-11-30

- Remove the generated parent skill and use Claude's default skill discovery.
- Store bundle provenance at the archive root and list only selected skills for Copilot.

## 0.3.9 - 2026-11-29

- Package the parent and six selected skills as peers for individual discovery across supported hosts.
- Preserve explicit-invocation intent in packaged instructions where Copilot does not accept Claude's enforcement field; host enforcement is not retained.
- Use version 0.3.9 to distinguish this release from the separate Copilot peer test labeled 0.3.8.

## 0.3.7 - 2026-11-29

- Package separate Copilot, OpenAI, and Claude manifests in one archive, with explicit Claude skill paths.
- Reuse the Agent Toolkit Copilot icons and include bundle-specific Copilot metadata.
- Preserve upstream license text with the packager's updated license filenames.

## 0.3.6 - 2026-11-29

- Package extensionless licenses as text files for Copilot compatibility.

## 0.3.5 - 2026-11-29

- Reduced embedded folder depth for Copilot import and updated the adapter's layout guidance.

## 0.3.4 - 2026-11-27

- Default `to-spec` delivery to a native Google Doc when the project's established document format supports it, while honoring explicit publication conditions.
- Separate Google Doc delivery from issue publication and report each outcome independently.

## 0.3.3 - 2026-11-27

- Ground `to-spec` in Google Workspace documents and trackers alongside repositories, and separate source discovery from issue publication.
- Preserve test-seam confirmation and report missing sources, code evidence, tracker configuration, and unpublished specifications.

## 0.3.2 - 2026-11-27

- Apply the Agent Toolkit editorial and Google Docs design guidance to adapter workflows, with glossary structure, formatting, source, and verification checks.

## 0.3.1 - 2026-11-27

- Renamed `grill-interview-adapter` to `matt-pocock-adapter` to accommodate additional upstream workflows.

## 0.3.0 - 2026-11-27

- Added upstream `to-spec` at commit `6f7f7831a625f040a8e06a0e7954826b87ce775a` to synthesize conversations into specifications.
- Extended the adapter to route `to-spec`, preserve its test-seam confirmation, and handle tracker and label configuration when the upstream setup skill is unavailable.

## 0.2.0 - 2026-11-27

- Added `grill-interview-adapter` and routed interview requests through it, preserving the upstream skills unchanged.
- Added whole-round questionnaire and Markdown fallback guidance, direct dependency loading, and support for designated native project documents.

## 0.1.0 - 2026-11-27

- Added `grill-me` and `grill-with-docs`, with their `grilling` and `domain-modeling` dependencies, from Matt Pocock's upstream repository at commit `6f7f7831a625f040a8e06a0e7954826b87ce775a`.
- This is Greg's independent packaging of upstream skills. The composed plugin and its cross-skill invocation require testing in ChatGPT.
