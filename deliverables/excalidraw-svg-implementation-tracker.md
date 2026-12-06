# Excalidraw SVG implementation tracker

This repository tracker separates hosted acceptance from implementation
status for Agent Toolkit 1.3.55 / Excalidraw SVG 1.2.0. The
[feature roadmap](./excalidraw-svg-advanced-feature-proposal.md) covers later
renderer features.

| ID | Work item | Status | Evidence or exit condition |
| --- | --- | --- | --- |
| `SVG-A1` | Automatic recap renderer and backend selection | Hosted accepted | Excalidraw SVG and Chromium selected without a renderer override. Attachment-free staging, independent source verification, and four successful invocations. See the [acceptance record](./excalidraw-svg-acceptance-record.md). |
| `SVG-A2` | Basic framed architecture rendering | Hosted accepted | Three scene frames, 21 total members, and three corresponding SVG clips in the full-scene Chromium recap. This does not close `SVG-A5`. |
| `SVG-A3` | Word recap integration | Hosted accepted | Two opaque 3× PNGs embedded without byte changes. Hosted visual inspection and a separate ChatGPT rerender each covered all three pages. |
| `SVG-A4` | Full hosted alpha regression | Pending hosted test | Run the [alpha matrix](./excalidraw-svg-alpha-hosted-prompt.md) and record each result. |
| `SVG-A5` | Full hosted frame clipping suite | Pending hosted test | Run the [frame suite](./excalidraw-svg-frames-hosted-prompt.md) and record each result. |
| `SVG-D1` | Compiler delivery scalability | Evaluation complete | [Delivery evaluation](./excalidraw-svg-delivery-and-frame-evaluation.md#compiler-delivery): keep one shipped entry point. Compare first-pass staging reliability before adopting runtime modules. No refactor approved or implemented. |
| `SVG-D2` | Frame presentation options | Evaluation complete | [Frame presentation evaluation](./excalidraw-svg-delivery-and-frame-evaluation.md#frame-presentation): consider an opt-in SVG export profile. No presentation changes implemented. |
| `SVG-I1` | Initial embedded images | Plan ready; implementation gated | Both `SVG-A4` and `SVG-A5` must pass. Follow the [initial image plan](./excalidraw-svg-embedded-image-plan.md#phase-2-initial-image-support). |
| `SVG-I2` | Image cropping and flipping | Plan ready; sequenced after initial support | Both hosted baseline gates must pass, followed by initial image acceptance under `SVG-I1`. Follow the [advanced transformation plan](./excalidraw-svg-embedded-image-plan.md#phase-3-cropping-and-flipping). |
