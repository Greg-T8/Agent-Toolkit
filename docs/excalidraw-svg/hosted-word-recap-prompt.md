# Hosted Word Recap Acceptance Prompt

Validate the frame accessibility change in Agent Toolkit 1.3.58 /
Excalidraw SVG 1.3.1. The 1.3.0 hosted Word recap is the known-good
functional reference. Work from the installed recap and SVG resources and
the recap's source content. The renderer must not require an attachment,
download, install, external service, or MCP. Do not use image-generation
substitutes or change the requested renderer or backend.

1. Recheck the installed manifest and compiler SHA-256 and byte count before
   rendering, including before reuse. Record cold staging or warm reuse
   separately from render time.
2. Create an opening visual overview and a technical figure with real native
   frames and inline PNG and JPEG image elements. Use SVG with Chromium
   unless a different backend is explicitly requested. Render opaque 3×
   PNGs with `--frame-profile accessible` on white. Do not embed scene
   metadata in the PNGs placed in Word. Preserve the individual editable
   scenes, original assets, and standalone SVGs.
3. Verify frame boundary and label contrast on white and where artwork is
   adjacent. Measure the 3:1 and 4.5:1 targets separately. Render one
   selected-frame companion and verify that no frame chrome or unrelated
   member appears. Do not infer universal contrast from the white test.
4. Embed the generated figures in Word with captions and alternative text.
   Verify byte-identical image relationships, opaque backgrounds, and at
   least 300 effective ppi at placement. Inspect every final page for
   legibility, clipping, and pagination.
5. Return the DOCX, separate figures and sources, exact release identity,
   commands, hashes, and a verification report. Report functional Word
   acceptance and frame contrast separately. Mark unavailable editorial,
   font, editor, or visual checks as unverified.
