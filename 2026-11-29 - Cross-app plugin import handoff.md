# Cross-App Plugin Import Handoff

Prepared: 2026-11-29

## Goal and current state

Maintain one Agent Toolkit plugin ZIP for ChatGPT, Claude, and Microsoft 365 Copilot. The current locally built archive is version 1.3.21 at `skills/_bundles/agent-toolkit.plugin.zip`. Its ChatGPT import has not yet been reported.

## Confirmed behavior and decisions

- Claude initially listed nested skills but returned “Unknown skill” when invoking `agent-toolkit:groundme`. Version 1.3.19 added explicit paths for all ten embedded skills to `.claude-plugin/plugin.json`, retaining their existing locations and sibling references. The user confirmed this fixed Claude.
- ChatGPT rejected 1.3.19 with an error that `interface.category` must not be empty, although the inspected archive omitted that field. Version 1.3.20 set it to `Productivity`.
- The user then reported that ChatGPT rejected 1.3.20 because `interface.capabilities` must be a list of strings. Version 1.3.21 supplies an empty array, which the OpenAI field reference permits for the Codex format.
- Prior Copilot screenshots showed that the skill upload flow rejected an archive with multiple `SKILL.md` files, while plugin publishing rejected an older archive for excessive folder nesting. The 1.3.16 Copilot-only archive displayed its icon. The combined archive still needs a Copilot plugin-publishing test.
- Keep the single-ZIP approach and preserve the Claude skill declarations. The Copilot manifest's placeholder privacy and terms URLs were requested in the earlier handoff.

## Verification and open items

The 1.3.21 package preview and local regression checks passed, including checks for the serialized capabilities array, Claude skill paths, and Copilot folder depth. Inspection found 124 archive entries and 116 matching recorded file hashes. These checks do not prove host import or runtime behavior.

The user has not reported whether 1.3.21 imports into ChatGPT. Test that version next; if it fails, capture the exact error and check the manifest against OpenAI's current field reference. Then test the same ZIP through Copilot's plugin publishing flow and check the icon and skill behavior. Do not infer current host acceptance from local checks or older versions.

The repository has uncommitted packaging changes and untracked files, including a prior cross-app handoff. Inspect the current working tree and preserve unrelated work. Do not upload, publish, or commit without the user's instruction.

## Sources and evidence

- Conversation: user-reported Claude success and ChatGPT import errors; prior Copilot screenshots.
- `skills/bundles/agent-toolkit/agent-toolkit.changelog.md`, `agent-toolkit.json`, `skills/New-SkillArchive.ps1`, `skills/tests/Test-SkillArchiveRelease.ps1`, and `skills/_bundles/agent-toolkit.plugin.zip`, checked 2026-11-29.
- `2026-11-29 - Agent Toolkit cross-app plugin.md`: earlier context on the single-ZIP decision and 1.3.18 state, checked 2026-11-29.
- [OpenAI plugin submission field reference](https://developers.openai.com/plugins/deploy/submission#automatically-provide-submission-and-review-information), checked 2026-11-29: lists required Codex interface fields and permits an empty capabilities array.
- [Claude Code plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference), checked 2026-11-29: documents explicit skill directory paths alongside default discovery.

## Prompt for the next provider

Continue troubleshooting the single Agent Toolkit ZIP across ChatGPT, Claude, and Copilot. First establish the result of importing version 1.3.21 into ChatGPT. Preserve the Claude discovery fix and existing uncommitted work. Distinguish local archive validation from observed host behavior, and use the exact current error and official host documentation to guide any further changes.
