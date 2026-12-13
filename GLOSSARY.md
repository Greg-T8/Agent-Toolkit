# Agent Toolkit glossary

This glossary fixes the terms used across Agent Toolkit's skills, release records, and planning. When a document, issue, or skill names one of these concepts, it uses the term defined here.

## Diagrams

**Excalidraw SVG**:
The skill that builds an Excalidraw scene and renders it to SVG and PNG with its own compiler instead of Excalidraw's engine. A new name is pending.
_Avoid_: Excalidraw Lite, Excalidraw Full (both retired)

**Compiler**:
`render_scene.py`, the Python program in Excalidraw SVG that turns a scene into SVG and drives rasterization.
_Avoid_: Renderer, when the compiler is meant

**Native scene file**:
The `.excalidraw` JSON file that opens and edits at excalidraw.com. Excalidraw SVG always delivers one with its renders.
_Avoid_: Native export

**Native rendering**:
An image drawn by Excalidraw's own engine. Excalidraw SVG never produces one and never labels its output as one.
_Avoid_: Native export, official render

**Editable PNG**:
A PNG that embeds a recoverable Excalidraw scene.

**Flattened PNG**:
A PNG with no scene data or source assets, safe to publish.

**Source-bearing**:
Describes a deliverable that contains native scene files or editable PNGs.

## Hosted delivery

**Delivery cache**:
The six-file ZIP in the ChatGPT Library that holds the authenticated scripts.

**Library**:
ChatGPT's store of generated files, which persists across conversations.

**Trust record**:
The small record installed with the plugin that anchors authentication of the delivery cache.

**Independent loader**:
The small script staged from the installed plugin that authenticates the host helper.

**Staging**:
Writing a script into the hosted sandbox, by retyping it or by recovering it from the delivery cache.

## Recaps

**Publication-only**:
A recap mode that delivers the Word document without editable sources.

## Acceptance

**Hosted acceptance**:
A test in ChatGPT Web of the imported plugin.
_Avoid_: Local verification, which is a different check

**Scoped acceptance**:
Acceptance of functional behavior, with the strict gates that remain open recorded.

**Strict gate**:
An acceptance criterion beyond functional behavior, such as exact wording, provenance, or evidence, that can stay open after scoped acceptance.
