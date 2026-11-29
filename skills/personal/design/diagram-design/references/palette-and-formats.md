# Diagram palette and formats

These light-background defaults derive from Greg's Google Workspace palette.
They are starting points, not a universal mapping of every color to one role.
Use opaque fills for predictable results across formats. Values below have been
checked numerically with body text `#24303F` on each fill, and with each stroke
against its fill and white canvas. Check all other combinations in context.

| Token | Fill | Stroke | Text | Suggested use |
| --- | --- | --- | --- | --- |
| Neutral | `#EEF1F4` | `#5F6B7A` | `#24303F` | Structure, orchestration, or unaccented components |
| Blue | `#EAF2FD` | `#1D5FBF` | `#24303F` | Internal or managed components |
| Teal | `#EDF6F5` | `#0B7A75` | `#24303F` | Data stores or another scheme category |
| Purple | `#F2ECFA` | `#6B3FA0` | `#24303F` | External components or decisions, depending on scheme |
| Green | `#EAF5EA` | `#276E2B` | `#24303F` | Success or completion |
| Amber | `#FFF4DE` | `#9A5B00` | `#24303F` | Caution |
| Red | `#FDECEA` | `#B3261E` | `#24303F` | Error, risk, or blocked state |

Use white `#FFFFFF` as the default canvas, body text `#24303F`, and neutral
connectors such as `#5F6B7A`. Ensure important connector lines and arrowheads
contrast with their actual background. These exact values are not required when
an established project palette or the destination calls for a different design.

For an ownership scheme, blue can represent internally managed components,
purple external components, and neutral orchestration. For a component-role
scheme, teal can represent data stores, blue active services, purple decisions,
and neutral structure. For a status scheme, green, amber, and red can represent
success, caution, and error, respectively; use neutral for unspecified status.
These are examples, not universal definitions. Avoid using a reserved status
color for an unrelated category when that status meaning is present. A labeled
status badge or distinct border can supplement the primary category.

## Mermaid

Apply only the tokens needed by the chosen diagram and renderer. For flowcharts,
`classDef` and class assignments can express fill, stroke, and text colors;
other Mermaid diagram types and host renderers support different styling. Avoid
assuming a directive or diagram type will render identically in every host.
Keep source editable, and render in the intended host when possible. Inspect
labels, arrows, subgraphs, backgrounds, and contrast in the actual output.

## Excalidraw

Use the same visual meanings with opaque fill and stroke colors. Prefer the
format skill's construction and layout methods while using this personal
palette in preference to conflicting upstream colors. Preserve editable
Excalidraw source when the destination permits it. Inspect the actual canvas
or export when available. If an Excalidraw skill, creation tool, or renderer is
unavailable, report the missing capability rather than claiming it ran.
