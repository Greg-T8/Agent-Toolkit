# ---------------------------------------------------------------------------
# Description   : Tag a verified candidate and publish it as a draft GitHub Release
# Context       : Agent-Toolkit - release process, replacing the local release root
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-13
# Revision History:
#   2026-12-13 - Initial version
# ---------------------------------------------------------------------------
<#
.SYNOPSIS
    Tag a verified candidate and publish it as a draft GitHub Release.

.DESCRIPTION
    Takes a candidate plugin ZIP already verified as byte-identical across
    two local builds (per the build-skill-bundle guidance), tags its exact
    source commit as 'v<Version>', and creates a draft GitHub Release with
    exactly three assets: the ZIP, a generated SHA256SUMS.txt, and a
    release-provenance.md built from the existing build-provenance.md plus
    the release-specific details recorded here. The release is always
    created as a draft; publishing it is a separate, explicit step this
    script never takes.

.PARAMETER Version
    Plugin version this release ships, for example '1.3.68'.

.PARAMETER CandidateZipPath
    Path to the verified candidate ZIP.

.PARAMETER SourceCommit
    Full SHA of the commit the candidate was built from. Tagged as 'v<Version>'.

.PARAMETER ProvenancePath
    Path to the existing build-provenance.md for this candidate.

.PARAMETER ExpectedSha256
    SHA-256 the two local builds already agreed on. If given, the script
    refuses to proceed when the candidate ZIP's hash doesn't match.

.PARAMETER NotesPath
    Path to the drafted release notes body. If omitted, the release is
    created with no body for the operator to fill in before publishing.

.PARAMETER Latest
    Mark this release as the repository's latest.

.CONTEXT
    Agent-Toolkit - release process, issue #14.

.AUTHOR
    Greg Tate & coding agent

.NOTES
    Program: New-AgentToolkitRelease.ps1
#>
#requires -Version 7.0

[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory)]
    [string]$Version,

    [Parameter(Mandatory)]
    [string]$CandidateZipPath,

    [Parameter(Mandatory)]
    [string]$SourceCommit,

    [Parameter(Mandatory)]
    [string]$ProvenancePath,

    [string]$ExpectedSha256,
    [string]$NotesPath,
    [switch]$Latest
)

# Stage the three release assets beside the candidate before calling gh.
$StagingDirectory = Join-Path ([System.IO.Path]::GetDirectoryName((Resolve-Path $CandidateZipPath))) "release-$Version-staging"

$Main = {
    . $Helpers

    Confirm-Candidate
    $AssetPaths = New-ReleaseAssetSet
    New-DraftRelease -AssetPaths $AssetPaths
}

$Helpers = {
    function Confirm-Candidate {
        # Fail fast if the inputs don't exist or the hash doesn't match what was verified.
        if (-not (Test-Path -LiteralPath $CandidateZipPath -PathType Leaf)) {
            throw "Candidate ZIP not found: $CandidateZipPath"
        }
        if (-not (Test-Path -LiteralPath $ProvenancePath -PathType Leaf)) {
            throw "Build provenance not found: $ProvenancePath"
        }
        $CommitCheck = git cat-file -e "$SourceCommit^{commit}" 2>$null
        if ($LASTEXITCODE -ne 0) {
            throw "Source commit '$SourceCommit' does not exist in this checkout."
        }
        if ($ExpectedSha256) {
            $ActualHash = (Get-FileHash -LiteralPath $CandidateZipPath -Algorithm SHA256).Hash
            if ($ActualHash -ne $ExpectedSha256.ToUpperInvariant()) {
                throw "Candidate hash $ActualHash does not match the expected $ExpectedSha256. Refusing to release an unverified build."
            }
        }
    }

    function New-ReleaseAssetSet {
        # Write the ZIP copy, SHA256SUMS.txt, and release-provenance.md into one staging directory.
        New-Item -ItemType Directory -Path $StagingDirectory -Force | Out-Null
        $ZipName   = [System.IO.Path]::GetFileName($CandidateZipPath)
        $ZipCopy   = Join-Path $StagingDirectory $ZipName
        Copy-Item -LiteralPath $CandidateZipPath -Destination $ZipCopy -Force
        $Hash = (Get-FileHash -LiteralPath $ZipCopy -Algorithm SHA256).Hash.ToLowerInvariant()

        # Record the checksum in the conventional "<hash>  <filename>" form.
        $SumsPath = Join-Path $StagingDirectory 'SHA256SUMS.txt'
        "$Hash  $ZipName" | Set-Content -LiteralPath $SumsPath -Encoding utf8

        $ProvenancePath2 = Join-Path $StagingDirectory 'release-provenance.md'
        $BuildProvenance = Get-Content -LiteralPath $ProvenancePath -Raw
        $ReleaseNote = @"
$BuildProvenance

## Release

| Field | Value |
| --- | --- |
| Tag | ``v$Version`` |
| Tagged commit | ``$SourceCommit`` |
| Release asset SHA-256 | ``$Hash`` |
"@
        Set-Content -LiteralPath $ProvenancePath2 -Value $ReleaseNote -Encoding utf8

        return @($ZipCopy, $SumsPath, $ProvenancePath2)
    }

    function New-DraftRelease {
        param([string[]]$AssetPaths)

        # Build the gh invocation; --draft is never omitted.
        $Arguments = @(
            'release', 'create', "v$Version",
            '--target', $SourceCommit,
            '--title', "v$Version",
            '--draft'
        )
        $Arguments += $AssetPaths
        if ($NotesPath) { $Arguments += @('--notes-file', $NotesPath) }
        else { $Arguments += @('--notes', 'Draft release. Notes pending.') }
        if ($Latest) { $Arguments += '--latest' }

        if ($PSCmdlet.ShouldProcess("v$Version", 'Create draft GitHub Release')) {
            gh @Arguments
            if ($LASTEXITCODE -ne 0) { throw 'gh release create failed; see output above.' }
        }
    }
}

try {
    Push-Location -Path $PSScriptRoot
    & $Main
}
finally {
    Pop-Location
}
