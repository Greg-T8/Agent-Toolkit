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

The Agent Toolkit bundle configuration selects personal and locally checked-out community skills. The unified build refreshes embedded coding-guideline references, then packages the selected skills into a local plugin archive. The Mermaid diagram keeps this workflow editable in the README.

```mermaid
%% Show how selected skill sources move through the unified build into a local archive.
%% Use neutral connectors and readable text on the light README canvas.
%%{init: {"theme": "base", "themeVariables": {"background": "#FFFFFF", "primaryColor": "#EEF1F4", "primaryTextColor": "#24303F", "primaryBorderColor": "#5F6B7A", "lineColor": "#5F6B7A", "edgeLabelBackground": "#FFFFFF", "fontFamily": "Segoe UI, Roboto, Arial, sans-serif", "fontSize": "18px"}}}%%
flowchart LR
    Personal[Personal skills] -->|selected in| Config[Bundle configuration]
    Community[Community skill checkouts] -->|selected in| Config
    Config -->|drives| Build[Unified Agent Toolkit build]
    Build -->|refreshes| Guidance[Coding-guideline references]
    Guidance -->|then| Package[Package selected skills]
    Package -->|creates| Archive[Local plugin archive]

    classDef neutral fill:#EEF1F4,stroke:#5F6B7A,color:#24303F,stroke-width:1.5px
    classDef process fill:#EAF2FD,stroke:#1D5FBF,color:#24303F,stroke-width:1.5px
    classDef output fill:#EDF6F5,stroke:#0B7A75,color:#24303F,stroke-width:1.5px

    class Personal,Community,Config,Guidance neutral
    class Build,Package process
    class Archive output
```

## Use the workspace

The [Visual Studio Code workspace](./Agent-Toolkit.code-workspace) opens this repository alongside other local agent configuration folders and the Deliverable Accelerator. Its relative paths reflect Greg's Windows environment, so adjust them for another machine. The workspace file is excluded from Git.
