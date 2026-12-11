---
name: diagram-design
description: Apply Greg Tate's semantic color, accessibility, and visual design preferences to standalone and documentation diagrams, including Mermaid and Excalidraw.
---

# Design diagrams

Apply this guidance when creating or substantially restyling a diagram. Use it
with the appropriate format-specific skill or tool. Explicit instructions and
established project or document conventions take precedence; preserve the
Azure lab `mermaid-styling` palette within its established scope. Otherwise,
this personal visual guidance takes precedence over a community skill's palette
or visual styling. Follow that skill for format-specific construction.

## Select a visual scheme

1. Identify the reader, the relationship to explain, and the destination. Ground
   nodes and connections in the sources; identify proposed relationships.
2. Choose one primary distinction that matters to the reader, such as
   ownership, component role, or status. Use a consistent color for equivalent
   roles within that scheme. Avoid coloring every component if neutral styling
   communicates the structure adequately.
3. Read [palette and format guidance](references/palette-and-formats.md) for
   concrete colors, example mappings, and Mermaid and Excalidraw adaptations.
   Use the light palette by default. Adapt and check colors against the actual
   background for dark or constrained destinations.
4. Reserve red for errors or risks, amber for cautions, and green for success
   or completion when those meanings appear. Show a secondary status with a
   labeled badge, border, icon, or other cue without obscuring the primary
   category. Do not rely on color alone.
5. Prefer a clean layout with pale fills, stronger outlines, neutral text,
   subordinate connectors, and hierarchy from spacing, shape, and typography.
   Adapt the layout to the content. Group categories before adding colors; if
   needed, add distinguishable colors and a legend and check the actual result.

## Deliver and verify

- For Excalidraw in Agent Toolkit, use `excalidraw-svg`. It produces non-native
  SVG and PNG. If it can't run or meet the request, report the limitation and
  preserve the editable scene. Don't switch renderers or backends. Mermaid is
  a separate format, not a fallback for an Excalidraw request.
- Use labels, shapes, line styles, or other cues as well as color. Include a
  legend when the visual encoding is not clear from the diagram itself.
- Supply useful alternative text or an equivalent description explaining the
  important relationships; add a caption when it helps. Preserve editable
  source alongside the document or assets when the destination permits it.
- Check actual foreground and background combinations: target at least 4.5:1
  for normal text, 3:1 for large text, and 3:1 for essential graphical
  boundaries and indicators against adjacent colors. Check the actual size,
  background, opacity, and renderer; do not infer compliance from the palette.
- Validate the content against sources, render in the intended environment,
  and visually inspect legibility, layout, and connectors when possible. Report
  checks that could not be performed. A source or contrast check alone does not
  establish that the rendered diagram is correct or accessible.
- If another requested format or its renderer is unavailable, explain the
  limitation. Use a different format only if the user requests or accepts it.
