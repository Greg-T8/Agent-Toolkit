# Reproduce the Task 05D candidate

Run from the assigned Agent Toolkit worktree with native Windows tooling.
Use a new output directory. No network access or installation is required
for the recorded checks. The [machine-readable register](../../skills/_bundles/task05d/register.json)
lists package, source, and evidence identities.

## Establish the input

The assigned checkpoint is `16014bbde3f14d4beb5db6296797f0c7de6bd9f1`.
The archived Task 05 checkout at
`skills/_bundles/excalidraw-svg-flattened-png` has the same Git tree at
`b00300825b115d300361e7455477ead984ee2594`. Preserve the archived checkout.
Verify its complete
[Task 05C file and ZIP snapshot](../../skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05c/identity-after.json).

Copy only the verified archival overlay into a clean assigned worktree
with the matching tree. Preserve the two additional Task 05C files and their
archived originals. The [Task 05D diff](../../skills/_bundles/task05d/task05d.patch)
is relative to this restored baseline, not directly to Git HEAD.

The pinned local 1.3.64 input has SHA-256
`303c6825b75b82a4b5105c853aa782109c6f3a6deaca8ed5b538b5736c783756`
and is 21,360,929 bytes. Do not substitute an installed 1.3.63 bundle.

## Generate both ZIPs

Use the pinned runtime for byte-for-byte reproducibility. The Windows runner
used Python 3.14.6. The candidate follows the Task 05 deterministic overlay
procedure, not a fresh build of the underlying 1.3.60 package.

```powershell
# Configure a new local replay directory and the exact Task 05 inputs.
$task05dOut = 'skills/_bundles/task05d-replay'
$task05dPython = 'C:/Users/gregt/AppData/Local/Python/pythoncore-3.14-64/python.exe'
$task05dBaseline = (Resolve-Path 'skills/_bundles/excalidraw-svg-flattened-png/skills/_bundles/task05-candidate-final/agent-toolkit-1.3.64.plugin.zip').Path
$task05dBuilder = 'skills/pilots/shared-script-delivery/build_recap_candidate.py'

# Regenerate the source manifest and build each archive independently.
& $task05dPython -B $task05dBuilder source-manifest
& $task05dPython -B $task05dBuilder bundle $task05dBaseline "$task05dOut/build-a/agent-toolkit-1.3.65.plugin.zip"
& $task05dPython -B $task05dBuilder bundle $task05dBaseline "$task05dOut/build-b/agent-toolkit-1.3.65.plugin.zip"

# Compare size and SHA-256 with the recorded build outputs.
Get-Item -LiteralPath "$task05dOut/build-a/agent-toolkit-1.3.65.plugin.zip", "$task05dOut/build-b/agent-toolkit-1.3.65.plugin.zip" | Select-Object Name, Length
Get-FileHash -LiteralPath "$task05dOut/build-a/agent-toolkit-1.3.65.plugin.zip", "$task05dOut/build-b/agent-toolkit-1.3.65.plugin.zip"
```

See [build A](../../skills/_bundles/task05d/build-a.log) and
[build B](../../skills/_bundles/task05d/build-b.log). Both exited 0.

## Run the integration and regressions

These are the recorded test commands. The run logs combine standard output
and error and record each outer process exit. The integration harness also
retains exact child commands, genuine CLI output, process exits, and
sanitized integrity events separately. Logs contain no full executable
payloads. Use the dependency paths already present in the verification
environment:

```powershell
# Select the installed Chromium and the existing Windows libraries.
$env:PYTHONPATH = (Resolve-Path '.venv/crop-flip-verification/windows-cairo-site').Path + ';C:/Program Files/Microsoft SDKs/Azure/CLI2/Lib/site-packages'
$env:PATH = 'C:/Program Files/TechSmith/Snagit;' + $env:PATH
$env:EXCALIDRAW_SVG_TEST_BROWSER = 'C:/Users/gregt/AppData/Local/ms-playwright/chromium-1255/chrome-win64/chrome.exe'
$env:FLATTEN_BASELINE = (Resolve-Path 'skills/_bundles/loader-04f-final/agent-toolkit-1.3.63.plugin.zip').Path
$env:FLATTEN_CANDIDATE = $task05dBaseline
$env:INDEPENDENT_LOADER_CANDIDATE = $env:FLATTEN_BASELINE
$env:TEMP = (Resolve-Path $task05dOut).Path
$env:TMP = $env:TEMP

# Run the unchanged renderer, sanitizer, checker, and delivery suites.
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg*.py' -v
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_flattened_png_safety.py' -v
& $task05dPython -B skills/personal/writing/editorial-style/scripts/test_editorial_check.py
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_flattened_png_delivery.py' -v
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_independent_loader.py' -v
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_manifest_delivery.py' -v

# Rerun the hard-link case in native Windows if the sandbox denies the fixture.
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg_flatten.py' -k hardlink -v

# Exercise the existing native Full comparison separately.
$env:EXCALIDRAW_SVG_TEST_FULL = '1'
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_excalidraw_svg_crop_flip.py' -k native_reference -v

# Exercise local Word publication and migration using the pinned candidate.
$env:TASK05D_BASELINE = $task05dBaseline
$env:TASK05D_CANDIDATE = (Resolve-Path "$task05dOut/build-a/agent-toolkit-1.3.65.plugin.zip").Path
$env:TASK05D_INTEGRATION_EVIDENCE = "$task05dOut/integration"
& $task05dPython -B -m unittest discover -s skills/tests -p 'test_recap_flattened_word.py' -v
```

For the historical 1.3.61 run, the exact 1.3.60 plugin ZIP was unavailable.
Run the unchanged tests other than the comparison that requires that ZIP:

```powershell
# Select the original 1.3.61 package and run its eight independent tests.
$env:SHARED_DELIVERY_CANDIDATE = (Resolve-Path 'skills/_bundles/agent-toolkit-1.3.61.plugin.zip').Path
@'
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path("skills/tests").resolve()))
import test_shared_script_delivery as historical

assert not historical.BASELINE.exists(), "Run the complete suite if the 1.3.60 ZIP exists"
loader = unittest.TestLoader()
cases = [test for test in loader.loadTestsFromTestCase(historical.SharedScriptDeliveryTests)
         if not test.id().endswith(".test_package_inventory_and_scope")]
result = unittest.TextTestRunner(verbosity=2).run(unittest.TestSuite(cases))
sys.exit(0 if result.wasSuccessful() and result.testsRun == 8 and not result.skipped else 1)
'@ | & $task05dPython -B -
```

The [attempt logs](../../skills/_bundles/task05d/) preserve failed and
successful runs. The final integration evidence is:

- [Per-figure media and failure checks](../../skills/_bundles/task05d/integration-d/test_representative_word_recaps_and_failures/media-report.json)
- [Exact compiler and checker invocations](../../skills/_bundles/task05d/integration-d/test_representative_word_recaps_and_failures/invocations.json)
- [Installed-record and migration evidence](../../skills/_bundles/task05d/integration-d/test_release_overlay_and_migration/invocations.json)
- [Final editorial checker result](../../skills/_bundles/task05d/integration-d/test_representative_word_recaps_and_failures/editorial-result.json)

Word opened the final publication-only fixture as read-only and ran
`ExportAsFixedFormat` with format 17. The sandbox blocked Word COM, so
both native renders used the authorized COM route outside the sandbox.
Windows PowerShell 5.1 then rasterized the final PDF through
`Windows.Data.Pdf`. The [page preview](../../skills/_bundles/task05d/page-1.png)
is visual evidence separate from the Word media and editorial checks.

Keep source-bearing evidence separate from the Word publication example.
The local installed-package surrogate does not prove host import, cache
discovery, or ordinary hosted invocation.
