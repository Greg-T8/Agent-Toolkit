# Hosted Crop and Flip Word Integration Prompt

## Set up the run

Install Agent Toolkit 1.3.60 / Excalidraw SVG 1.4.0. Start a clean
conversation with an architecture discussion as source material. Do not
specify the renderer, backend, or frame profile in the prompt. This run
tests automatic selection, not an explicit override.

## Prompt for the hosted runner

> Write a Word recap of this architecture discussion. Include an overview
> and a technical diagram using three actual Excalidraw frames. Use the
> default installed recap workflow; record the selections it makes.
>
> Include an independently scaled PNG crop with a horizontal flip and a
> rotated JPEG crop with both axes flipped. Use the original inline assets
> and native crop and scale records from the installed SVG skill's
> `references/crop-flip/transform-matrix.excalidraw` as the source for
> those elements. Adapt their placement to the architecture diagram.
> Include one transformed member crossing a rounded frame edge and keep
> labels and neighboring content readable. Don't replace those elements
> with flattened raster crops or generated images.
>
> Use the installed compiler and independently verify its byte count
> and SHA-256 against the release manifest before execution or reuse.
> Do not require attachments, download or install dependencies, call
> external services, or silently substitute a renderer or backend. Use
> opaque high-resolution Word figures. Preserve the editable scenes and
> standalone exports separately from the Word file; don't include editable
> scene metadata in the PNGs embedded in Word.
>
> Render and inspect every final Word page. Return the DOCX, sources,
> exports, and a verification report. Record exact commands, exit codes,
> effective ppi, crop and flip checks, and compiler staging and reuse.
> Distinguish manual editorial review from an actual checker run and report
> unverified checks as such.

## Verify the result

1. Verify automatic selection of Excalidraw SVG 1.4.0, Chromium, and the
   accessible frame profile. Record fallbacks as failures for this gate.
2. Verify crop and flip values in the editable scenes, transformed imagery
   and clipping in the final figures, and original raster hashes in the SVG.
3. Verify opacity, exact PNG embedding, at least 300 effective ppi,
   captions, alternative text, and no editable PNG metadata. Inspect all
   final pages. Measure frame contrast on the canvas and check adjacent art.
4. Report this Word verdict separately from the [hosted renderer matrix](./hosted-crop-flip-prompt.md)
   and the [1.3.59 production baseline](./acceptance-record.md#hosted-chromium-word-publication-agent-toolkit-1359).
