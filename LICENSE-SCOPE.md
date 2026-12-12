# License scope

The MIT License in [`LICENSE`](./LICENSE), packaged in the Agent Toolkit plugin as `LICENSE.txt`, applies only to the first-party material listed under [Covered material](#covered-material). Everything listed under [Not covered](#not-covered) keeps its own terms, or isn't licensed at all. The license doesn't apply to everything in this repository or in the Agent Toolkit plugin.

The copyright holder, Greg Tate, confirms ownership of the covered material and authority to license it. Every commit in this repository's history is by Greg Tate. Some of the material was written with the help of coding agents under Greg Tate's direction.

## Covered material

These paths are covered unless an exclusion below names them.

| Material | Repository paths | Paths in the Agent Toolkit plugin |
| --- | --- | --- |
| Coding and governance instructions | `instructions/**` | Not packaged |
| Personal skills | `skills/personal/**` | `skills/coding-guidelines/**`, `skills/diagram-design/**`, `skills/excalidraw-svg/**`, `skills/recap/**`, `skills/editorial-style/**`, `skills/google-workspace-design/**` |
| Packaging and delivery tooling, including the script verifier, manifest helper, loader template, and delivery protocol | `skills/*.ps1`, `skills/pilots/**` | Delivery copies under `skills/excalidraw-svg/` and `skills/editorial-style/` |
| Bundle configuration, release notes, notice index, and plugin icons with their generator | `skills/bundles/**` | `manifest.json`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `bundle-manifest.json`, `THIRD-PARTY-NOTICES.md`, `LICENSE-SCOPE.md`, `assets/icon.png`, `color.png`, `outline.png` |
| Tests and test fixtures, including the crop and flip test images | `skills/tests/**`, except hosted evidence | `skills/excalidraw-svg/references/crop-flip/**` |
| Documentation | `README.md`, `AGENTS.md`, `LICENSE-SCOPE.md`, `skills/README.md`, `docs/**`, `.github/**` | Not packaged |

### Editorial Style and the Deliverable Accelerator

The Editorial Style skill carries over editorial conventions and checker code from Greg Tate's Deliverable Accelerator. The conventions are in `skills/personal/writing/editorial-style/SKILL.md` and `references/`. `scripts/editorial_check.py` is ported from the Accelerator's `qeditorial.py`. Greg Tate confirms ownership of this material and authority to license it under these terms, and approves its inclusion.

The skill's reference files summarize and cite the Microsoft Writing Style Guide, the Google developer documentation style guide, GOV.UK and U.S. federal plain-language guidance, and *The Chicago Manual of Style*. Greg Tate's own summaries, rules, and examples are covered. Any passage quoted or closely adapted from those publications stays under its publisher's terms. Citing a publication doesn't license it.

Portions of `references/authorities/google-developer-documentation.md` are modifications based on work created and shared by Google and used according to terms described in the [Creative Commons Attribution 4.0 License](https://creativecommons.org/licenses/by/4.0/). The source is the [Google developer documentation style guide](https://developers.google.com/style) and Google's [Technical Writing One](https://developers.google.com/tech-writing/one) course. Those portions stay under CC BY 4.0. This is an independent summary, not endorsed by Google.

### Plugin icons

`skills/bundles/agent-toolkit/generate_icons.py` draws the three plugin icons from rectangles and line segments. It uses only the Python standard library and reads no existing artwork, icon set, font, or image service. The generator was written with a coding agent under Greg Tate's direction. The icons are covered to the extent that copyright exists in them. Artwork this simple may not be protectable. They replace earlier icons whose origin isn't confirmed. Those earlier icons aren't covered.

## Not covered

| Material | Paths | Status |
| --- | --- | --- |
| Community skills | `skills/community/**`, which isn't tracked in this repository. In the plugin: `skills/avoid-ai-writing/**`, `skills/mermaid-diagrams/**`, `skills/technical-documentation/**`, `skills/writing-clearly-and-concisely/**` | Each keeps its upstream license. See `THIRD-PARTY-NOTICES.md` in the plugin and the license files in each skill folder. |
| Skills from other publishers that a bundle selects | Skills that `skills/bundles/matt-pocock/matt-pocock.json` selects from the upstream repository | The upstream license applies. Only the configuration and the personal adapter are covered. |
| Earlier plugin icons | Versions of `skills/bundles/agent-toolkit/agent-toolkit.png`, `color.png`, and `outline.png` in this repository's history before the generated icons. In plugin versions 1.3.67 and earlier: `assets/icon.png`, `color.png`, `outline.png` | Not licensed. The creator and source of that artwork aren't confirmed. |
| Hosted acceptance evidence | `skills/tests/fixtures/*.zip` and `skills/tests/fixtures/excalidraw-svg-hosted-1.2.0/**` | Not licensed. These archives hold output that third-party AI hosts and renderers produced during testing. |
| Publications, products, and trademarks | Names and quoted text from cited style guides, products, and services | No rights are granted. Names identify sources only. |
| Linked Google Docs, Sheets, and Drive folders | Documents that `skills/personal/documents/google-workspace-design` links to | Not part of this repository and not licensed by it |
