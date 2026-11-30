# Agent Toolkit Plugin Parent Skill

Prepared: 2026-11-30

## Goal and current state

Greg is evaluating the extracted Agent Toolkit plugin after its skills were restructured as peers. He wants to understand whether the generated `agent-toolkit` parent skill is still needed because it appears as a separate selectable skill that he does not intend to invoke.

The conversation has been a read-only review. No plugin, source, or configuration changes have been requested or made. The recommendation to remove the parent is a proposal, not an approved implementation.

## Findings

- The extracted version 1.3.22 bundle has 11 peer skill folders: the generated parent and ten selected skills. The parent lists and routes to the ten peers; its broad description can also cause a host to select it automatically.
- The selected skills have their own names, descriptions, and instructions. A search of the extracted skills found no references from the other skills to the parent `SKILL.md`. Removing the parent appears reasonable if each host discovers the ten peers successfully; live discovery and invocation remain unverified.
- The generated parent contains release history and its folder contains `bundle-manifest.json`, which records selected sources, provenance, and hashes. The packager generates the parent and expects the manifest at that location for archive comparison. Removing the folder alone would leave build and provenance assumptions unresolved.
- Microsoft 365's root Teams-schema `manifest.json` explicitly lists all 11 skill folders. Claude's `.claude-plugin/plugin.json` explicitly lists ten peers, while Claude documents default discovery under root `skills/`; manifest skill paths supplement the default. Codex's `.codex-plugin/plugin.json` points to `./skills/`. These are separate host formats, not a shared manifest. GitHub Copilot's plugin formats are distinct from Microsoft 365's app manifest.
- The root Microsoft manifest contains placeholder `.invalid` privacy and terms URLs. Acceptance by a publishing flow has not been verified.

## Open items and proposed next steps

1. Decide whether to remove the parent while retaining the Agent Toolkit plugin identity. Greg has questioned its purpose but has not authorized the change in this conversation.
2. If authorized, inspect the current packager and release checks before designing the change. Preserve provenance and hashes in a suitable location, update any references and the Microsoft skill list, and review the packaging documentation. Consider effects on other bundles that share the packager, especially Matt Pocock's routing adapter.
3. Test discovery and invocation of the ten peer skills in each intended host. Static archive checks do not prove import or runtime behavior. Confirm whether Claude's overlapping default and explicit paths affect discovery.

## Sources and evidence

Checked 2026-11-30:

- [Repository README](./README.md): repository scope and packaging overview.
- [Extracted parent skill](./skills/_bundles/agent-toolkit.plugin/skills/agent-toolkit/SKILL.md): generated router, individual descriptions, and embedded changelog.
- [Bundle configuration](./skills/bundles/agent-toolkit/agent-toolkit.json) and [changelog](./skills/bundles/agent-toolkit/agent-toolkit.changelog.md): ten selected skills and version 1.3.22 peer layout.
- [Packager](./skills/New-SkillArchive.ps1) and [unified build](./skills/New-AgentToolkitBundle.ps1): generated entry point and provenance comparison assumptions. Reinspect current code before changing it.
- [Microsoft manifest](./skills/_bundles/agent-toolkit.plugin/manifest.json), [Claude manifest](./skills/_bundles/agent-toolkit.plugin/.claude-plugin/plugin.json), [Codex manifest](./skills/_bundles/agent-toolkit.plugin/.codex-plugin/plugin.json), and [bundle provenance](./skills/_bundles/agent-toolkit.plugin/skills/agent-toolkit/bundle-manifest.json): extracted layout. Generated bundles are excluded from Git and may not exist on another machine.
- [Claude plugin reference](https://code.claude.com/docs/en/plugins-reference) and [OpenAI plugin packaging guide](https://developers.openai.com/plugins/build/plugins): host discovery and manifest formats. Recheck current documentation before relying on implementation details.

## Prompt for the next provider

Continue the Agent Toolkit plugin discussion from the findings above. Confirm the current repository and extracted bundle state before drawing implementation conclusions. Ask what Greg wants to do if authorization remains unclear; do not treat the proposed removal as already approved. If asked to implement it, preserve the ten peer skills and provenance, examine shared packager effects, and distinguish static checks from live host testing.
