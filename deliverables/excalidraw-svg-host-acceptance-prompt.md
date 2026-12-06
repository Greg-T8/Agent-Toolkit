# Excalidraw SVG attachment-free acceptance test

Run this prompt in a new ChatGPT conversation after importing the rebuilt Agent
Toolkit plugin. Do not attach files to the conversation.

## Prompt

Use the installed `excalidraw-svg` skill. Test its actual packaged compiler in
this execution environment. Do not use conversation attachments, external
network access, runtime downloads, dependency installation, hosted services,
or image generation. Do not replace the packaged compiler with model-written
rendering code. Preserve the editable `.excalidraw` scene throughout the test.

1. Independently read the installed skill's `scripts/release-manifest.json`
   from its skill resource. Retrieve and stage the packaged compiler and that
   manifest. **Before executing the compiler**, calculate its byte count and
   SHA-256 in the execution filesystem and compare both to the manifest.
   Report the manifest's Agent Toolkit version, skill version, expected and
   observed byte count and SHA-256, resource paths, and failure stage. Stop
   compiler execution if either comparison fails. A match proves consistency
   with the installed manifest, not a digital signature. Do not use an
   attachment, external download, or model-authored replacement compiler.
2. Create an editable scene using supported element fields: a rotated,
   partially transparent rounded rectangle with a dashed border and hachure
   fill; an ellipse with a dotted border and crosshatch fill; a diamond; a
   curved arrow and a stored elbow arrow with different supported arrowheads;
   a line; and multiline, aligned Nunito and Cascadia text. Use `roughness: 0`.
3. Run the installed compiler to create standalone SVG and transparent PNG
   with Chromium, then independently create PNG with CairoSVG. Run each
   backend explicitly. Do not switch automatically. Record commands, exit
   codes, backend versions, actual output dimensions, alpha-channel results,
   font predictions, actual Chromium CDP glyph fonts, CairoSVG's actual-font
   verification status, and the source and output paths. Confirm that code
   text uses a verified monospace font or report the deviation. Confirm
   the original scene's hash is unchanged. Visually inspect both images.
4. Check horizontal and vertical content utilization and inspect for clipped
   text, strokes, curves, and arrowheads. Compare SVG viewBox and PNG pixel
   dimensions against the requested scale and padding. Re-render with a
   different padding and verify the bounds change rather than cropping a PNG.
5. Render an opaque white version with `--background '#ffffff'` and confirm
   its corner pixels are white and opaque. Confirm `--transparent` produces
   transparent corners. Create a small Word recap using the opaque PNG,
   retain the editable scene, and verify the embedded figure in the document.
6. Exercise an unsupported frame or image and nonzero roughness. Confirm each
   fails with an actionable diagnostic rather than omitting the element.
7. Create a PNG with `--embed-scene`. Check its embedded scene against the
   original without sending the scene elsewhere. If an actual Excalidraw
   editor is independently available offline, open the PNG there and verify
   its elements are editable. Otherwise mark editor import **unverified**;
   metadata extraction alone is not an editor acceptance test.
8. Report SVG and PNG as **non-native Excalidraw approximations**, list font
   and visual differences, and deliver the scene, SVG, PNGs, and a concise
   test log. If any resource or dependency is unavailable, state the exact
   failure and continue independent checks. Do not claim success from the
   earlier backend feasibility probe.
