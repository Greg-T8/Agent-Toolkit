# Reproduce the Task 05E-4 candidate

Run from the assigned Windows worktree. Preserve the dirty Task 05D
overlay and the archived checkout. Use a new output directory. These runs
used Python 3.14.6 and the dependencies already on the machine. No hosted
test, download, or installation is part of the reproduction.

## Verify the inputs and build twice

The checkpoint is `16014bbde3f14d4beb5db6296797f0c7de6bd9f1`, tree
`5f9abd6b00ee0e44ea674cf88c219203d1c9e10c`. Use the Task 05D artifact pinned
by its [register](../../skills/_bundles/task05d/register.json). The installed
1.3.65 skill files are a second local source for guidance, loader, trust,
manifests, executables, and source blocks. The builder compares them with
the pinned candidate before rebinding. Neither source establishes which
full ZIP a host imported.

```powershell
# Select the retained candidate and actual installed resources.
$task05e4Python = 'C:/Users/gregt/AppData/Local/Python/pythoncore-3.14-64/python.exe'
$task05e4Base = (Resolve-Path 'skills/_bundles/task05d/build-a/agent-toolkit-1.3.65.plugin.zip').Path
$task05e4Installed = 'C:/Users/gregt/.codex/plugins/cache/created-by-me-remote/agent-toolkit/1.3.65'
$task05e4Builder = 'skills/pilots/shared-script-delivery/build_recap_delivery_candidate.py'
$task05e4Out = 'skills/_bundles/05e4-replay'

# Build independent archives and compare their identities.
& $task05e4Python -B $task05e4Builder $task05e4Base $task05e4Installed "$task05e4Out/a/agent-toolkit-1.3.66.plugin.zip"
& $task05e4Python -B $task05e4Builder $task05e4Base $task05e4Installed "$task05e4Out/b/agent-toolkit-1.3.66.plugin.zip"
Get-Item -LiteralPath "$task05e4Out/a/agent-toolkit-1.3.66.plugin.zip", "$task05e4Out/b/agent-toolkit-1.3.66.plugin.zip" | Select-Object Name, Length
Get-FileHash -LiteralPath "$task05e4Out/a/agent-toolkit-1.3.66.plugin.zip", "$task05e4Out/b/agent-toolkit-1.3.66.plugin.zip"
```

The archive must contain 192 entries and 12 skills, with SHA-256
`b109e195ffbcc547acc322feebe888d358b4ebfe3388fb3ec0717e5e8d98a9de` and
21,364,311 bytes. The [acceptance register](../../skills/_bundles/05e4/register.json)
records exact inputs, builds, and path-level changes.

## Run the delivery and regression checks

Use the absolute dependency and browser paths. The local adapter checks
the actual synthetic package bytes and links. It does not invoke a hosted
agent or test whether the host makes a link available.

```powershell
# Configure the installed renderer dependencies and release fixtures.
$env:PYTHONPATH = (Resolve-Path '.venv/crop-flip-verification/windows-cairo-site').Path + ';C:/Program Files/Microsoft SDKs/Azure/CLI2/Lib/site-packages'
$env:PATH = 'C:/Program Files/TechSmith/Snagit;' + $env:PATH
$env:EXCALIDRAW_SVG_TEST_BROWSER = 'C:/Users/gregt/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'
$env:FLATTEN_BASELINE = (Resolve-Path 'skills/_bundles/loader-04f-final/agent-toolkit-1.3.63.plugin.zip').Path
$env:FLATTEN_CANDIDATE = (Resolve-Path 'skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-candidate-final/agent-toolkit-1.3.64.plugin.zip').Path
$env:INDEPENDENT_LOADER_CANDIDATE = $env:FLATTEN_BASELINE
$env:TASK05D_BASELINE = $env:FLATTEN_CANDIDATE
$env:TASK05D_CANDIDATE = $task05e4Base
$env:TASK05D_INTEGRATION_EVIDENCE = "$task05e4Out/05d"
$env:TASK05E4_BASELINE = $task05e4Base
$env:TASK05E4_CANDIDATE = (Resolve-Path "$task05e4Out/a/agent-toolkit-1.3.66.plugin.zip").Path
$env:TASK05E4_EVIDENCE = "$task05e4Out/e3"
$env:TEMP = (Resolve-Path $task05e4Out).Path
$env:TMP = $env:TEMP

# Run the corrective delivery checks and unchanged regressions.
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_recap_delivery_set.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_recap_flattened_word.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_flattened_png_safety.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_flattened_png_delivery.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_independent_loader.py' -v
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_manifest_delivery.py' -v
& $task05e4Python -B skills/personal/writing/editorial-style/scripts/test_editorial_check.py
& pwsh -NoProfile -File skills/tests/Test-SkillArchiveRelease.ps1

# Run the unchanged opt-in native renderer comparison.
$env:EXCALIDRAW_SVG_TEST_FULL = '1'
& $task05e4Python -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg_crop_flip.py' -k native_reference -v
```

For the eight runnable 1.3.61 tests, use the filtered command in the
[Task 05D reproduction](./task05d-reproduction.md#run-the-integration-and-regressions).
The historical package comparison still requires the unavailable exact
1.3.60 ZIP. For the hard-link test, use the focused command in the same
record if the full renderer suite cannot create the fixture.

The full PowerShell packaging test also expects the separate Matt Pocock
upstream sources, which this worktree lacks. The
[Agent Toolkit-only test copy](../../skills/_bundles/05e4/archive-release-agent-only.ps1)
removes the branch from its Matt Pocock comment through the line before the
Agent Toolkit archive update. It also points `$SkillsRoot` at this worktree.
Run that copy with `pwsh -NoProfile -File` for the scoped result. Do not
interpret its exit as a successful full cross-bundle run.

Use a fresh evidence path for every run. The [acceptance register](../../skills/_bundles/05e4/register.json)
links process exits, exact child commands, and the fixture delivery register.
Keep all private source and authenticated cache material out of the evidence
report and any publication artifact.
