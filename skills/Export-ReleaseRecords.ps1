# ---------------------------------------------------------------------------
# Description   : Copy release documents and task records into the records repository
# Context       : Agent-Toolkit - retiring the local Agent-Toolkit.releases directory
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-13
# Revision History:
#   2026-12-13 - Initial version
# ---------------------------------------------------------------------------
<#
.SYNOPSIS
    Copy release documents and task records into the records repository.

.DESCRIPTION
    Copies everything under the local release root's 'records/' directory,
    the non-ZIP documents under 'candidates/' and '1.3.66/', the one
    pinned-baseline ZIP exception, and the untracked ChatGPT transcript,
    into a clone of the private Agent-Toolkit-records repository. Verifies
    every copied file's SHA-256 against its source immediately after
    copying. Appends a resolution table to the destination's records/index.md
    mapping each old absolute source path to its new destination path.

    Never deletes anything at the source. Deleting the local release root
    is a separate, explicit step the operator takes only after this
    script's hash verification succeeds and the records repository has
    been pushed and independently re-verified.

.PARAMETER SourceRoot
    The local release root to migrate out of.

.PARAMETER DestinationRoot
    The records repository clone to migrate into.

.PARAMETER BaselineZipRelativePath
    Path, relative to SourceRoot, of the one 1.3.67 candidate ZIP kept as
    the pinned baseline for skills/pilots/shared-script-delivery/build_rights_candidate.py.

.PARAMETER TranscriptPath
    Path to the untracked ChatGPT transcript to move into records/research/.

.CONTEXT
    Agent-Toolkit - release process, issue #14.

.AUTHOR
    Greg Tate & coding agent

.NOTES
    Program: Export-ReleaseRecords.ps1
#>
#requires -Version 7.0

[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'Medium')]
param(
    [string]$SourceRoot = 'C:/Users/gregt/LocalCode/Agent-Toolkit.releases',
    [string]$DestinationRoot = 'C:/Users/gregt/LocalCode/Agent-Toolkit-records',
    [string]$BaselineZipRelativePath = 'candidates/1.3.67/retire-excalidraw-lite-full-338648a-20261211T113257449Z-a/agent-toolkit-1.3.67.plugin.zip',
    [string]$TranscriptPath = 'C:/Users/gregt/LocalCode/Agent-Toolkit/docs/Excalidraw Skill Development - ChatGPT Transcript.md'
)

# Collect every (source, destination) pair planned so the resolution table and
# -WhatIf reporting share one list with the actual copy step.
$PlannedMoves = [System.Collections.Generic.List[pscustomobject]]::new()

$Main = {
    . $Helpers

    Add-PlannedMove -Category 'records'
    Add-PlannedMove -Category 'candidates' -ExcludeZip
    Add-PlannedMove -Category '1.3.66' -ExcludeZip
    Add-BaselineZipMove
    Add-TranscriptMove

    Copy-PlannedFile
    Update-ResolutionTable
}

$Helpers = {
    function Add-PlannedMove {
        param([string]$Category, [switch]$ExcludeZip)

        # Queue every file under one source subdirectory for the same relative
        # path under the destination, skipping ZIPs when asked.
        $SourceDirectory = Join-Path $SourceRoot $Category
        if (-not (Test-Path -LiteralPath $SourceDirectory)) {
            Write-Warning "Source category not found, skipping: $SourceDirectory"
            return
        }
        Get-ChildItem -LiteralPath $SourceDirectory -File -Recurse | ForEach-Object {
            if ($ExcludeZip -and $_.Extension -eq '.zip') { return }
            $RelativePath = $_.FullName.Substring($SourceRoot.Length).TrimStart('\', '/')
            $PlannedMoves.Add([pscustomobject]@{
                SourcePath      = $_.FullName
                DestinationPath = Join-Path $DestinationRoot $RelativePath
            })
        }
    }

    function Add-BaselineZipMove {
        # The one ZIP exception: pinned as build_rights_candidate.py's baseline.
        $SourcePath = Join-Path $SourceRoot $BaselineZipRelativePath
        if (-not (Test-Path -LiteralPath $SourcePath -PathType Leaf)) {
            throw "Baseline ZIP not found: $SourcePath"
        }
        $PlannedMoves.Add([pscustomobject]@{
            SourcePath      = $SourcePath
            DestinationPath = Join-Path $DestinationRoot $BaselineZipRelativePath
        })
    }

    function Add-TranscriptMove {
        # Move the private transcript out of the public repository entirely.
        if (-not (Test-Path -LiteralPath $TranscriptPath -PathType Leaf)) {
            Write-Warning "Transcript not found, skipping: $TranscriptPath"
            return
        }
        $FileName = [System.IO.Path]::GetFileName($TranscriptPath)
        $PlannedMoves.Add([pscustomobject]@{
            SourcePath      = $TranscriptPath
            DestinationPath = Join-Path $DestinationRoot "records/research/$FileName"
        })
    }

    function Copy-PlannedFile {
        # Copy every queued file, then re-hash it at the destination before
        # trusting the move; abort without touching the source on any mismatch.
        foreach ($Move in $PlannedMoves) {
            if (-not $PSCmdlet.ShouldProcess($Move.DestinationPath, "Copy from $($Move.SourcePath)")) { continue }
            $DestinationDirectory = [System.IO.Path]::GetDirectoryName($Move.DestinationPath)
            New-Item -ItemType Directory -Path $DestinationDirectory -Force | Out-Null
            Copy-Item -LiteralPath $Move.SourcePath -Destination $Move.DestinationPath -Force

            $SourceHash      = (Get-FileHash -LiteralPath $Move.SourcePath -Algorithm SHA256).Hash
            $DestinationHash = (Get-FileHash -LiteralPath $Move.DestinationPath -Algorithm SHA256).Hash
            if ($SourceHash -ne $DestinationHash) {
                throw "Hash mismatch after copy, source left untouched: $($Move.SourcePath)"
            }
        }
        if ($WhatIfPreference) {
            Write-Host "Planned $($PlannedMoves.Count) file(s); re-run without -WhatIf to copy and verify them."
        }
        else {
            Write-Host "Copied and verified $($PlannedMoves.Count) file(s)."
        }
    }

    function Update-ResolutionTable {
        param()

        # Record the old-path -> new-path mapping for every file actually moved.
        if ($WhatIfPreference) { return }
        $IndexPath = Join-Path $DestinationRoot 'records/index.md'
        New-Item -ItemType Directory -Path (Join-Path $DestinationRoot 'records') -Force | Out-Null
        if (-not (Test-Path -LiteralPath $IndexPath)) {
            Set-Content -LiteralPath $IndexPath -Encoding utf8 -Value @(
                '# Records index'
                ''
                '## Resolution table: Agent-Toolkit.releases migration'
                ''
                '| Old path | New path |'
                '| --- | --- |'
            )
        }
        $Rows = $PlannedMoves | ForEach-Object { "| ``$($_.SourcePath)`` | ``$($_.DestinationPath)`` |" }
        Add-Content -LiteralPath $IndexPath -Value $Rows -Encoding utf8
    }
}

try {
    Push-Location -Path $PSScriptRoot
    & $Main
}
finally {
    Pop-Location
}
