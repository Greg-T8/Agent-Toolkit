# ---------------------------------------------------------------------------
# Description   : Gather merged pull requests and commits since the last release tag
# Context       : Agent-Toolkit - deterministic input for agent-drafted release notes
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-13
# Revision History:
#   2026-12-13 - Initial version
# ---------------------------------------------------------------------------
<#
.SYNOPSIS
    Gather merged pull requests and commits since the last release tag.

.DESCRIPTION
    Finds the most recent `v*` tag reachable from the target branch (or
    accepts one explicitly), then lists every pull request GitHub recorded
    as merged into that branch after the tag's commit, and the raw commit
    log for the same range. Performs no reasoning about the content: an
    agent drafts the changelog entry and release notes from this output.
    Writes one JSON object to stdout, or to -OutputPath if given.

.PARAMETER Branch
    Branch the release ships from. Defaults to 'main'.

.PARAMETER SinceTag
    Tag to gather changes after. Defaults to the latest reachable `v*` tag.
    Pass an explicit empty string to gather the full history (first release).

.PARAMETER OutputPath
    File to write the JSON result to. Defaults to writing to stdout.

.CONTEXT
    Agent-Toolkit - release process, issue #14.

.AUTHOR
    Greg Tate & coding agent

.NOTES
    Program: Get-AgentToolkitReleaseNotesData.ps1
#>
#requires -Version 7.0

[CmdletBinding()]
param(
    [string]$Branch = 'main',
    [string]$SinceTag,
    [string]$OutputPath
)

# Keep the gathering sequence to range resolution, then two independent reads.
$Main = {
    . $Helpers

    $Repository = Resolve-RepositorySlug
    $Range      = Resolve-ReleaseRange -Repository $Repository
    $Result     = [ordered]@{
        repository   = $Repository
        branch       = $Branch
        sinceTag     = $Range.SinceTag
        sinceCommit  = $Range.SinceCommit
        pullRequests = @(Get-MergedPullRequest -Repository $Repository -Range $Range)
        commits      = @(Get-CommitLogEntry -Range $Range)
    }

    Save-Result -Result $Result
}

$Helpers = {
    function Resolve-RepositorySlug {
        # Read the owner/repo slug gh already resolves from this checkout's remote.
        $Slug = gh repo view --json nameWithOwner --jq '.nameWithOwner'
        if ($LASTEXITCODE -ne 0 -or -not $Slug) {
            throw 'Could not resolve the repository from the current checkout.'
        }
        return $Slug.Trim()
    }

    function Resolve-ReleaseRange {
        param([string]$Repository)

        # An explicit empty -SinceTag means "gather everything" (first release).
        if ($PSBoundParameters.ContainsKey('SinceTag') -and [string]::IsNullOrEmpty($SinceTag)) {
            return [pscustomobject]@{ SinceTag = $null; SinceCommit = $null }
        }

        $Tag = $SinceTag
        if (-not $Tag) {
            $Tag = (git tag --list 'v*' --sort=-creatordate | Select-Object -First 1)
        }
        if (-not $Tag) {
            return [pscustomobject]@{ SinceTag = $null; SinceCommit = $null }
        }

        $Commit = (git rev-list -n 1 $Tag)
        if (-not $Commit) {
            throw "Tag '$Tag' did not resolve to a commit."
        }
        return [pscustomobject]@{ SinceTag = $Tag; SinceCommit = $Commit.Trim() }
    }

    function Get-MergedPullRequest {
        param([string]$Repository, [pscustomobject]$Range)

        # List merged PRs into the target branch; filter to the range in PowerShell,
        # since gh's search API doesn't take an arbitrary commit as a lower bound.
        $Json = gh pr list --repo $Repository --state merged --base $Branch --limit 500 `
            --json number,title,body,labels,mergeCommit,mergedAt
        $All = $Json | ConvertFrom-Json
        if (-not $Range.SinceCommit) { return $All }

        $Cutoff = [datetimeoffset](git show -s --format=%cI $Range.SinceCommit).Trim()
        return @($All | Where-Object { [datetimeoffset]$_.mergedAt -gt $Cutoff })
    }

    function Get-CommitLogEntry {
        param([pscustomobject]$Range)

        # Raw commit log for the same range, reachable from $Branch.
        $LogRange = if ($Range.SinceCommit) { "$($Range.SinceCommit)..$Branch" } else { $Branch }
        $Lines = git log $LogRange --no-merges --format='%H%x1f%s%x1f%cI'
        return @($Lines | ForEach-Object {
            $Sha, $Subject, $Date = $_ -split "`u{1f}"
            [ordered]@{ sha = $Sha; subject = $Subject; date = $Date }
        })
    }

    function Save-Result {
        param([System.Collections.Specialized.OrderedDictionary]$Result)

        # Emit to the requested destination; stdout by default.
        $Payload = $Result | ConvertTo-Json -Depth 6
        if ($OutputPath) {
            Set-Content -LiteralPath $OutputPath -Value $Payload -Encoding utf8
        }
        else {
            $Payload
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
