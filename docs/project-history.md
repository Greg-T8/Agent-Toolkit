# Agent Toolkit project history

This document summarizes how the Agent Toolkit reached its current state. It covers the Excalidraw renderers, hosted script delivery, publication-safe recaps, the repository and rights cleanup, and the open work. It's a synthesis of the ChatGPT development conversation in [the transcript](./Excalidraw%20Skill%20Development%20-%20ChatGPT%20Transcript.md), which runs to 127 turns between 2026-12-06 and 2026-12-12.

Treat this as orientation, not evidence. Version records, acceptance records, and completion records in this repository, in GitHub Releases, and in the private [`Agent-Toolkit-records`](https://github.com/Greg-T8/Agent-Toolkit-records) repository are authoritative where they differ. References below to the local `Agent-Toolkit.releases` directory describe where things stood at the time; that directory was retired in favor of GitHub Releases and `Agent-Toolkit-records` (see [docs/adr/0001-github-releases-and-private-records-repository.md](./adr/0001-github-releases-and-private-records-repository.md)). The transcript lists attachments and screenshots by name only, so some results are known only from ChatGPT's summaries of them.

## How work is done

- **Hosts:** Codex in VS Code (GPT-6.2-Sol, 500K context) does local development in dedicated worktrees. ChatGPT Web (GPT-6.2, High reasoning) runs hosted acceptance tests on the imported plugin. Claude Code ran part of Task 06.
- **Acceptance:** local verification is not hosted acceptance. Acceptance is usually scoped. Functional behavior passes, while strict, quality, or redistribution gates stay open and are recorded.
- **Task IDs:** tasks are numbered 01 to 06, with letters and suffixes for subtasks (for example 04G-1, 05E-5A-R, 05M-R). Each task gets a prompt file, a model and reasoning level, and a decision gate.
- **Release model:** packages and evidence live in `C:/Users/gregt/LocalCode/Agent-Toolkit.releases`, outside the repository. Released artifacts are immutable, so any change to package bytes means a new version.

## Excalidraw Full could not run in hosted ChatGPT (turns 1 to 18)

- `excalidraw-full` wraps the official Excalidraw exporter (`@excalidraw/excalidraw` 0.18.1, Node.js, and Playwright). Agent Toolkit 1.3.46 bundled its JavaScript and fonts offline, but hosted ChatGPT reported an unreadable runtime asset.
- Probes showed that installed skill resources can deliver text (`SKILL.md`, JavaScript, Base64, chunked text) but not raw binary or gzip files. The 20,215,193-byte `scripts/native-runtime.json.gz` failed with "Resource not readable." No resource-to-filesystem transfer exists.
- Browser startup that relied on navigation also failed. Switching to `page.setContent()` fixed that locally.
- The runtime worked when extracted from a ZIP attached to the chat. You ruled out attachment delivery for production, because installing the plugin must be the only setup step. You also ruled out MCP and any hosted service, because you don't want to run infrastructure.
- One earlier "success" was a `gpt-image` picture, identified by its C2PA metadata. From then on, silent substitution of any renderer or image generator was prohibited, and native rendering had to be proven.
- Hosted Full was classified as blocked by a platform limitation.

## Excalidraw SVG becomes the renderer (turns 18 to 41)

Excalidraw SVG is an independent skill: `render_scene.py`, a Python compiler that turns an Excalidraw scene into SVG, rasterized by Chromium (the default, through Python Playwright) or CairoSVG. It's never labeled native. Hosted ChatGPT provides Python 3.13.5, Chromium 144.0.7559.96, Playwright 1.57.0, CairoSVG 2.8.2, and Pillow.

| Agent Toolkit | Excalidraw SVG | What changed |
| --- | --- | --- |
| 1.3.51 | First release | Compiler of 24,703 bytes runs without attachments. |
| 1.3.52 | 1.1.0 | Font fallback chains; canvas use rose from about 69% to 98%. |
| 1.3.53 | 1.1.1 | CairoSVG opaque-edge fix (`background_color`). |
| 1.3.55 | 1.2.0 | Translucent backgrounds, alpha fills and strokes, frames, clipping, selected-frame export, and automatic recap renderer selection. |
| 1.3.57 | 1.3.0 | Embedded PNG and JPEG images. |
| 1.3.58 | 1.3.1 | Accessible frame profile (border `#64748b`, label `#475569`) for white and light backgrounds. |
| 1.3.59 | 1.3.2 | Frame bounds measured from fonts with `text_bounds()` instead of estimated. |
| 1.3.60 | 1.4.0 | Image crop and flip. |

Key decisions:

- Keep one distributed compiler; don't modularize or minify without measured benefit.
- Fail closed: never run a script that fails its whole-file SHA-256 check against the release manifest.
- Fix layout in the compiler, never by cropping the rendered PNG.
- Word recaps use an opaque white background by default.
- Cropping and clipping are not redaction.

1.3.60 was accepted as the Chromium Word publication baseline. Cross-backend acceptance stayed open because of CairoSVG defects.

## Hosted script delivery (turns 39 to 59)

- **Problem:** hosted ChatGPT had to retype each script into the sandbox. Staging the compiler took 189 to 290 seconds and often needed several attempts because of transcription errors. The editorial checker (`editorial_check.py`, 34,604 bytes) had the same problem, so delivery became a toolkit-wide concern.
- **1.3.61:** a shared delivery pilot added per-block hashes (24 compiler blocks, 13 checker blocks) and a shared verifier. Recovery improved, but cold staging didn't get faster.
- **Library reuse (04B):** files that ChatGPT generated in one conversation persist in the ChatGPT Library and can be recovered in another, without attachments. Filename search misses them; a ZIP-filtered metadata listing finds them.
- **1.3.62 and 1.3.63:** a compact trust record (1,046 bytes) and an independent loader (5,368 bytes) are staged from the installed plugin. They authenticate a six-file delivery cache in the Library: the compiler, the checker, the verifier, the host helper, and two release manifests. Routine staging fell to 6,414 bytes, with no executable bytes retyped.
- The cache isn't visible in the Library in the same session that creates it, but a fresh conversation finds it. Release upgrades migrate the cache, reusing unchanged files by hash.
- Formal latency benchmarking was suspended after three trials with deviations and hosted startup noise.
- **04I:** an ordinary request ("Use the recap skill…") recovered, authenticated, and ran everything. 1.3.63 was accepted as the scoped shared-delivery baseline.

## Publication-safe recaps (turns 60 to 80)

- **1.3.64 (Excalidraw SVG 1.5.0):** the opt-in `--flatten-png` option writes a PNG with no scene data or source assets, only IHDR, IDAT, and IEND chunks, and zeroed RGB under transparent pixels. It fails closed and keeps any existing file on failure. Hosted tests that would bypass the delivery contract were blocked, so the sanitizer was verified locally (05C).
- **1.3.65:** Word recaps embed flattened PNGs by default, with editable sources delivered separately. Hosted runs showed the recap never actually delivered the separate sources, because the guidance required them only indirectly.
- **1.3.66:** an explicit delivery-mode table and a check of the final response before replying fixed it. Default mode delivers Word plus a labeled source ZIP, and publication-only mode delivers Word alone. Explicit page breaks were also found to cause sparse pages.
- 1.3.66 was accepted as the scoped publication-workflow baseline (05F).

## Repository, release, and rights cleanup (turns 81 to 121)

- **Lost build output:** Codex removed the worktree that held the 1.3.66 ZIPs, and branch context was lost. The source was intact on `agents/manifest-delivery-optimization`, and the ZIP was rebuilt byte for byte. The response was the `Agent-Toolkit.releases` folder, one branch per task, and the lifecycle and completion-record rules in [AGENTS.md](../AGENTS.md).
- **Licensing review (05I):** 269 entries. All 44 unmet notice obligations were in Excalidraw Full. Excalidraw Lite was adapted from Cole Medin's repository without a license grant.
- **Retirement (05J, 1.3.67):** you retired Lite and Full. Excalidraw SVG is the only Excalidraw renderer and Mermaid remains. The package shrank 95%, to 10 skills.
- **History rewrite (05L to 05O):** `git-filter-repo`, rehearsed in an independent clone, removed 24 paths and 39 blobs, including a 20 MB diagnostic ZIP that contained the Full runtime. GitHub `main` was replaced with a lease-protected force-push to `6a6412d`. The local checkout was replaced with a fresh clone, and the old one was archived. VS Code's `chat.agentSkillsLocations` and `chat.instructionsFilesLocations` settings were found to lock repository folders.
- **Community skills (05P):** Writing Clearly and Concisely, Avoid AI Writing, Mermaid Diagrams, and Technical Documentation were restored from the archive at pinned revisions.
- **Rights remediation (05Q and 05R, 1.3.68):** scoped MIT license, `LICENSE-SCOPE.md`, `THIRD-PARTY-NOTICES.md`, generated icons (`generate_icons.py`), and 40 unused Avoid AI Writing files removed. You confirmed you own the editorial conventions and checker code that Editorial Style carries over from an earlier project.
- **Shared Git directory incident:** an accidental `git init` in a scratch copy rewrote the primary `.git/config`, because `robocopy /XD .git` doesn't exclude a worktree's `.git` file. No damage was found, and AGENTS.md now has the "Protect the shared Git directory" rule.
- **Hosted acceptance (05S):** the 1.3.68 cache migrated directly from 1.3.66 with no executable bytes retyped. Default and publication-only recaps both passed functionally, but strict gates failed. The source ZIP label wasn't the required wording, and the editorial checker rejected the date-prefixed title.
- **05T and 05U:** 1.3.68 was accepted as the scoped functional baseline, `main` was fast-forwarded locally to `0f4e839`, and the remediation worktree was removed.

### Package sizes

| Version | Bytes | ZIP entries | Skills |
| --- | --- | --- | --- |
| 1.3.66 | 21,364,311 | 192 | 12 |
| 1.3.67 | 1,066,442 | 177 | 10 |
| 1.3.68 | 577,092 | 140 | 10 |
| 1.3.69 | 579,585 | 140 | 10 |

## Recap pagination, Task 06 (turns 121 to 127)

Task 06 changes only the recap skill's Word guidance:

- Let content flow naturally, with no forced page breaks.
- Keep at least two table rows on each side of a page break.
- Repeat code captions on continuation pages.
- Inspect every page at full resolution.
- Move the date from the visible title to its own line, keeping it in the filename, so the editorial checker passes.

A synthetic recap dropped from 14 to 13 pages and lost its orphaned row and nearly blank page. Word can still leave a single line of a split table cell at the top of a page.

The candidate is 1.3.69 (`agent-toolkit-1.3.69.plugin.zip`, 579,585 bytes, SHA-256 `70d1ad2805654ae3f493f1a871e008c06339d03ffb4451aaa0a56b515bbee553`), built from commit `5016c47` on `agents/recap-pagination`. Its acceptance is pending.

## State at the end of the transcript

- **Accepted baseline:** 1.3.68 (577,092 bytes, SHA-256 `5d1e0656b87559d71e3cfdb1e4241c4d1d6645473cf89a575fc2afa1d635b5ba`, built from `36b0521`), functional scope only.
- **Next task:** 06H, hosted acceptance of 1.3.69, with one default recap and one publication-only recap. Merge `agents/recap-pagination` only after it passes. Task 07 waits.
- **Unresolved at the last turn:** uploading 1.3.69 to ChatGPT appeared to hit a plugin name conflict. ChatGPT recommended keeping the `agent-toolkit` name and using "Upload new version." Whether to use a temporary `agent-toolkit-test` package was never decided.
- **Publication hold:** a public release is held until at least 2027-01-01 because of the bundled Strunk text (life-plus-80 terms in Colombia and Equatorial Guinea). Life-plus-99 and life-plus-100 jurisdictions remain open. The transcript also kept local `main` ahead of `origin` pending rights clearance. You had `main` pushed on 2026-12-13.
- **Kept branches:** `agents/architecture-icons` (`89bb944`), not integrated. It will conflict on three version and changelog files.

## Open work

- **Planned tasks:**
  - 07: typography and font fidelity.
  - 08: editorial verification and input binding.
  - 09: recap delivery reliability.
  - 10: diagram semantic and layout validation.
- **1.3.68 strict gates still open:**
  - Source ZIP label wording.
  - Response-level checklist evidence.
  - Editorial input hash binding.
  - Per-launch trust comparison evidence.
  - Scene digest at execution time.
  - Exact hosted package provenance.
  - Notice discoverability.
- **Excalidraw SVG backlog:**
  - CairoSVG Unicode fallback and 1× whitespace.
  - Aggregate resource limits and the crosshatch regression.
  - Frame label spacing and a dark-background frame profile.
  - Rounded elbow connectors, more arrowheads and fills, and native fidelity.
  - Cross-release block reuse and automatic cache lifecycle.
- **Test gaps:** CairoSVG and Chromium aren't installed locally, and `Test-SkillArchiveRelease.ps1` was blocked by missing Matt Pocock sources.

## Terms

| Term | Meaning |
| --- | --- |
| Compiler | `render_scene.py`, which turns an Excalidraw scene into SVG and drives rasterization. |
| Delivery cache | The six-file ZIP in the ChatGPT Library that holds the authenticated scripts. |
| Editable PNG | A PNG that embeds the recoverable Excalidraw scene. |
| Flattened PNG | A PNG with no scene data or source assets, safe to publish. |
| Hosted acceptance | A test in ChatGPT Web on the imported plugin. |
| Independent loader | The small staged script that authenticates the host helper. |
| Library | ChatGPT's store of generated files, which persists across conversations. |
| Publication-only | A recap mode that delivers the Word document without editable sources. |
| Scoped acceptance | Acceptance of functional behavior, with other gates recorded as open. |
| Source-bearing | A deliverable that contains editable Excalidraw scenes. |
| Staging | Writing a script into the hosted sandbox, by retyping or recovery. |
| Trust record | The 1,046-byte installed record that anchors authentication. |
