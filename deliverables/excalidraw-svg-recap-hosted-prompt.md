# Excalidraw SVG Word recap acceptance

Use this prompt in a new ChatGPT conversation after importing Agent Toolkit
1.3.55. Do not attach files to the conversation. See the
[hosted acceptance record](./excalidraw-svg-acceptance-record.md) for the
accepted run. This prompt does not replace the separate alpha or frame suites.

## Prompt

Use the installed `recap` skill to create a short Word recap of this test
conversation. Include a source-grounded overview and a technical diagram of
the workflow with three named axis-aligned frames and actual frame members.
Native fidelity is not required. Use the recap skill's default selection for
each figure and record the resulting renderer and backend before comparing
them with the expected Excalidraw SVG and Chromium path. Do not override
selection to force a pass. Use no attachments, external services, runtime
internet, dependency installation, image generation, or substitution.

1. Read the installed SVG skill and its packaged release manifest. Stage the
   packaged compiler and manifest. Before executing the compiler, verify the
   source byte count and SHA-256 against the installed manifest. Confirm Agent
   Toolkit 1.3.55 and skill 1.2.0. Stop before execution on any mismatch.
   Report the exact mismatch and do not proceed unless fresh staging matches
   the installed manifest. Record any first-pass failure even if corrected.
2. Export both editable scenes as standalone SVG and PNG. Use an explicitly
   opaque white background and 3× scale. Report the actual renderer, backend,
   version, pixel dimensions, and selected or observed fonts. Check that each
   architecture frame has members with its `frameId` and a matching SVG clip
   path. Verify opaque PNGs and white corners without post-processing.
3. Embed the PNGs inline, with the overview near the beginning and a caption
   and alternative text for each figure. Extract the image parts from the
   `.docx` and compare them with the original PNGs byte for byte. Report each
   placed width and effective pixels per inch. Verify that the scene files are
   unchanged by rendering and Word assembly.
4. Render the final Word document to pages using available local tools. Inspect
   **every page** for readability, diagram placement, clipping, and unwanted
   blank pages. If page rendering or inspection is unavailable, explicitly mark
   the visual check unverified; package checks alone do not satisfy it.
5. Return the Word document, editable scenes, SVGs, original PNGs, and a concise
   verification log with the compiler commands and exit codes. Label the SVG
   and PNG outputs as non-native Excalidraw renders.
   Distinguish failures and unverified checks from passed checks. If rendering
   the figure fails, retain the scene and follow the recap skill's Word
   recovery guidance instead of silently switching renderers.
