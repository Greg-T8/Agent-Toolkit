# Excalidraw Diagram Skill Bundle

Prepared: 2026-11-30

## Goal and current state

Add the upstream `excalidraw-diagram` skill to the Agent Toolkit bundle and build a new release. The selection and release metadata are prepared for version 1.3.24, but the archive has not been built because the skill has no license file.

## Decisions

- Keep the new skill selected at `community/coleam00/excalidraw-diagram` and describe Excalidraw diagram support in both bundle manifests.
- Do not invent a license or bypass the packager's licensing check.

## Constraints and key context

- The skill source is present locally at [excalidraw-diagram](skills/community/coleam00/excalidraw-diagram). Its nested Git checkout is at commit `8646fcc9f74f38539c6cdb4c969723336a96ddcd` and was clean when checked.
- Neither the local skill folder nor the [upstream repository](https://github.com/coleam00/excalidraw-diagram-skill) contains a license file. The Agent Toolkit packager requires a recognized license or notice for a community skill.
- The PowerShell 7 preview reported `Added: excalidraw-diagram`, then stopped with `No license file found for 'community/coleam00/excalidraw-diagram'. Review its licensing before packaging.`
- The existing [Agent Toolkit archive](skills/_bundles/agent-toolkit.plugin.zip) remains version 1.3.23 with 10 selected skills. The 1.3.24 release has not been built.
- `git diff --check` passed for the prepared changes.

## Open items

- Obtain a license or documented redistribution grant that covers the skill, then add the appropriate recognized `LICENSE` or `NOTICE` file.
- If no redistribution basis is available, ask whether to revert the pending bundle selection and description changes.

## Next steps

After the license basis is established, rerun `pwsh -NoLogo -NoProfile -File ./skills/New-AgentToolkitBundle.ps1 -WhatIf`, then build with the same command without `-WhatIf`. Verify the new archive's version, selected skill inventory, manifests, and file hashes.

## Sources and evidence

- [Bundle configuration](skills/bundles/agent-toolkit/agent-toolkit.json), [bundle changelog](skills/bundles/agent-toolkit/agent-toolkit.changelog.md), and [Copilot manifest](skills/bundles/agent-toolkit/copilot-manifest.json) checked on 2026-11-30; they contain the prepared 1.3.24 changes.
- [Bundle build script](skills/New-AgentToolkitBundle.ps1) and [build workflow](.github/skills/build-skill-bundle/SKILL.md) define the preview and packaging commands.
- The upstream repository was opened on 2026-11-30 and its root file listing showed no license file.

## Prompt for the next provider

Continue the Agent Toolkit 1.3.24 release. First confirm a license or documented grant that permits redistribution of `excalidraw-diagram`, and include its appropriate notice. Then run the preview and build, verify the archive, and report the archive path and any remaining host-import checks. If no redistribution basis is available, ask whether to remove the pending selection and release metadata changes.
