# Installed runtime delivery test

Run this after importing the **Excalidraw Runtime Delivery Probe** plugin. Start a
new ChatGPT conversation. Do not attach files to that conversation. Paste the
prompt below.

## Prompt

Use the installed `excalidraw-runtime-delivery-probe` skill from the Excalidraw
Runtime Delivery Probe plugin. Run a no-attachment test of its packaged canary
on the execution filesystem. Do not use the network, install dependencies,
guess internal endpoints or file paths, or reproduce asset bytes in model
context. Do not substitute an agent-written program for the packaged canary.

Read `assets/manifest.json` for expected sizes, SHA-256 hashes, and the success
marker. Attempt the following routes independently. A route that is unavailable
does not prevent testing the other routes.

1. **Direct filesystem access.** Discover the tool-provided skill root or
   mounted paths, if any. From the actual execution environment, try reading
   `scripts/canary.mjs`, `assets/canary-payload.bin`, and
   `assets/canary-payload.gz`. If the binary is unavailable but the gzip is
   available, verify the gzip, then decompress it to a new local file and verify
   the decoded bytes against the payload manifest. Execute the verified canary.
2. **Reader and layout controls.** Test the exact discovered resource paths
   for `scripts/canary.mjs`, `assets/canary-source.txt`, and
   `references/canary-source.txt`. These contain identical bytes. Also test the
   raw binary, gzip, single Base64 text asset, and each of the four Base64 parts.
   Measure bytes and SHA-256 inside the reader's tool context when possible.
   Return only metadata and errors. Do not describe reader-side success as a
   filesystem read or transfer.
3. **Tool-to-tool delivery.** Look for a documented materialization operation
   or a supported orchestration tool that can call both the skill reader and a
   file-writing or execution tool in one programmatic context. Use only exposed
   interfaces and allow the returned bytes to pass directly tool-to-tool, not
   through model output or model-authored tool arguments. If the tools cannot
   be composed this way, report the missing capability and stop this branch.
   If they can, first transfer the readable canary source to `canary.mjs` and
   verify its file bytes. Then try reconstructing the payload independently
   from the one Base64 text asset and from the four ordered parts. Verify each
   encoded input and decoded part, then the final binary. Use separate output
   files so no successful route can accidentally satisfy a different route.
   For each verified payload, run Node on the verified canary script with the
   payload path, expected byte count, and expected SHA-256 as arguments.

After the delivery probe, perform a separate native-render acceptance check
without attachments. Locate the installed `excalidraw-full` skill's packaged
`scripts/render-excalidraw.mjs` and `scripts/native-runtime.json.gz` on the
execution filesystem. Do not generate an Excalidraw-looking image with
ChatGPT image generation or any other image model. Do not use Pillow, Lite,
a browser screenshot, hand-authored SVG/PNG, or another renderer as a
substitute. Do not install dependencies or use network access. If the
installed native runtime cannot be executed, mark this check **blocked** and
report the exact stage and error; do not request or use an attachment
fallback.

Create and preserve a small editable `.excalidraw` scene, then execute the
packaged native exporter against that scene to produce a PNG. Retain both the
scene and generated PNG as files. Verify that the scene still exists and was
not replaced or modified by export. Report the renderer/runtime version,
runtime source path, runtime SHA-256, exact export command, exit code, and
output file path. Include the exporter output that proves completion. A
visually similar image, a successful preflight alone, or claimed execution
without these facts is a failed acceptance check.

Return a downloadable log containing the discovered tool capabilities and a
row per route and asset: discovered URI, reader result, execution filesystem
path, byte count, SHA-256, execution command and exit code if applicable, and
exact failure stage and error. Include the canary's actual stdout if it ran.
Mark a delivery route passed only when the execution filesystem contains
byte-verified assets and the packaged canary emits the expected marker. Mark
the separate native-render check passed only when the installed packaged
exporter produced the requested PNG from the preserved editable scene and the
listed provenance facts were observed. If no delivery route passes,
distinguish unreadable resources from absent materialization or orchestration
capabilities. Do not claim anything about full-runtime scale based on the
canary probe.
