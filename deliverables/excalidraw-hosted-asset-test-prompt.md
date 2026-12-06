# Hosted asset delivery diagnostic

Install the Excalidraw Asset Probe plugin ZIP through the plugin upload flow.
In a new ChatGPT session, invoke `excalidraw-asset-probe` from that plugin,
not the separately installed small `asset-delivery-diagnostic` skill.
Independently investigate every asset in its `assets/manifest.json`. For each,
report discovery, resource readability, direct filesystem materialization,
absolute local path, actual byte count, SHA-256, expected values, and exact
failure stage and error. Do not copy large asset contents through model context.
Use host-supported resource-to-filesystem transfer when available. If no such
transfer exists, report it as unavailable rather than inventing a mechanism.
Do not access the internet or install dependencies.

Separately, attach the original Agent Toolkit 1.3.46 release ZIP directly to
the same conversation. Locate the attached ZIP as a file, read its central
directory, and stream `skills/excalidraw-full/scripts/native-runtime.json.gz`
directly to disk. Report the ZIP path, member name, extracted byte count and
SHA-256, and compare with the diagnostic manifest. Do not use the installed
skill resource reader for this attachment test. Preserve exact errors and
identify whether any failure occurred during discovery, reading, materializing,
or integrity verification. Return a table and a downloadable diagnostic log.
