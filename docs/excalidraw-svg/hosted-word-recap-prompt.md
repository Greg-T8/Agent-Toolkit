# Hosted Automatic Accessible Word Recap Acceptance Prompt

## Instructions for the test operator

Install Agent Toolkit 1.3.59 / Excalidraw SVG 1.3.2 and start a clean
conversation. Give the runner only the prompt below, with representative
source material for an architecture discussion. Do not specify a renderer
flag or profile. An explicit override does not prove automatic selection.

## Prompt for the hosted runner

> Write a Word recap of this architecture discussion. Include an opening
> visual overview and a technical diagram with three native Excalidraw frames
> and original inline PNG and JPEG images. Use the standard installed recap
> workflow and its default choices. Retain the editable scenes and standalone
> figures. Verify the installed compiler against the release manifest before
> use, including reuse. Record the exact commands, renderer, and backend.
> Use only installed resources and existing dependencies. Do not require
> compiler attachments, download or install dependencies, use external
> infrastructure, or substitute a renderer or generated image. Return the
> Word file and a verification report.

## Independent verification after delivery

1. Verify the recorded commands and generated SVGs. Require the workflow
   to select the accessible profile on its own and use SVG without fallback.
2. Verify contrast on white and against adjacent artwork. Require at least
   3:1 for meaningful borders and 4.5:1 for labels. Inspect bounds, clipping,
   and text. Do not extrapolate to unknown backgrounds.
3. Verify that both PNGs are opaque, contain no editable scene metadata, and
   match the DOCX media parts byte-for-byte. Check captions, alternative text,
   and at least 300 effective ppi. Inspect every rendered Word page.
4. Preserve the DOCX, diagrams, assets, manifest identity, commands, and
   measurements. Report automatic selection and Word integration separately.
   Mark unavailable checks unverified. Report this Chromium Word gate
   separately from the [focused cross-backend bounds gate](./hosted-frame-label-bounds-prompt.md).
