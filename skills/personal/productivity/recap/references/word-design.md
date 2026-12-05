# Adapt the document design for Word

Use the Google Workspace design specifications as the visual source of truth
for Word recaps. Apply the shared components to the recap document.

## Read the maintained sources

Read `google-workspace-design/references/palette.md` and
`google-workspace-design/references/docs-spec.md` before formatting.

- In the installed Agent Toolkit bundle, skills are peers. Resolve these files
  beneath `../google-workspace-design/` from the `recap` skill directory.
- In the source repository, resolve them beneath
  `../../documents/google-workspace-design/` from that directory.
- Use the spec files, not a recollection of their values or a remote master
  document. The bundle includes both references. If either file cannot be
  read, report the missing dependency before claiming design compliance.

Read the palette first, then the Docs spec's page setup, typography, and
components. Apply their current values through Word styles and OOXML. Google
API request shapes and the native Docs audit script do not apply to `.docx`.

## Map components

| Source design | Word implementation |
| --- | --- |
| Page setup | US Letter portrait with the specified margins and text width. Use the title block as front matter; no added cover or table of contents. |
| Title block | Native Title and Subtitle paragraphs, followed by a metadata paragraph with the specified Teal bottom border. Include only known metadata, such as the creation date, source scope, or thread URL. |
| Type scale | Match the spec's font family, size, color, spacing, and keep-with-next for Title, Subtitle, Heading 1 through 4, body, lists, and captions. Use 115% line spacing except code. |
| Font weights | Prefer the specified semibold face when supported. Otherwise use Word bold for Poppins 600 and Source Sans 3 600 and report the approximation. Check font availability for rendering; report substitutions rather than silently changing the design. |
| Inline code and links | Use a character style for JetBrains Mono and the specified Plum color. Style hyperlinks in Note color with an underline and preserve their targets. Preserve source emphasis. |
| Code blocks | Native one-cell tables at text width, with Code fill, a Plum left border, the specified padding, and JetBrains Mono at the code size. Preserve whitespace and line breaks; use visual wrapping without inserting characters into source code. Add a language caption only when the source identifies it. |
| Callouts | Native one-cell tables using the matching type's accent, tint, border, padding, and label styling. |
| Data tables | Native tables at text width, with Ink header fill, white header text, repeating header rows, Band alternating fills, Border gridlines, padding, and first-column emphasis as specified. |
| Lists | Native Word bullets and numbering. Use the spec's list typography and spacing. |
| Images | Inline images constrained to the usable page area, with aspect ratio preserved. Keep captions with images and add alternative text when supported. Prefer supplied PNGs for compatibility when SVG support is uncertain. |
| Status chips | Use the spec's text shading, status colors, and typography only for an actual status in added metadata or the source. Do not assign a status to the conversation. |

Set native paragraph and character styles and explicit fonts and colors on
runs that would otherwise inherit writer defaults. Preserve bold, italic,
inline code, hyperlinks, and other source meaning when applying those defaults.
Adjust the reference document's list styles and numbering definitions too.
Set table cell formatting explicitly; a reference document alone does not
guarantee component fills, borders, widths, or repeating header rows.

## Word checks

Verify page dimensions, margins, fonts, colors, type sizes, line spacing,
heading styles, component borders and fills, table header repetition, real
list definitions, and hyperlink styling in the saved Word package. Compare
source content separately from formatting. A source paragraph may legitimately
fail editorial checks; preserve it when quoting or transcribing the source.

Render and inspect every page when supported. Report any Word-specific
approximation and distinguish package inspection from rendered layout proof.
