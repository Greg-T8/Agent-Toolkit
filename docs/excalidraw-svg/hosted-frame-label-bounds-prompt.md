# Hosted Frame Label Bounds Acceptance Prompt

Validate Agent Toolkit 1.3.59 / Excalidraw SVG 1.3.2 with the installed SVG
skill and existing backends. Read the installed release manifest, then
independently verify compiler size and SHA-256 before execution. Do not
use an attachment to deliver the compiler, install dependencies, use a
service, or switch to Full or another backend. Mark unavailable checks
unverified.

1. Reuse the earlier hosted editable architecture scene from the test
   workspace, if available. Its SHA-256 is
   `62982526a5e517d0342fd6351c19afe8a2775b63d2d44ccd254ede257345af7b`.
   Preserve its bytes. If the original is unavailable, use an equivalent
   locally generated probe and mark the exact fixture check unverified.
2. On Chromium and CairoSVG, export the whole scene at 3× with transparent
   background and the original custom settings: border width 5 and
   `#1e40af`, label size 22, weight 700, monospace, and color `#1e3a5f`.
   Produce a zero-padding render and a 32-unit padded reference. Require
   measured font diagnostics for the long label. Record family and weight.
   Select `--embed-scene` for this test.
3. Compute the alpha ink bounding box from the original PNGs. Compare the
   ink extents in scene coordinates. Require all padded-reference ink to
   fit the tight viewBox and each extent to agree within one scene unit.
   At zero padding, require no more than eight scene units of transparent
   canvas to the right of the ink on either backend. Compare with the
   historical 5,354 × 1,577 px and 1,154 px right margin.
4. Check regular sans-serif and bold monospace at different sizes. Include
   a short label, a wide Unicode label, a fractional frame, and glyphs
   with ascenders, descenders, and overhang. Test hidden labels, thick
   outlines, and unavailable font or glyph metrics. Require an explicit
   diagnostic when estimates are used.
5. Compare selected-frame SVG bytes and decoded pixel bytes across the
   native, accessible, and custom profiles on each backend. Require exact
   dimensions, rounded clips and membership, and byte-exact scene recovery.
   Check original image payloads in the standalone SVGs.
6. Return the commands, installed manifest, verified digest, backend and
   font evidence, original outputs, viewBoxes, pixel measurements, and
   pass, fail, and unverified counts. This test does not establish that
   Word recaps select the accessible profile automatically.
