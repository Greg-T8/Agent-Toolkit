# Excalidraw SVG Word Recap Acceptance

Use this prompt in a new ChatGPT conversation after importing Agent Toolkit
1.3.53. Do not attach files to the conversation.

## Prompt

Use the installed `recap` and `excalidraw-svg` skills to create a short Word
recap of this test conversation. An SVG-rendered non-native Excalidraw figure
is explicitly authorized for this test. Preserve the standalone editable
`.excalidraw` scene and the exact PNG embedded in the document. Use no
attachments, external services, runtime internet, dependency installation,
image generation, or renderer substitution.

1. Read the installed SVG skill and its packaged release manifest. Stage the
   packaged compiler and manifest. Before executing the compiler, verify the
   source byte count and SHA-256 against the installed manifest. Confirm Agent
   Toolkit 1.3.53 and skill 1.1.1. Stop the renderer check on any mismatch and
   state the exact failure; continue the Word recovery path if applicable.
2. Create a source-grounded editable overview scene and export a high-resolution
   PNG with an explicit opaque white background. Report the actual renderer,
   backend, version, pixel dimensions, and selected or observed fonts. Verify
   every alpha pixel is opaque and the corners are white. Do not flatten or
   post-process the image to make the check pass.
3. Create the Word recap with the PNG embedded inline near the beginning, a
   meaningful caption, and alternative text. Keep the editable scene and PNG
   alongside the document. Reopen the `.docx` and extract the embedded image
   part. Compare its byte count and SHA-256 with the original PNG, and report
   an exact byte match or the discrepancy. Verify the source scene is unchanged.
4. Render the final Word document to pages using available local tools. Inspect
   **every page** for readability, diagram placement, clipping, and unwanted
   blank pages. If page rendering or inspection is unavailable, explicitly mark
   the visual check unverified; package checks alone do not satisfy it.
5. Return the Word document, editable scene, original PNG, and a concise
   verification log. State that the PNG is a non-native Excalidraw render.
   Distinguish failures and unverified checks from passed checks. If rendering
   the figure fails, retain the scene and follow the recap skill's Word
   recovery guidance instead of silently switching renderers.
