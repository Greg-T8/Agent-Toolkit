---
name: editorial-style
description: Apply Greg Tate's house editorial style to any professional writing, including documents, READMEs, plans, guides, specs, Google Docs, emails, and messages. One decision register resolves the Microsoft Writing Style Guide (primary), Google developer documentation style, plain-language guidance, and the Chicago Manual of Style, plus information decomposition and a checker for Markdown and text. Use when drafting, editing, reviewing, or tightening prose. It takes precedence over the other writing and documentation skills in this bundle.
metadata:
  author: Greg Tate
  version: "1.2.1"
---

# Apply the house editorial style

This skill decides how text is written: word choice, capitalization,
punctuation, numbers, sentence and paragraph structure, and the formatting of
text elements. It never decides how a file looks. Fonts, colors, tables, and
callout treatment belong to the format skill in use, such as
`google-workspace-design`.

For substantive documentation, also assess whether a diagram would make a
relationship, process, or concept easier to understand. The diagram design skill
handles its visual design; this skill governs its wording.

## Precedence

Apply authorities in this order. When two conflict, the higher one wins.

1. **The user's explicit instruction** for the piece in hand.
2. **The house rules** in [decision register](references/decision-register.md)
   section 1: Greg's own rules, which are stricter than Microsoft in a few
   places (no em dashes, title-case document titles).
3. **The decision register** sections 2 to 7: resolved rules from the
   authorities below. Apply a row without rereading its authority.
4. **The authorities, by jurisdiction** (register section 8): Microsoft for
   terminology and mechanics, then Google for technical structure,
   plain-language guidance for clarity, and Chicago where the others are silent.
5. **Other writing and documentation skills in this bundle.** Use them for
   document structure, templates, and AI-pattern cleanup where this skill is
   silent. Where one disagrees with this skill, this skill wins. For example,
   `technical-documentation` ranks Google above Microsoft, and this skill
   ranks Microsoft first. The overlapping skills are:
   - `technical-documentation`
   - `avoid-ai-writing` and `writing-clearly-and-concisely`

Nothing overrides an official product or feature name, a UI label, code or
command syntax, a resource identifier, a person's or organization's proper
name, or a project term with a defined meaning. Copy those exactly.

## Sources

| File | Use |
| --- | --- |
| [Decision register](references/decision-register.md) | Every resolved rule, with its authority. Read first. |
| [Information decomposition](references/decomposition.md) | One job per sentence, one purpose per paragraph, review triggers, worked examples |
| [Messages](references/messages.md) | Emails, chat messages, and texts sent as Greg |
| [Microsoft](references/authorities/microsoft-style.md) | What was adopted from the Microsoft Writing Style Guide, and where to look it up |
| [Google](references/authorities/google-developer-documentation.md) | Adopted Google developer documentation principles |
| [Plain language](references/authorities/plain-language.md) | Adopted GOV.UK and U.S. federal plain-language principles |
| [Chicago](references/authorities/chicago-editorial.md) | Adopted Chicago mechanics for gaps the others leave |
| [`scripts/editorial_check.py`](scripts/editorial_check.py) | Enforced checks and advisory review for Markdown and plain text |

## Workflow

1. **Name the reader and the task.** Decide what the reader must know, decide,
   or do after reading. Organize around that, not around the order the
   material was found.
2. **Draft the point first.** Each section and each paragraph opens with its
   point. An executive summary's first sentence carries the verdict.
3. **Decompose.** Give each sentence one clear job and each paragraph one
   purpose ([decomposition](references/decomposition.md)). Separate scope from
   exclusions, findings from recommendations, and evidence from conclusions.
   Simplify the wording, never the meaning.
4. **Apply the register.** Work through mechanics, terms and voice, structure,
   and instruction rules. Put every identifier in code formatting.
   For substantive documentation, explicitly assess diagram opportunities
   using the guidance below within the user's requested scope. Identify the
   relationship or process a diagram would clarify. If one would help, create
   it; if none would help or the scope excludes it, briefly state that decision
   in the report.
5. **Review clarity and AI-writing patterns.** Apply
   `writing-clearly-and-concisely` during drafting and review the draft for
   needless words, clear relationships, and parallel ideas. Then use
   `avoid-ai-writing` to review for applicable formulaic phrasing and other
   patterns. Choose the context appropriate to the piece. Scale both reviews
   to the work. A brief message can use a quick integrated pass. A substantial
   document can use distinct passes.

   Follow the user's requested editing scope,
   preserve meaning, technical terms, qualifiers, and voice, and apply this
   skill's precedence to both reviews. Treat pattern matches as candidates for
   judgment, not automatic changes. Use detect mode when the user requests an
   audit without edits.

   In the bundle, read [writing-clearly-and-concisely](../writing-clearly-and-concisely/SKILL.md)
   and [`avoid-ai-writing`](../avoid-ai-writing/SKILL.md). In the source tree, use
   [writing-clearly-and-concisely](../../../community/obra/skills/writing-clearly-and-concisely/SKILL.md)
   and [`avoid-ai-writing`](../../../community/practicalswan/avoid-ai-writing/SKILL.md).
   Read supporting references as each skill requires. If either skill is
   unavailable, apply the relevant review using this register and report the
   limitation rather than claiming that skill ran.
6. **Check.** After all revisions, verify that the meaning is intact and run
   the checker on every Markdown or text draft before you
   deliver it or paste it into another tool:

   ```bash
   # Enforced issues exit 1; review notes are advisory.
   python scripts/editorial_check.py draft.md
   python scripts/editorial_check.py email.txt --text
   ```

   Fix every enforced issue. Reread each review note, then decompose the
   sentence or keep it as written. For a Google Doc, the
   `google-workspace-design` skill's `audit_doc.py` runs the same checks on
   the saved read. When neither can run, check the register section 2 rules by
   reading, and say that you did.
7. **Report.** Say which checks ran and their results. Never describe a
   draft as conforming without a check.

## Diagrams in documentation

Add a diagram when it helps the intended reader understand something that
prose, a short list, or a table would communicate less clearly. Respect the
requested format and editing scope. A brief message or narrow copy edit usually
needs no diagram. Ground every node and relationship in the source material,
and identify proposed or unverified relationships as such.

Choose the format using the reader's needs, destination, and user preference:

- Use `mermaid-diagrams` for maintainable, text-based flows, sequences, and
  architecture diagrams, especially in Markdown that supports Mermaid.
- Use `excalidraw-diagram` for conceptual illustrations or architecture
  diagrams that benefit from a custom visual layout and editable source.

When a diagram is appropriate, read and follow the personal diagram design
skill as well as the selected format skill. In the source tree, use
[diagram-design](../../design/diagram-design/SKILL.md); in the bundle, use
[diagram-design](../diagram-design/SKILL.md). In the
source tree, use [mermaid-diagrams](../../../community/softaworks/agent-toolkit/skills/mermaid-diagrams/SKILL.md)
or [excalidraw-diagram](../../../community/coleam00/excalidraw-diagram/SKILL.md).
In the bundle, use [mermaid-diagrams](../mermaid-diagrams/SKILL.md), or find
`excalidraw-diagram` among the current environment's available skills.

If the selected skill or its required capabilities are unavailable, use the
other when it fits the destination and task. Otherwise use an appropriate
supported format or describe the proposed visual, and report the limitation.
Don't claim to have used an unavailable skill or install a skill or its
dependencies as a side effect of writing a document.

Keep editable source with the document or its assets when the destination
allows it. Introduce the diagram in the text and provide useful alternative
text or an equivalent description, plus a caption when helpful. Validate the
content against its sources and render and inspect the result in the target
format when possible. Report any rendering or visual inspection that could not
be completed. Don't imply that source validation proves the rendered result.

## Common failures

- Compression: one sentence carrying scope, exclusions, a prior decision, and
  a reason. Three clear sentences beat one dense one.
- Repunctuating instead of decomposing: swapping parentheses or a dash for a
  colon leaves one sentence carrying two ideas.
- Em dashes, including the spaced hyphen used as a dash.
- Title-case headings copied from a template or another document.
- A missing serial comma in a list of three or more.
- Resource names, file names, property values, and commands in plain text.
- Simplifying away a qualifier ("based on the captured configuration") so a
  finding sounds more certain than its evidence.
- A different word for the same concept in each paragraph.
- Vague headings, such as "Other" or "Details", and vague link text, such as
  "here".
- Hedging stacks and filler: "it may potentially be advisable to consider".
