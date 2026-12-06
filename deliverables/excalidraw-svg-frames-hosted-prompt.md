# Excalidraw SVG Frame Clipping Acceptance

Use this prompt in a new ChatGPT conversation after importing Agent Toolkit
1.3.55. Do not attach files to the conversation.

## Prompt

Use the installed `excalidraw-svg` 1.2.0 skill and its packaged compiler.
Do not use attachments, external services, network access, downloads,
dependency installation, image generation, or renderer substitution.

1. Retrieve the installed release manifest and compiler. Before executing
   the compiler, verify the staged compiler's byte count and SHA-256 against
   that manifest. Confirm Agent Toolkit 1.3.55 and skill 1.2.0. Stop renderer
   execution on any mismatch and report the exact failure.
2. Create an editable scene containing two axis-aligned frames, including
   named and unnamed frames. Include a shape fully inside a frame, one that
   crosses its boundary, a rotated child, a child entirely outside its frame,
   and an unrelated unframed shape. Include overlapping frames and ensure
   each child has the intended `frameId`. Record the scene's SHA-256.
3. Export the complete scene as SVG and PNG with Chromium and CairoSVG,
   selecting each backend explicitly. Inspect the output for correct scene
   order, rounded frame clipping, labels, outlines, and retained unrelated
   content. Verify fully clipped children do not expand the canvas.
4. Use `--frame` to export one selected frame with each backend. Confirm its
   SVG viewBox exactly matches the frame bounds and the PNG dimensions are
   the scaled frame bounds rounded upward. Confirm unrelated elements, frame
   labels, and outlines are absent. Check crossing content is clipped and
   that the source scene remains unchanged.
5. Confirm a missing frame ID, an orphaned `frameId`, a rotated frame, and a
   nested frame each fail with an actionable diagnostic. Do not silently omit
   unsupported geometry. Export one PNG with embedded scene metadata and
   verify byte-exact recovery of the original scene.
6. Report the manifest verification, exact commands, backend versions, exit
   codes, dimensions, scene hash, and visual findings. Deliver the editable
   scene and outputs. Label SVG and PNG as non-native Excalidraw approximations.
   If the actual editor or a native Full reference is unavailable offline,
   report that comparison as unverified rather than substituting a renderer.
