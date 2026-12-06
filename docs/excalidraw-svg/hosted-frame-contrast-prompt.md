# Hosted Frame Contrast Acceptance Prompt

Validate Agent Toolkit 1.3.58 / Excalidraw SVG 1.3.1 in a fresh hosted
conversation. Use the installed SVG compiler and already available Chromium
and CairoSVG. Do not require conversation attachments, downloads, installs,
external infrastructure, or MCP. Do not switch backends or use Full in place
of SVG. Mark unavailable checks unverified.

1. Read the installed release manifest and independently verify its versions,
   the compiler byte count, and SHA-256 before running it. Test a cold stage
   and a warm reuse. Recheck the installed manifest and existing bytes before
   reuse. Record attempts, retrieval time, and verification time separately
   from render time.
2. Create a deterministic editable scene with three named frames. Include a
   long label, a crossing opaque shape, a crossing inline PNG or JPEG, and
   an overlapping nonmember. Keep part of each border and label on plain
   canvas for pixel measurements. Save the original scene hash.
3. On both backends, render the accessible profile at 1× and 3× over opaque
   white, pale custom hex, transparent, and translucent canvases. Verify
   border and label colors and background alpha. On white, expect 4.76:1
   and 7.58:1 from opaque interior pixels. For the pale custom canvas, check
   at least 3:1 and 4.5:1. For a dark opaque canvas, test light custom
   colors as well as the low-contrast diagnostic for the default colors.
   Do not pass the transparent or translucent output for an unknown backdrop.
4. Compare the no-option output with explicit `--frame-profile native`.
   Verify its original colors. Export with a wider border and a larger bold
   monospace label at zero padding. Inspect label and stroke bounds. Verify
   that hidden-name and hidden-outline scene settings still take precedence.
5. Compare selected-frame exports across profiles. Check exact dimensions
   regardless of padding, rounded clipping, member order, no nonmember
   content, and no visible frame outline or label. Verify original scene
   bytes and full metadata recovery. Reject malformed style controls cleanly.
6. Return the compiler digest, commands, versions, editable scenes and
   hashes, original SVGs and PNGs, sample coordinates and values, and
   separate pass, fail, and unverified counts. Do not change the historical
   1.3.0 verdict.
