# Agent Toolkit bundle changelog

## 1.3.68 - 2026-12-12

- Add the first-party license, its scope, and a third-party notice index at
  the package root. Index them in `bundle-manifest.json` under `notices`.
- Replace the plugin icons with original artwork that a tracked script
  draws from basic shapes. Sizes, transparency, and paths are unchanged.
- Omit 40 optional Avoid AI Writing members: demo images, tests, evaluation
  cases, corpus and dataset tooling, and generated copies. The skill's
  instructions, references, detector, checker, examples, command-line
  tools, and license files are unchanged.
- Regenerate the release-bound delivery records from the pinned local
  1.3.67 candidate. Skill guidance, executables, and the shared verifier
  are unchanged. This is a local engineering candidate. Hosted acceptance
  is pending, and public distribution isn't approved.

## 1.3.67 - 2026-12-11

- Remove `excalidraw-lite` and `excalidraw-full` from Agent Toolkit.
  `excalidraw-svg` is the only bundled Excalidraw renderer. Keep Mermaid
  available as a separate format, not as a renderer fallback.
- Update recap and diagram routing without changing Word flattening or
  editable-source delivery. Preserve both authenticated consumers and
  regenerate the release-bound records from the verified 1.3.66 ZIP.
- Local engineering candidate only. Hosted acceptance and redistribution
  approval are pending. The accepted 1.3.66 package is unchanged.

## 1.3.66 - 2026-12-08

- Deliver editable Excalidraw sources separately from the Word document for
  ordinary recaps. Honor explicit publication-only requests.
- Verify the final figure sources, archive contents, and response links before
  claiming complete delivery. Keep the flattened Word publication gate and
  both authenticated consumers unchanged.
- Regenerate the release-bound records from the pinned local 1.3.65 candidate.
  Hosted delivery verification remains pending.

## 1.3.65 - 2026-12-08

- Default to flattened PNGs for every Excalidraw SVG diagram in Word recaps.
  Verify the saved inline media matches the validated render. Keep editable
  sources separate and exclude them from publication-only deliveries.
- Keep Excalidraw SVG 1.5.0, Editorial Style 1.2.1, and the shared verifier
  unchanged. Regenerate the release-bound delivery records from the pinned
  local 1.3.64 bundle. Hosted ordinary recap acceptance remains pending.

## 1.3.64 - 2026-12-08

- Local shared-delivery candidate, based on the pinned local 1.3.63 overlay.
  Excalidraw SVG 1.5.0 adds `--flatten-png` for a pixels-only derivative.
  Unflagged and editable PNG exports behave as before.
- Authenticate the new compiler and manifests before running either consumer.
  A prior cache can supply the unchanged checker and verifier after they
  pass current identity checks. It can't supply the previous compiler.
- Hosted acceptance is pending. Agent Toolkit 1.3.60 remains the known-good
  Chromium Word publication baseline. Recap defaults are unchanged.

## 1.3.60 - 2026-12-07

- Add source-image cropping and horizontal and vertical flips to Excalidraw
  SVG 1.4.0. Apply the crop and display sizing before reflection and rotation.
- Preserve original PNG and JPEG bytes, editable scene metadata, and rounded
  frame and selected-frame clipping. Visual cropping does not redact assets.
- Bundle the approved crop and flip scenes and pixel oracle as text so hosted
  tests don't need attachments or separate image files.
- Record 1.3.60 as the known-good hosted Chromium Word publication baseline.
  The targeted crop and flip matrix passed on Chromium and CairoSVG.
  Complete cross-backend release acceptance remains open. See the
  [scoped acceptance record](../../../docs/excalidraw-svg/acceptance-record.md#scoped-hosted-acceptance-agent-toolkit-1360).

## 1.3.59 - 2026-12-06

- Measure visible frame labels with the requested family and weight in
  Excalidraw SVG 1.3.2. Use the emitted baseline and preserve the full
  outline without the prior excess right-side canvas.
- Report when font or glyph metrics are unavailable and use conservative
  estimates. Keep selected-frame output and Word profile selection unchanged.
- Hosted Chromium Word publication passed. Complete cross-backend acceptance
  remains open for CairoSVG 1× whitespace and Unicode glyphs. The automated
  editorial checker did not run. See the
  [acceptance record](../../../docs/excalidraw-svg/acceptance-record.md#hosted-chromium-word-publication-agent-toolkit-1359).

## 1.3.58 - 2026-12-06

- Add SVG-only frame profiles and border and label controls in Excalidraw SVG
  1.3.1. Word recaps prefer the accessible profile. Standalone exports keep
  the native-like default.
- Report contrast against known opaque canvas colors. Check the final
  background and adjacent artwork separately.
- Retain frame clipping, selected-frame bounds, and original editable scene
  metadata. Cropping and flipping are unchanged.
- Hosted frame acceptance was incomplete. White and light contrast passed,
  but tight custom-label bounds, dark-label contrast, and cold first-attempt
  staging failed. See the
  [hosted acceptance record](../../../docs/excalidraw-svg/acceptance-record.md).

## 1.3.57 - 2026-12-06

- Render inline PNG and JPEG image elements in Excalidraw SVG 1.3.0,
  including rotation, opacity, and selected-frame clipping.
- Validate raster formats and resource budgets before rendering. Preserve
  original image bytes in SVG and full editable scene metadata in opt-in PNGs.
- Clip raster interpolation to the stored image rectangle in both backends.
- Hosted embedded-image rendering passed: 48 renders, 64 expected rejections,
  384 pixel measurements, and 18 byte-exact metadata round trips.
- Hosted embedded-image Word integration passed with a nonblocking frame
  contrast defect. See the
  [hosted acceptance record](../../../docs/excalidraw-svg/acceptance-record.md).

## 1.3.56 - 2026-12-06

- Local image-support preview, superseded before hosted acceptance.

## 1.3.55 - 2026-12-06

- Add axis-aligned frame clipping and selected-frame export to Excalidraw SVG.
- Hosted verification: automatic recap renderer selection, basic framed rendering,
  and Word integration passed. The full alpha and frame clipping suites also
  passed. See the [earlier hosted baseline](../../../docs/excalidraw-svg/acceptance-record.md#earlier-accepted-baseline).

## 1.3.54 - 2026-12-06

- Preserve translucent background and element colors across SVG and CairoSVG.
- Prefer Excalidraw SVG with Chromium for new technical recap diagrams.

## 1.3.53 - 2026-12-06

- Fix partially transparent CairoSVG edges on opaque backgrounds.
- Add fractional-canvas and background regression coverage from hosted acceptance.

## 1.3.52 - 2026-12-06

- Improve Excalidraw SVG font fallback, glyph diagnostics, and visual bounds.
- Add verified compiler release metadata and explicit Word background guidance.

## 1.3.51 - 2026-12-06

- Expand non-native SVG bounds to account for substituted text metrics.

## 1.3.50 - 2026-12-06

- Add `excalidraw-svg` for independent offline vector and PNG rendering.
- Update recap guidance to select among Lite, SVG, and Full without silent substitution.

## 1.3.49 - 2026-12-06

- Update Excalidraw Full runtime delivery and diagnostics, recap renderer and provenance guidance, and editorial-style authorities and checker rules.

## 1.3.48 - 2026-12-06

- Improve the native Excalidraw runtime bootstrap and failure diagnostics, and update recap guidance for renderer selection and figure provenance.

## 1.3.47 - 2026-12-06

- Bootstrap the native exporter without browser navigation and accept a hash-verified runtime extracted from an attached 1.3.46 bundle when hosted binary resource transfer is unavailable.
- Add stage-specific diagnostics for runtime, browser, and export failures. Hosted native rendering remains unverified.

## 1.3.46 - 2026-12-06

- Package the native Excalidraw exporter, fonts, and browser driver with Full so rendering does not require npm or a network connection. Add an offline PNG preflight for the host's Chromium browser.
- Finish and verify Word recaps even when the diagram cannot be rendered. Keep the editable scene and report the missing figure.

## 1.3.45 - 2026-12-06

- Expand recap diagram guidance to select between Lite and Full based on fidelity needs, disclose fallbacks, and track provenance for every embedded diagram.

## 1.3.44 - 2026-12-06

- Replace `excalidraw-diagram` with `excalidraw-lite` for offline Pillow previews and `excalidraw-full` for native PNG and SVG export. Keep recap diagrams on `excalidraw-lite` by default.

## 1.3.43 - 2026-12-05

- Add brief, standard, and comprehensive recap levels, flexible recap organization, and stronger evidence and decision traceability guidance.

## 1.3.42 - 2026-12-05

- Add ordered local font fallback for Excalidraw previews, report selected substitutions, and retain explicit font overrides.

## 1.3.41 - 2026-12-05

- Align Excalidraw scene font roles with the Agent Toolkit palette, document built-in substitutes, and note Pillow preview font differences.

## 1.3.40 - 2026-12-05

- Restore the Excalidraw render template from the supplied read-only snapshot so the renderer can load its required HTML resource.

## 1.3.39 - 2026-12-05

- Add Chromium fallback selection and actionable browser diagnostics to the Excalidraw renderer, and clarify hosted rendering limits and validation steps.

## 1.3.38 - 2026-12-05

- Restore online Excalidraw rendering with an unpinned exporter and a CDN dependency override, while retaining hosted-resource guidance and avoiding browser file navigation.

## 1.3.37 - 2026-12-05

- Bundle the Excalidraw exporter and fonts for offline rendering, and update the renderer guidance and resource checks to use them.

## 1.3.36 - 2026-12-05

- Improve hosted Excalidraw rendering guidance and make the renderer load the supplied template directly, using pinned Excalidraw 0.18.0 resources.

## 1.3.35 - 2026-12-05

- Improve hosted-environment Excalidraw rendering guidance by explaining how to retrieve skill resources, validate dependencies, and report evidence-bounded results.

## 1.3.34 - 2026-12-05

- Remove the `implementation-planning` skill and revise bundle documentation to describe the remaining skills.

## 1.3.33 - 2026-12-05

- Remove the `groundme` handoff skill and update bundle descriptions to match the remaining skills.

## 1.3.32 - 2026-12-05

- Remove the `dumpme` skill now that the browser extension handles ChatGPT export conversion.
- Move the shared Word design mapping into `recap` and remove its obsolete transcript-specific guidance.

## 1.3.31 - 2026-12-05

- Strengthen recap evidence inventory, Excalidraw provenance, and final document quality checks.

## 1.3.30 - 2026-12-04

- Make a downloadable Word document the default output for `recap`, while keeping native Google Docs available on request.
- Strengthen screenshot embedding and recap-versus-handoff routing, and share the Word design mapping between recaps and transcripts.

## 1.3.29 - 2026-12-02

- Add `dumpme` to convert attached ChatGPT exports into faithful Word transcripts using the Google Workspace document design adapted for Word.
- Include guidance for preserving conversation order, code, images, links, and user-question cards, with source-fidelity and Word layout checks.

## 1.3.28 - 2026-12-01

- Update `recap` to require a source-grounded Excalidraw overview near the start of each document, additional useful diagrams, and a date-prefixed document title and file name.

## 1.3.27 - 2026-12-01

- Add the `recap` skill for creating detailed, source-grounded conversation recaps as native Google Docs.

## 1.3.26 - 2026-12-01

- Set Nunito as the default Excalidraw text font, retain Cascadia for code and configuration values, and update the typography guidance, templates, and schema reference.

## 1.3.25 - 2026-12-01

- Replace the community `excalidraw-diagram` selection with the personal Copilot-compatible copy.
- Remove the obsolete license exception for the community skill.

## 1.3.24 - 2026-11-30

- Add `excalidraw-diagram` for creating and visually validating Excalidraw diagrams.
- Record an exception for the skill's missing recognized license file.

## 1.3.23 - 2026-11-30

- Remove the generated parent skill and use Claude's default skill discovery.
- Store bundle provenance at the archive root and list only selected skills for Copilot.

## 1.3.22 - 2026-11-29

- Package the parent and selected skills as peers for individual discovery in ChatGPT, Copilot, and Claude.
- Normalize unsupported Copilot frontmatter in packaged skills while preserving the source files and sibling references.

## 1.3.21 - 2026-11-29

- Added the required OpenAI capabilities array to address the reported ChatGPT import error. Import remains to be verified.

## 1.3.20 - 2026-11-29

- Set the OpenAI interface category to Productivity to address an import error reported when the category was omitted. ChatGPT import remains to be verified.

## 1.3.19 - 2026-11-29

- Declared each embedded skill in the Claude plugin manifest for individual discovery while retaining the composed skill and its cross-app layout. Claude invocation and host imports require verification.

## 1.3.18 - 2026-11-29

- Added the required OpenAI interface description and developer metadata to the combined plugin.

## 1.3.17 - 2026-11-29

- Combined OpenAI, Copilot, and Claude manifests in one plugin archive for cross-app testing.

## 1.3.16 - 2026-11-29

- Added a separate Copilot archive layout to test whether its importer uses the Copilot manifest and icon.

## 1.3.15 - 2026-11-29

- Added a Copilot app manifest and color and outline icons for plugin display.
- Used placeholder privacy and terms URLs pending published policies.

## 1.3.14 - 2026-11-29

- Added `diagram-design` for semantic colors, accessible visual design, and Mermaid and Excalidraw guidance across standalone and documentation diagrams.
- Routed documentation diagrams through the personal design guidance while preserving established project palettes and community format skills.

## 1.3.13 - 2026-11-29

- Package extensionless licenses and the Cursor rule as text files for Copilot compatibility.

## 1.3.12 - 2026-11-29

- Reduced embedded folder depth for Copilot import and shortened the plugin description for Claude.

## 1.3.11 - 2026-11-29

- Made diagram assessment an explicit editorial workflow step, with a brief report when no diagram is added.

## 1.3.10 - 2026-11-29

- Added diagram selection to the editorial workflow, with Mermaid and Excalidraw routing, accessible descriptions, source preservation, and validation guidance.
- Added `mermaid-diagrams` from softaworks/agent-toolkit at commit `3027f20f3181758385a1bb8c022d4041dfb4de84`. Excalidraw routing uses a separately available skill; the upstream checkout has no license file for bundle inclusion.

## 1.3.9 - 2026-11-29

- Strengthened `groundme` to rename generated files when needed and verify the actual saved filename has the required date and topic prefix before delivery.

## 1.3.8 - 2026-11-29

- Added `groundme` to create concise, source-aware Markdown handoffs from chat conversations, with a continuation prompt and date-prefixed downloadable filename.

## 1.3.7 - 2026-11-29

- Removed the practicalswan `documentation-authoring`, `documentation-patterns`, and `documentation-quality` skills. Their broad writing, structure, and quality guidance overlaps with the retained `editorial-style` and `technical-documentation` skills.

## 1.3.6 - 2026-11-29

- Updated the editorial-style workflow to use clarity review during drafting, review for AI-writing patterns, and run the house checker after revisions.

## 1.3.5 - 2026-11-28

- Expanded the coding-guidelines skill description to cover creating, modifying, reviewing, and generating PowerShell or Shell code, including standalone scripts, snippets, and interactive commands. It now calls for automatic use even when the user does not name the skill.

## 1.3.4 - 2026-11-27

- Removed the `markdown-link-resolver`, `grill-me`, and `grilling` skills from the bundle selection.
- Updated the paths for the retained `coding-guidelines`, `implementation-planning`, `editorial-style`, and `google-workspace-design` skills to reflect their themed folders. No skills were added in this selection change.

## 1.3.3 - 2026-11-25

- Refresh the bundled PowerShell style guide to reference `New-SkillArchive.ps1` and include the current command alias guidance.

## 1.3.2 - 2026-11-25

- Completes the Google Sheets Overview updates: merge the title, subtitle, and metadata across A:F so they are not clipped; use Navy for the title; and align the master tracker builder and verification checklist with the spec. These updates were present in the source after the 1.3.1 archive was built.

## 1.3.1 - 2026-11-25

- Palette 1.2.0 adds Navy (`#1B3A6B`, 11.3:1 on white) for document and Overview titles and Heading 1, and Plum (`#8E2F5E`, 7.7:1 on white) for inline code and the code block's left rule. Ink keeps Heading 3, run-in labels, summary numbers, and header fills; Teal keeps Heading 2, the title-block rule, and In Review. Code block text stays Body.
- Docs spec 1.6.0 and the Sheets spec match. The master Doc, the master tracker's Overview title, and both build scripts are updated.
- Sheets spec: the Overview title, subtitle, and metadata line are merged across A:F, because the tab's base format clips text at the cell edge. The master tracker and `build_master_tracker.py` match, and the checklist checks it.
- `editorial_check.py`: the serial-comma check no longer fires when the second item opens with a preposition or "available" (39 regression cases).

## 1.3.0 - 2026-11-25

- Added the `editorial-style` skill: Greg's house editorial style for all professional writing, including emails and messages. One decision register resolves the Microsoft Writing Style Guide (primary), Google developer documentation style, plain-language guidance, and Chicago, carried over from the Deliverable Accelerator's editorial conventions with the Quisitive-specific adaptations removed and the house rules added (US English, no em dashes, title-case document titles, real values over placeholders). It also adds information decomposition with worked examples, message guidance, adapted principles files for each authority, and `scripts/editorial_check.py` (ported from the Accelerator's `qeditorial.py`, with a Markdown and plain-text front end, house checks, and 35 regression cases). It takes precedence over the community writing skills in the bundle.
- `google-workspace-design` 1.4.0 and Docs spec 1.5.0: the editorial-style skill governs a Doc's text. `audit_doc.py` loads `editorial_check.py` from the sibling skill and reports its enforced checks as the hard check "editorial issues" and its decomposition review as an advisory; it fails rather than skipping when the checker is missing, unless `--no-editorial` is passed. The read audit gains item 12, and drafts are checked as Markdown before building. The master Doc's one semicolon note is fixed.
- `implementation-planning` 0.1.2: plan text follows the editorial-style register and is checked before building.

## 1.2.8 - 2026-11-25

- Docs spec 1.4.3: the document title uses title case (minor words lowercase unless first or last; product and identifier casing kept); the subtitle and headings stay in sentence case. The master Doc's title is now "Personal Document Template".
- `scripts/audit_doc.py` adds a hard check for a title not in title case.

## 1.2.7 - 2026-11-25

- Docs spec 1.4.2: items under a list item that ends with a colon are nested one level inside it, so a numbered procedure continues after them, with the Docs API method for nesting existing items. The read audit includes it.
- `scripts/audit_doc.py` adds a hard check for sub-lists that are not nested.

## 1.2.6 - 2026-11-25

- Docs spec 1.4.1: no empty paragraph between a paragraph or heading and the table after it, with the method for removing one (delete the preceding paragraph's newline, since the API refuses to delete the newline before a table, then restyle it). The checklist and read audit include it.
- `scripts/audit_doc.py` adds a hard check for blank paragraphs before a table, and no longer suggests a schema table for a list that is mostly bare field names.

## 1.2.5 - 2026-11-25

- Docs spec, after the revised News Aggregator plan passed the 1.2.4 audit while still fragmented (35 one-item lists, 15 labels split from their values, 6 arrow chains, 4 sentences split around a list): a list holds two or more items and one item is a sentence; a sentence never continues after a list; a label and its value share a paragraph, with six or more pairs or current-to-target mappings in a two-column table; arrow flows become numbered lists; no empty list items or one-column tables. The mapping table, checklist, and read audit gained matching rows, and a rule against changing structure only to bring an audit count to 0.
- `scripts/audit_doc.py` adds seven hard checks: one-item lists after a lead-in, sentences split across a list, arrow chains, labels split from values, settings outside a list, empty list items, and one-column tables. The master Doc still passes.

## 1.2.4 - 2026-11-25

- Docs spec section 7 now has two audit routes: the script audit when the saved `read_doc` result can reach Python, and a read audit (eight element-by-element checks on the agent's own fresh read) when the connector and the Python sandbox are separate, as in ChatGPT. The skill never asks the user to export a Doc for auditing, never reports compliance without an audit, and never presents a read audit as a script result.
- `scripts/audit_doc.py` no longer flags a "Do not" sentence that leads a list, exempts one spacer paragraph between tables, and reports field lists that should be schema tables as an advisory. It can also audit a Markdown export for review outside the skill workflow.

## 1.2.3 - 2026-11-25

- Docs spec 1.3.0, after the News Aggregator plan review (bold labels now correct; structure was the problem): a line ending with a colon must be followed by a list or table; settings are list items with run-in labels; schemas are data tables; every identifier in running text is inline code; Actions that set several values use a lead-in and a list; standalone "Do not" and "Defer until" sentences become Warning callouts; one heading-numbering scheme with no double numbers; no em dashes.
- Added `scripts/audit_doc.py`, which checks a saved `read_doc` result against the Docs spec and exits 1 until every hard check passes. The master Doc passes; the Hermes guide and News Aggregator plan fail on their known defects.
- Added a rendered `OPS-04` settings step (lead-in list, schema table, Warning callout) to the master Doc and its build script.

## 1.2.2 - 2026-11-25

- Recorded the Agent Toolkit Templates Drive folder that holds the master Doc and master tracker.
- Added procedure-step guidance to the Docs spec after a ChatGPT-revised runbook bolded 63 of 133 body paragraphs and set every command inline: run-in labels (semibold Ink, ending at the colon), the Purpose, Action, Expected step pattern, a source-label-to-component mapping, a rule that every runnable command gets a code block, and the inherited-style build rule behind the bold.
- Added bold, code, and component audits to the Docs checklist, a common-failures list and audit counts to the skill's report, and a rendered "Procedure steps" section to the master Doc and its build script.

## 1.2.1 - 2026-11-25

- Packaged the current Google Workspace design skill with its shared palette, separate Docs and Sheets specifications, and refreshed tracker workflow in implementation-planning.
- The prior local archive was 1.1.1, so the documented 1.2.0 design updates were present in the configuration but not yet in a packaged archive.

## 1.2.0 - 2026-11-25

- Renamed google-docs-design to google-workspace-design and split its spec into a shared palette, a Docs spec, and a new Sheets spec.
- Added the Google Sheets design for implementation-planning task trackers: an Overview with formula-driven summary tiles, status counts, phase gates, and a focus block; banded data tabs with frozen headers, filters, dropdowns, and status colors. The approved master tracker is the visual reference, and a script regenerates it.
- Changed the In Review status color from blue to teal in both specs so it differs from In Progress.
- Pointed implementation-planning's tracker step at the Sheets spec.

## 1.1.1 - 2026-11-25

- Added Matt Pocock's grill-me dispatcher and its grilling interview guidance so the bundled workflow includes both the entry point and its referenced skill.

## 1.1.0 - 2026-11-25

- Added the google-docs-design skill: a personal palette, type scale, and component recipes (title block, callouts, code blocks, data tables, status chips) for native Google Docs, with the approved master Doc as its visual reference.
- Included the Docs API build rules learned while building the master Doc, a read-back verification checklist, and a script that regenerates the master Doc.

## 1.0.1 - 2026-11-25

- Added Obra's writing-clearly-and-concisely skill for clearer, more concise prose across documentation, messages, reports, explanations, and interface text.

## 1.0.0 - 2026-11-25

- Consolidated the documentation, coding-guidelines, and implementation-planning bundles into one Agent Toolkit plugin containing all eight selected skills.
- Added one configuration, one changelog, and a shared document-and-checkmark icon for future releases.
- Made the unified bundle the packager default and renamed the refresh-and-build command to Build-SkillBundle.ps1, including read-only preview support.
- Preserved the three predecessor changelogs below. Their last locally packaged versions were documentation 0.2.3, coding guidelines 0.1.5, and implementation planning 0.1.0; these do not establish uploaded ChatGPT versions.

## Predecessor release histories

The following histories retain the original release notes and version numbers.

# Documentation bundle changelog

## 0.2.3 — 2026-11-25

- Set the plugin display name to Agent Toolkit - Documentation.

## 0.2.2 â€” 2026-11-25

- No changes to selected skill files, licenses, icon, or selection were detected compared with the local 0.2.1 archive.

## 0.2.1 â€” 2026-11-25

- Rebuilt the bundle. No changes to selected skill files, licenses, icon, or selection were detected compared with the local 0.2.0 archive.

# Coding-guidelines bundle changelog

## 0.1.5 - 2026-11-25

- Added interactive-command, new-script, and existing-script modes to the Shell style guide, aligned with the PowerShell guide.
- Added a required shell script structure and header, with Bash and POSIX portability guidance.

## 0.1.4 — 2026-11-25

- Set the plugin display name to Agent Toolkit - Coding Guidelines.

## 0.1.3 â€” 2026-11-25

- Added a distinct composer icon to test its display in ChatGPT.

## 0.1.2 â€” 2026-11-25

- No substantive guidance changes since 0.1.1; rebuilt from the current maintained sources.

## 0.1.1 â€” 2026-11-25

- Reorganized PowerShell guidance into separate modes for interactive commands, new scripts, and edits to existing scripts.
- Clarified that requested functional changes are allowed in edit mode, while comment-only and formatting-only work preserves behavior.

# Implementation-planning bundle changelog

## 0.1.0 - 2026-11-25

- Added the implementation-planning skill with Word plans and native Google Sheets task trackers as the default paired deliverables.
- Derived planning patterns from the M365 Knowledge Automation, Hermes, and ALZ runner migration examples in Google Drive.
- Added stable cross-references, phased acceptance gates, evidence-based status, and coordinated revision guidance.
