# Agent Toolkit Cross-App Plugin

Prepared: 2026-11-29

## Goal and current state

Create and use one Agent Toolkit plugin ZIP across ChatGPT, Microsoft 365 Copilot, and Claude, including the Agent Toolkit icon. The current local bundle is version 1.3.18 at `skills/_bundles/agent-toolkit.plugin.zip`.

The 1.3.16 Copilot-specific archive displayed the icon in Copilot. The user wants a single archive for all apps. A unified archive was built at 1.3.17, but ChatGPT rejected it because `.codex-plugin/plugin.json` lacked the required `interface.shortDescription`. The packager and configuration were updated, and the standard unified archive was rebuilt at 1.3.18 with that field and related interface metadata.

## Decisions and confirmed behavior

- Keep `skills/bundles/agent-toolkit/copilot-manifest.json`; it is the template for root `manifest.json` in the combined archive.
- The unified ZIP includes the Copilot root manifest and icons, `.codex-plugin/plugin.json` for OpenAI compatibility, `.claude-plugin/plugin.json` for Claude, and the composed skill under `skills/agent-toolkit/`.
- The 1.3.16 Copilot-only archive showed the icon in Copilot. The combined 1.3.17 upload was rejected by ChatGPT for the missing `interface.shortDescription`.
- Version 1.3.18 adds a one-line 46-character `shortDescription`, `longDescription`, `displayName`, and `developerName` to the OpenAI compatibility manifest.
- Privacy and terms links in the Copilot manifest use `https://agent-toolkit.invalid/privacy` and `https://agent-toolkit.invalid/terms`, at the user's request for dead links.

## Validation and limits

The 1.3.18 archive was rebuilt locally. Inspection confirmed all three manifests report version 1.3.18, the Copilot manifest references both packaged icons and the skill folder, all 10 selected skills are present, and 116 recorded file hashes match. A package preview and a test rejecting an overlong short description also passed.

These checks do not establish that each app accepts or renders the combined archive. Copilot icon rendering was observed with 1.3.16, not 1.3.18. The Claude icon behavior remains unverified. The 1.3.18 ChatGPT upload outcome is not yet known.

## Next steps

1. Upload `skills/_bundles/agent-toolkit.plugin.zip` version 1.3.18 to ChatGPT and confirm it passes validation.
2. Import that same ZIP into Copilot and Claude, then confirm each app displays the icon and loads the plugin.
3. If an app rejects the archive, capture its exact error and adjust the host-specific packaging while preserving the single-ZIP goal.

## Sources checked

- `skills/bundles/agent-toolkit/agent-toolkit.json` and `skills/bundles/agent-toolkit/agent-toolkit.changelog.md` (local, checked 2026-11-29).
- `skills/New-SkillArchive.ps1` and `skills/_bundles/agent-toolkit.plugin.zip` (local packager and built archive, checked 2026-11-29).
- OpenAI Developers, [Package your plugin](https://developers.openai.com/plugins/build/plugins), checked 2026-11-29; documents root `plugin.json` and the `.codex-plugin/plugin.json` compatibility fallback.
- User-provided screenshots show the Copilot icon on the 1.3.16 Copilot-specific archive and the 1.3.17 ChatGPT validation error.

## Prompt for the next provider

Continue the single-ZIP Agent Toolkit packaging work. First inspect the current archive and configuration. Test the exact 1.3.18 ZIP in ChatGPT, Copilot, and Claude, and address any reported import errors while preserving each app's manifest layout and the user's single-plugin-file goal. Do not claim cross-app compatibility until each app has been tested.
