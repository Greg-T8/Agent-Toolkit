# ---------------------------------------------------------------------------
# Description   : Exercise cross-app archive preflight and release safeguards
# Context       : Agent-Toolkit - local plugin packaging regression checks
# Author        : Greg Tate & coding agent
# Last Modified : 2026-11-29
# Revision History:
#   2026-11-29 - Check the OpenAI capabilities array
#   2026-11-29 - Check the OpenAI interface category
#   2026-11-29 - Check Claude skill declarations and Copilot folder depth
#   2026-11-29 - Initial version
# ---------------------------------------------------------------------------
<#
.SYNOPSIS
    Test preview and content-based release checks with temporary archives.
.CONTEXT
    Agent-Toolkit - cross-app plugin packaging.
.AUTHOR
    Greg Tate & coding agent
#>
#requires -Version 7.0
[CmdletBinding()]
param()

# Locate the maintained inputs and isolate all generated test files.
$SkillsRoot = Split-Path -Parent $PSScriptRoot
$Packager = Join-Path $SkillsRoot 'New-SkillArchive.ps1'
$Config = Join-Path $SkillsRoot 'bundles/agent-toolkit/agent-toolkit.json'
$TestRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('skill-archive-test-' + [guid]::NewGuid().ToString('N'))

$Main = {
    . $Helpers
    Invoke-ArchiveRegression
}

$Helpers = {
    function Invoke-ArchiveRegression {
        # Verify missing baseline handling, reproducibility, and changed-content protection.
        [System.IO.Directory]::CreateDirectory($TestRoot) | Out-Null
        $Arguments = @{ ConfigPath = $Config; OutputDirectory = $TestRoot; EnforceRelease = $true }
        try { & $Packager @Arguments; throw 'Expected a missing baseline error.' }
        catch { if ($_.Exception.Message -notmatch 'baseline unavailable') { throw } }
        & $Packager @Arguments -AllowMissingBaseline | Out-Null
        & $Packager @Arguments | Out-Null
        $ArchivePath = Join-Path $TestRoot 'agent-toolkit.plugin.zip'

        # Check host paths against the actual packaged skill files and depth limit.
        $ReadArchive = [System.IO.Compression.ZipFile]::OpenRead($ArchivePath)
        try {
            # Confirm the OpenAI compatibility manifest supplies a nonempty category.
            $OpenAIReader = [System.IO.StreamReader]::new($ReadArchive.GetEntry('.codex-plugin/plugin.json').Open())
            try { $OpenAI = $OpenAIReader.ReadToEnd() | ConvertFrom-Json } finally { $OpenAIReader.Dispose() }
            if ($OpenAI.interface.category -ne 'Productivity') { throw 'OpenAI interface category is missing or incorrect.' }
            if ($OpenAI.interface.capabilities -isnot [array] -or $OpenAI.interface.capabilities.Count -ne 0) { throw 'OpenAI capabilities must be an empty array.' }
            $Reader = [System.IO.StreamReader]::new($ReadArchive.GetEntry('.claude-plugin/plugin.json').Open())
            try { $Claude = $Reader.ReadToEnd() | ConvertFrom-Json } finally { $Reader.Dispose() }
            $Definition = Get-Content -LiteralPath $Config -Raw -Encoding utf8 | ConvertFrom-Json
            $ExpectedSkills = @($Definition.skills | ForEach-Object { './skills/agent-toolkit/' + ($_ -split '/')[-1] })
            if (@(Compare-Object $ExpectedSkills $Claude.skills).Count) { throw 'Claude skill paths differ from the configured selection.' }
            foreach ($SkillPath in $Claude.skills) {
                if (-not $ReadArchive.GetEntry($SkillPath.Substring(2) + '/SKILL.md')) { throw "Missing Claude skill: $SkillPath" }
            }
            $Prefix = 'skills/agent-toolkit/'
            foreach ($Entry in $ReadArchive.Entries | Where-Object { $_.FullName.StartsWith($Prefix) }) {
                if (@($Entry.FullName.Substring($Prefix.Length) -split '/').Count -gt 4) { throw "Copilot skill folder exceeds depth 3: $($Entry.FullName)" }
            }
        }
        finally { $ReadArchive.Dispose() }
        $Archive = [System.IO.Compression.ZipFile]::Open($ArchivePath, [System.IO.Compression.ZipArchiveMode]::Update)
        try {
            $Archive.GetEntry('color.png').Delete()
            $Stream = $Archive.CreateEntry('color.png').Open()
            try { $Stream.WriteByte(0) } finally { $Stream.Dispose() }
        } finally { $Archive.Dispose() }
        try { & $Packager @Arguments; throw 'Expected changed content to be rejected.' }
        catch { if ($_.Exception.Message -notmatch 'Archive content changed') { throw } }

        # Confirm preview reads and validates the Copilot template.
        $Definition = Get-Content -LiteralPath $Config -Raw -Encoding utf8 | ConvertFrom-Json
        $Definition.copilotManifest = 'bundles/agent-toolkit/agent-toolkit.json'
        $InvalidConfig = Join-Path $TestRoot 'invalid.json'
        $Definition | ConvertTo-Json -Depth 10 | Set-Content -LiteralPath $InvalidConfig -Encoding utf8
        try { & $Packager -ConfigPath $InvalidConfig -WhatIf; throw 'Expected invalid Copilot template to be rejected.' }
        catch { if ($_.Exception.Message -notmatch 'Copilot manifest requires') { throw } }
        Write-Output 'Archive release and preview regression checks passed.'
    }
}

# Remove only the isolated temporary directory created by this invocation.
try {
    Push-Location -LiteralPath $SkillsRoot
    & $Main
}
finally {
    Pop-Location
    if ([System.IO.Directory]::Exists($TestRoot)) { [System.IO.Directory]::Delete($TestRoot, $true) }
}
