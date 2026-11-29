# Agent Toolkit

Agent Toolkit is Greg Tate's collection of instructions, skills, and supporting tools for working with coding agents and other AI assistants. Use this repository to find guidance for a task, maintain personal skills, or package selected skills for ChatGPT.

## Find guidance

- [Coding and Azure governance instructions](./instructions/) contain general standards and specialist guides for PowerShell, Python, Shell, Terraform, and Azure governance. Read the general guide and any applicable specialist guide before editing code.
- [Personal skills](./skills/personal/) provide task-specific guidance for coding, Azure infrastructure, diagrams, documents, planning, and writing. Each skill's `SKILL.md` describes when and how to use it.
- [Conversation grounding prompts](./grounding/) provide instructions for creating a context-transfer document and resuming work from one.

## Package skills for ChatGPT

The [skill packaging guide](./skills/README.md) explains the prerequisites, build and preview commands, bundle configuration, import process, and release checks. It covers two configured bundles:

- [Agent Toolkit](./skills/bundles/agent-toolkit/agent-toolkit.json) combines writing, documentation, planning, Google Workspace design, and coding guidance.
- [Matt Pocock Skills](./skills/bundles/matt-pocock/matt-pocock.json) packages selected upstream interview and specification workflows with a personal adapter.

Community skills are maintained as local checkouts under `skills/community/` and are excluded from this repository's Git tracking. The packager does not fetch them. Generated archives are written to `skills/_bundles/`, which is also excluded from Git. Local archive validation does not verify ChatGPT import or runtime behavior.

## Use the workspace

The local Visual Studio Code workspace includes this repository and other agent configuration folders. Its paths reflect Greg's Windows environment, so adjust them for another machine. The workspace file is excluded from Git.
