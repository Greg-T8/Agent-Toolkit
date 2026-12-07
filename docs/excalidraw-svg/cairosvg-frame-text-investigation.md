# CairoSVG frame text investigation

Keep the focused text gate open. The 1.3.59
[Word evidence archive](../../skills/tests/fixtures/excalidraw-svg-word-recap-1.3.2.zip)
contains the preceding report, controlled scenes, and the canvas and glyph
measurements. The same tight SVG viewBox served both rasterizers. The
CairoSVG 1× failure is excess whitespace, not clipped content. The JPEG
and PNG crop and flip feature doesn't depend on this gate.

| Controlled Latin label | Right margin at 1× | Right margin at 3× |
| --- | ---: | ---: |
| Chromium | 4.00 units | 3.67 units |
| CairoSVG | 10.00 units (8-unit limit) | 1.33 units |

The rightmost CairoSVG glyph ink moved from 373.250 scene units at 1×
to 381.917 at 3×. Chromium moved from 379.250 to 379.583. The archived
compiler uses Pillow measurements above output scale, independent of the
chosen backend. The identical SVG and scale-dependent CairoSVG extent
point to differences in raster font metrics or font resolution, not a
different viewBox calculation. Hinting is a hypothesis, not a confirmed
cause.

The Unicode case is distinct. CairoSVG drew six boxes even in the padded
render, while Chromium reported actual CJK fallback fonts.

## Local discrimination test

The archived 1.3.59 compiler rendered the long, Unicode, and overhang
scenes with both backends at 1×, 2×, and 3× on Windows. With Consolas and
CairoSVG 2.7.1 / Cairo 1.18.6, the Latin right margins were 3.00, 3.50,
and 3.33 scene units on both backends. The hosted 10-unit 1× margin did
not reproduce. A separate Cairo context measured the same 338.68-unit
Consolas advance across all scales with default, disabled, and enabled
hint metrics. This rules out that toggle as an explanation for this Windows
configuration only. The hosted DejaVu Sans Mono result still needs exact
face and rasterizer reproduction.

The Windows Unicode right margin at 3× differed by 59.33 scene units:
323.67 for CairoSVG and 264.33 for Chromium. The isolated Cairo Consolas
context returned the same glyph index for all six wide characters, evidence
of substitution in that context. Even some explicit candidate family names
collapsed to one repeated glyph index. A family name alone is not enough
to prove actual usable coverage. No fallback or spacing change has shipped.

## Isolate the corrections

| Experiment | Controls and acceptance |
| --- | --- |
| Scale-dependent metrics | Reuse the archived Latin, short-label, and overhang cases. Pin the exact face file, family, weight, browser, CairoSVG, and Cairo versions. Render tight and padded views at 1×, 2×, and 3×. Compare glyph advances and ink extents with hint metrics enabled and disabled in an isolated Cairo measurement. Adopt a scale-aware adjustment only if it explains and reproduces the difference. Do not globally tighten the portable SVG. |
| Explicit Unicode runs | Determine coverage from local font character maps, not just family lookup. Resolve explicit families by run and keep combining sequences intact. Measure and emit the same runs. Verify CJK, full-width Latin, accents, and an unavailable character against actual raster ink. Compare Chromium fonts using CDP. Fontconfig predictions alone don't identify Cairo glyphs. |
| Missing-glyph diagnostics | Test a character supported by the primary face, one resolved by an available fallback, and one unsupported by all available faces. Report unresolved code points, affected label, and whether bounds were estimated. Don't mark tofu as successful rendering or claim font identity without backend evidence. |
| Descender spacing | Use the archived overhang label at regular and bold weights against thin and thick borders. Check the gap from descender ink to the outside edge of the stroke. Keep standalone native-like styling and exact selected-frame bounds unchanged unless a separate change warrants it. |
| Backend tolerances | Keep the existing 8-unit controlled Latin limit and no visible reference ink outside tight view, within a half-pixel alignment tolerance. Measure actual ink in scene units at each scale. Give fractional antialiasing an explicit pixel tolerance, not a blanket exception for glyph substitution. |

Test the fallback and spacing changes separately from bounds. Keep the
1.3.59 Chromium Word publication result unchanged. No font payload,
runtime download, backend switch, or CairoSVG correction is included in the
crop and flip release.
