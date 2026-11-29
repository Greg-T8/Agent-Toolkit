# Agent Toolkit

Agent Toolkit is Greg Tate's collection of instructions, skills, and tools for coding agents and other AI assistants. Use this repository to find task guidance, maintain personal skills, or package selected skills for ChatGPT.

## Find guidance

- [Coding and Azure governance instructions](./instructions/) contain general standards and specialist guides for PowerShell, Python, Shell, Terraform, and Azure governance. Read the general guide and any applicable specialist guide before editing code.
- [Personal skills](./skills/personal/) provide task guidance for coding, Azure infrastructure, diagrams, documents, planning, portable conversation handoffs, and writing. Each skill's `SKILL.md` describes when to use it and links to its supporting material.
- [Conversation grounding prompts](./grounding/) provide standalone instructions for creating a context-transfer document. The [groundme skill](./skills/personal/productivity/groundme/SKILL.md) creates a concise, source-aware handoff for another AI provider.

## Package skills for ChatGPT

The [skill packaging guide](./skills/README.md) explains prerequisites, build and preview commands, bundle configuration, import, and release checks. The repository has two configured bundles:

- [Agent Toolkit](./skills/bundles/agent-toolkit/agent-toolkit.json) combines writing and documentation guidance with coding, planning, Google Workspace design, portable conversation handoffs, and Mermaid diagrams.
- [Matt Pocock Skills](./skills/bundles/matt-pocock/matt-pocock.json) packages selected upstream interview and specification workflows through a personal adapter.

Community skills are maintained as local checkouts under `skills/community/` and are excluded from this repository's Git tracking. The packager does not fetch them. Generated archives are written to `skills/_bundles/`, which is also excluded from Git. Local archive validation does not verify ChatGPT import or runtime behavior.

The bundle configuration selects personal and locally checked-out community skills. The packager reads the selection and creates a local archive. GitHub displays the exported PNG; the [Excalidraw source](./assets/agent-toolkit-packaging.excalidraw) is included for editing.

![Personal skills, community skill checkouts, and bundle configuration feed the packager, which creates a local plugin archive.](./assets/agent-toolkit-packaging.png)

## Use the workspace

The [Visual Studio Code workspace](./Agent-Toolkit.code-workspace) opens this repository alongside other local agent configuration folders and the Deliverable Accelerator. Its relative paths reflect Greg's Windows environment, so adjust them for another machine. The workspace file is excluded from Git.
