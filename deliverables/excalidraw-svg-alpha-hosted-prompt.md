# Excalidraw SVG Translucent Background Regression

Use this prompt in a new ChatGPT conversation after importing Agent Toolkit
1.3.55. Do not attach files to the conversation.

## Prompt

Use the installed `excalidraw-svg` 1.2.0 skill and packaged compiler. Do not
use attachments, external services, network access, runtime downloads,
dependency installation, image generation, or a substitute renderer. Do not
switch rasterization backends. Preserve the editable source scene and SVG.

1. Retrieve the installed release manifest and compiler. Before executing
   the compiler, compare the staged compiler's byte count and SHA-256 with
   the installed manifest and confirm the toolkit and skill versions. Stop
   renderer execution on a mismatch; report the exact failure.
2. Create a scene with fractional canvas geometry, an ordinary rectangle,
   partially transparent element fill and stroke colors, and element opacity.
   Use a 12-unit padding. Save the source and record its SHA-256.
3. Explicitly render both Chromium and CairoSVG at 1× and 3×. Independently
   test white, a custom opaque background, `--transparent`, and short and
   long hexadecimal alpha colors with zero, intermediate, and full alpha.
   Use `#dbeafe80` for one intermediate case. Preserve standalone SVGs.
4. Decode PNGs only for inspection. Report dimensions, the complete alpha
   extrema, and the minimum and maximum alpha on each of the four edges. For
   `#dbeafe80`, background edges must all be alpha 128. Confirm RGB is
   approximately 219, 234, 254, allowing normal premultiplication rounding.
   White and opaque custom backgrounds must be alpha 255 everywhere; the
   transparent control must retain transparent corners. Confirm the scene
   rectangle remains visible and its source-over compositing matches its
   declared alpha and element opacity. Do not flatten, crop, or post-process
   rendered images to satisfy these checks.
5. Inspect standalone SVG markup for RGB plus explicit `fill-opacity` and
   `stroke-opacity` rather than eight-digit hex on alpha-bearing elements.
   Confirm the SVG still contains its canvas background and the ordinary
   scene rectangle. Verify SVG dimensions and PNG ceiling-rounded dimensions.
6. Export a PNG with embedded scene metadata. Recover the source bytes and
   compare byte count and SHA-256 with the saved scene. Confirm the original
   scene and standalone SVG were not modified by rasterization. Report the
   exact compiler commands, selected backend versions, exit codes, and font
   diagnostics. Label every rendered artifact as non-native Excalidraw.

Return a concise pass/fail matrix and the scene, SVGs, PNGs, and diagnostic
log. Report unverified checks explicitly. Do not treat the earlier 1.1.1
hosted results as evidence that this new compiler passed.
