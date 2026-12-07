# Hosted Crop and Flip Acceptance Prompt

## Set up the run

Install Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0 and start a clean
conversation. Use the prompt below. The installed SVG skill provides the
compiler, manifest, and three plain-text scenes with inline images. The
approved native comparison is in the [local results](./local-crop-flip-validation.md).

## Prompt for the hosted runner

> Verify Excalidraw SVG 1.4.0 crop and flip behavior using installed
> resources only. Retrieve the trusted compiler manifest and
> `references/crop-flip/expected.json` from the installed SVG skill.
> Stage the original compiler and the three scenes named in the oracle.
> Independently match compiler and scene byte counts and SHA-256 values
> before execution. Record any failed or repeated staging attempts. Recheck
> the compiler before warm reuse. No mismatch may execute.
>
> Run the transform matrix with both Chromium and CairoSVG at 1× and 3×.
> Select each backend explicitly. Sample all 52 probes in every render
> using the declared tolerances and the actual SVG viewBox and raster
> dimensions. Verify the original PNG and JPEG payload hashes in each SVG.
> Parse internal clip references and confirm no external references.
>
> Render the isolated scene at zero and nonzero padding and check dimensions
> and clear alpha. Render the frame fixture both whole and selected. Check
> member layering and opacity on transparent, white, and translucent
> backgrounds. Verify the four selected-frame probes, exact viewport,
> absence of chrome, and rounded clipping. Include a test with a crop member
> that lies inside the frame's bounding box but outside a rounded corner.
> Recover the original scene byte for byte from opt-in PNG metadata in both
> selection modes.
>
> Check fail-closed behavior with malformed crops, dimension mismatch,
> invalid signs, unbounded projected geometry, and an invalid off-frame
> crop. Verify exit 1 and neither output written. Keep the installed
> compiler unchanged. Don't install or download anything, require an
> attachment, call an external service, substitute an image, or switch
> renderer or backend. If a required backend is unavailable, mark its
> results unverified. Do not substitute a claim of hosted Full parity for
> the local native comparison.
>
> Return the original SVGs and PNGs, the manifest, verified source hashes,
> measured probes, and exact commands with exit codes and durations. Report
> cold staging and warm reuse separately. Distinguish clipped pixels from
> redaction. Don't report successful editor import unless you tested it in
> the editor.

## Verify the result

Compare the probe ledger with the installed oracle. Inspect paired renders
for each backend and the visible crop edges. Report any coverage difference
outside the one-pixel edge band separately from interpolation inside the crop.
Review the [acceptance matrix](./image-crop-and-flip.md#feature-specific-acceptance-criteria)
and keep the [CairoSVG text defects](./cairosvg-frame-text-investigation.md)
out of the crop and flip verdict.
