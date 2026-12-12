# Agent Toolkit third-party notices

The Agent Toolkit plugin bundles four community skills. Each keeps its own license, and its license files ship inside that skill's folder. The root `LICENSE.txt` covers only the first-party material listed in `LICENSE-SCOPE.md`. It doesn't relicense anything listed here.

| Skill folder | Upstream source | Terms | License and notice files in this package |
| --- | --- | --- | --- |
| `skills/avoid-ai-writing/` | [PracticalSwan/agent-skills](https://github.com/PracticalSwan/agent-skills/tree/1d800c81c5af4eec2e8ed4a2bfb8adda4e76ceac/avoid-ai-writing) at `1d800c81c5af4eec2e8ed4a2bfb8adda4e76ceac` | MIT. Copyright (c) 2026 Conor Bronsdon, and copyright (c) 2026 Agent Skills contributors. | `skills/avoid-ai-writing/LICENSE.txt`, `skills/avoid-ai-writing/LICENSE.source.txt`, `skills/avoid-ai-writing/licenses/0-LICENSE.txt` |
| `skills/mermaid-diagrams/` | [softaworks/agent-toolkit](https://github.com/softaworks/agent-toolkit/tree/3027f20f3181758385a1bb8c022d4041dfb4de84/skills/mermaid-diagrams) at `3027f20f3181758385a1bb8c022d4041dfb4de84` | MIT. Copyright (c) 2026 Leonardo Flores. | `skills/mermaid-diagrams/licenses/0-LICENSE.source.txt` |
| `skills/technical-documentation/` | [wondelai/skills](https://github.com/wondelai/skills/tree/c37678106e63ef1c5472d848fb3d8b8c5b33fafe/technical-documentation) at `c37678106e63ef1c5472d848fb3d8b8c5b33fafe` | MIT for Wondel.ai's own material. Copyright (c) 2025 Wondel.ai sp. z o.o. Portions adapted from Google's developer documentation style guide and Technical Writing courses stay under CC BY 4.0, not MIT. The attribution section of its `SKILL.md` credits Google. | `skills/technical-documentation/licenses/0-LICENSE.source.txt`, plus the attribution section in `skills/technical-documentation/SKILL.md` |
| `skills/writing-clearly-and-concisely/` | [obra/the-elements-of-style](https://github.com/obra/the-elements-of-style/tree/05fc4f0d2b97b7c042dd9949ad658568e4a1324e) at `05fc4f0d2b97b7c042dd9949ad658568e4a1324e` | Upstream declares the skill public domain. The included text is *The Elements of Style* by William Strunk Jr. (1869–1946), from Project Gutenberg eBook 37134, which reproduces the 1920 Harcourt, Brace and Howe edition (copyright 1918, 1919, 1920). The text is public domain in the United States. | `skills/writing-clearly-and-concisely/LICENSE.source.txt` |

## Material adapted within Avoid AI Writing

PracticalSwan's `avoid-ai-writing` is Conor Bronsdon's [avoid-ai-writing](https://github.com/conorbronsdon/avoid-ai-writing/tree/cc1d34319b4cc599bf503b80d35d7442bcde8047) at `cc1d34319b4cc599bf503b80d35d7442bcde8047`, with edits. Its pattern reference and detector say that some patterns and example sentences are adapted from the projects below. Each project is published under the MIT License, so its copyright notice is reproduced here. The MIT permission text that applies to each one is the same as the text in `skills/avoid-ai-writing/LICENSE.txt`.

- [blader/humanizer](https://github.com/blader/humanizer): Copyright (c) 2025 Siqi Chen
- [Aboudjem/humanizer-skill](https://github.com/Aboudjem/humanizer-skill): Copyright (c) 2026 Adam Boudjemaa
- [brandonwise/humanizer](https://github.com/brandonwise/humanizer): Copyright (c) 2026 Brandon Wise

The skill's `README.md` also credits Wikipedia's "Signs of AI writing" page and other projects as research that informed the patterns.

## Material adapted within Technical Documentation

The release notes reference in `skills/technical-documentation/references/release-notes.md` follows [Keep a Changelog](https://keepachangelog.com/), which is published under the MIT License: Copyright (c) 2014 Olivier Lacan. The MIT permission text is the same as the text in `skills/technical-documentation/licenses/0-LICENSE.source.txt`.

## Changes from upstream

- `skills/avoid-ai-writing/SKILL.md`: three links to skills that this bundle doesn't include were removed from Related Skills. The packager moved the `version`, `last_updated`, and `tags` front-matter fields under `metadata`.
- `skills/avoid-ai-writing/`: demo and social preview images, evaluation cases, tests, corpus and dataset tooling, and the generated `SKILL.full.md`, `dist/`, and `cursor-rules/` copies are omitted. The skill's instructions, pattern reference, detector, style checker, examples, command-line tools, README, and license files are unchanged.
- `skills/writing-clearly-and-concisely/LICENSE.source.txt`: added by the bundle maintainer to record the upstream public-domain statement and text source. The upstream repository has no license file. That file names the upstream as `obra/elements-of-style` and the text as the 1918 edition. The upstream repository is `obra/the-elements-of-style`, and the text is the 1920 edition, as the table above shows.

## Not included

The plugin doesn't ship fonts, a Mermaid rendering engine, a browser, a Python interpreter, Word templates, or the external datasets that the Avoid AI Writing corpus catalog describes. Product and publication names identify their sources only. No trademark rights are granted.
