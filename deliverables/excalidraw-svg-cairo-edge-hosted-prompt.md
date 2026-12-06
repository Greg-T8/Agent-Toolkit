# Excalidraw SVG Cairo Edge Regression

Use this prompt in a new ChatGPT conversation after importing Agent Toolkit
1.3.53. Do not attach files to the conversation.

## Prompt

Use the installed `excalidraw-svg` skill to test the packaged 1.1.1 compiler.
Do not use attachments, network access, external services, dependency
installation, image generation, or a substitute renderer. Do not switch
backends. Preserve the editable source scene.

1. Read the installed skill and its release manifest from their skill
   resources. Stage the packaged compiler and manifest. **Before executing
   the compiler**, compare the compiler's byte count and SHA-256 with the
   manifest. Confirm Agent Toolkit 1.3.53 and skill 1.1.1. Stop if a resource
   is incomplete, unavailable, or mismatched; report the exact failure.
2. Create a small editable Excalidraw scene with fractional coordinates or
   dimensions, at least one colored shape, and a text label. Use `roughness: 0`
   and a nonwhite scene background. Record the scene's hash.
3. Use only the CairoSVG backend. Render a standalone SVG and a PNG at 1.5×
   and 3× with an opaque white background override. Confirm the SVG canvas
   has at least one fractional dimension and each PNG dimension is the
   corresponding SVG dimension multiplied by scale and rounded upward.
   Decode the PNGs and check **every alpha pixel is 255**, including all four
   edges. Confirm the corners are opaque white.
4. Render again without the override. Confirm every alpha pixel is 255 and
   each corner uses the scene's nonwhite background. Then render with an
   explicit different color and confirm its opaque corners. Render a
   transparent control with `--transparent`; verify transparent corners and
   visible content. No image flattening, post-processing, or cropping is
   permitted. Report the actual backend and version for every run.
5. Render a PNG with `--embed-scene`. Extract its metadata and verify the
   recovered scene bytes and SHA-256 exactly match the input. Confirm the
   original source file is unchanged. Report the compiler and manifest
   paths, commands, exit codes, dimensions, pixel counts, and source hashes.
   Identify all outputs as non-native Excalidraw approximations.

Return a concise pass/fail table and the editable scene, SVG, PNGs, and test
log. A failure in one check must not be hidden by a different backend.
