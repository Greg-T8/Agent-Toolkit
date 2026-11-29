---
name: groundme
description: Create a concise, portable Markdown handoff from the current conversation, grounded in relevant accessible sources, when the user wants to carry context to another provider.
metadata:
  author: Greg Tate
---

# Create a portable conversation handoff

Turn the current conversation into a concise Markdown file that lets another provider continue the work with minimal re-discovery. Use the visible conversation and any transcript the user provides; do not assume access to other chats or hidden history.

## Build the handoff

- Identify the conversation's main topic, active goal, and latest state. Keep only earlier details that explain current decisions, constraints, or unresolved work. Skip tangents and avoid reproducing the chat.
- Inspect relevant accessible files, links, and connected sources when they clarify or substantiate the conversation. Keep the source review scoped to the handoff. If a source is unavailable, say so instead of guessing what it contains.
- Separate confirmed facts, accepted decisions, proposals, assumptions, and unresolved questions. Preserve important rationale, constraints, and user preferences. Do not present plans as completed work or local files as proof of live behavior.
- Capture decisions, open items, next steps, constraints, and key context. Include the current status and a concise continuation prompt for the next provider. Omit empty sections; keep the handoff brief enough to scan.
- Record relevant source titles and links or file paths, along with available source dates and the date checked. Make clear which statements come from the conversation versus inspected sources when that distinction matters.
- Do not include passwords, tokens, keys, or other secret values. If access is needed to continue, note the required access without copying the secret.

## Save and deliver

Create a Markdown file named `YYYY-MM-DD - <topic or conversation thread name>.md`, using the current date and a concise title inferred from the conversation. Replace characters that are invalid in filenames while keeping the title recognizable. Determine the final path before writing and write directly to that path when possible.

Use the environment's downloadable-file or artifact capability when available. If that capability generates a file with a different name, rename the underlying file before delivery. If it cannot preserve the requested filename, save the file with the exact name in an accessible workspace location and provide that file instead. Do not ask the user to choose a filename or destination unless the environment requires a destination they have not supplied.

Before sharing the handoff, verify that the actual saved file's basename starts with the current `YYYY-MM-DD - ` prefix and ends in `.md`. Make the download or file link point to that exact file; changing only the displayed link text does not satisfy the naming requirement. If the filename check fails, rename the file and verify again before delivery.

Use a clear structure suited to the conversation. A useful starting point is:

```markdown
# <Topic>

Prepared: YYYY-MM-DD

## Goal and current state
## Decisions
## Constraints and key context
## Open items
## Next steps
## Sources and evidence
## Prompt for the next provider
```

Include only sections that add useful context. The continuation prompt should tell the next provider what to do next and what established decisions or constraints to honor; it must not introduce new requirements.
