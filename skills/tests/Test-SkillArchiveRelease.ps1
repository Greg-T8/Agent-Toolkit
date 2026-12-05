# ---------------------------------------------------------------------------
# Description   : Exercise cross-app archive preflight and release safeguards
# Context       : Agent-Toolkit - local plugin packaging regression checks
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-05
# Revision History:
#   2026-12-05 - Expect versioned plugin archive filenames
#   2026-11-30 - Check peer discovery and root provenance for both bundles
#   2026-11-29 - Check the Matt Pocock cross-app archive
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
        # Exercise release safeguards and both configured cross-app archives.
        # Verify missing baseline handling, reproducibility, and changed-content protection.
        [System.IO.Directory]::CreateDirectory($TestRoot) | Out-Null
        # Read the configured version to locate the generated archive.
        $Definition = Get-Content -LiteralPath $Config -Raw -Encoding utf8 | ConvertFrom-Json
        $Arguments = @{ ConfigPath = $Config; OutputDirectory = $TestRoot; EnforceRelease = $true }
        try { & $Packager @Arguments; throw 'Expected a missing baseline error.' }
        catch { if ($_.Exception.Message -notmatch 'baseline unavailable') { throw } }
        & $Packager @Arguments -AllowMissingBaseline | Out-Null
        & $Packager @Arguments | Out-Null
        $ArchivePath = Join-Path $TestRoot ("agent-toolkit-$($Definition.version).plugin.zip")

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
            $ExpectedSkills = @($Definition.skills | ForEach-Object { './skills/' + ($_ -split '/')[-1] })
            if ($Claude.PSObject.Properties.Name -contains 'skills') { throw 'Claude manifest must use default skill discovery.' }
            $Reader = [System.IO.StreamReader]::new($ReadArchive.GetEntry('manifest.json').Open())
            try { $Copilot = $Reader.ReadToEnd() | ConvertFrom-Json } finally { $Reader.Dispose() }
            if (@(Compare-Object $ExpectedSkills @($Copilot.agentSkills.folder)).Count) { throw 'Copilot skill paths differ from the configured selection.' }
            if (-not $ReadArchive.GetEntry('bundle-manifest.json') -or $ReadArchive.GetEntry('skills/agent-toolkit/SKILL.md')) { throw 'Invalid Agent Toolkit provenance or parent skill.' }
            foreach ($SkillPath in $ExpectedSkills) {
                if (-not $ReadArchive.GetEntry($SkillPath.Substring(2) + '/SKILL.md')) { throw "Missing Claude skill: $SkillPath" }
            }
            foreach ($SkillPath in $ExpectedSkills) {
                $Prefix = $SkillPath.Substring(2) + '/'
                foreach ($Entry in $ReadArchive.Entries | Where-Object { $_.FullName.StartsWith($Prefix) }) {
                    if (@($Entry.FullName.Substring($Prefix.Length) -split '/').Count -gt 3) { throw "Copilot skill folder exceeds depth 3: $($Entry.FullName)" }
                }
            }
        }
        finally { $ReadArchive.Dispose() }

        # Verify the Matt Pocock bundle exposes its selected skills to each host.
        $MattConfig = Join-Path $SkillsRoot 'bundles/matt-pocock/matt-pocock.json'
        & $Packager -ConfigPath $MattConfig -OutputDirectory $TestRoot | Out-Null
        $MattDefinition = Get-Content -LiteralPath $MattConfig -Raw -Encoding utf8 | ConvertFrom-Json
        $MattArchivePath = Join-Path $TestRoot ("matt-pocock-$($MattDefinition.version).plugin.zip")
        $MattArchive = [System.IO.Compression.ZipFile]::OpenRead($MattArchivePath)
        try {
            $HostManifests = @{}
            foreach ($Path in @('manifest.json', '.codex-plugin/plugin.json', '.claude-plugin/plugin.json')) {
                $Entry = $MattArchive.GetEntry($Path)
                if (-not $Entry) { throw "Missing Matt Pocock host manifest: $Path" }
                $Reader = [System.IO.StreamReader]::new($Entry.Open())
                try { $HostManifests[$Path] = $Reader.ReadToEnd() | ConvertFrom-Json } finally { $Reader.Dispose() }
                if ($HostManifests[$Path].version -ne $MattDefinition.version) { throw "Incorrect version in $Path" }
            }
            $OpenAI = $HostManifests['.codex-plugin/plugin.json']
            if ($OpenAI.interface.category -ne 'Productivity' -or $OpenAI.interface.capabilities -isnot [array] -or $OpenAI.interface.capabilities.Count -ne 0) { throw 'Invalid Matt Pocock OpenAI interface.' }
            if ($OpenAI.skills -ne './skills/') { throw 'Invalid Matt Pocock OpenAI skills path.' }
            $Copilot = $HostManifests['manifest.json']
            $ExpectedSkills = @($MattDefinition.skills | ForEach-Object { './skills/' + ($_ -split '/')[-1] })
            if (@(Compare-Object $ExpectedSkills @($Copilot.agentSkills.folder)).Count) { throw 'Invalid Matt Pocock Copilot skills paths.' }
            foreach ($Icon in @($Copilot.icons.color, $Copilot.icons.outline)) {
                if (-not $MattArchive.GetEntry($Icon)) { throw "Missing Copilot icon: $Icon" }
            }
            if ($HostManifests['.claude-plugin/plugin.json'].PSObject.Properties.Name -contains 'skills') { throw 'Matt Pocock Claude manifest must use default skill discovery.' }
            if (-not $MattArchive.GetEntry('bundle-manifest.json') -or $MattArchive.GetEntry('skills/matt-pocock/SKILL.md')) { throw 'Invalid Matt Pocock provenance or parent skill.' }
            foreach ($SkillPath in $ExpectedSkills) {
                if (-not $MattArchive.GetEntry($SkillPath.Substring(2) + '/SKILL.md')) { throw "Missing Claude skill: $SkillPath" }
            }
            foreach ($SkillPath in $ExpectedSkills) {
                $Prefix = $SkillPath.Substring(2) + '/'
                foreach ($Entry in $MattArchive.Entries | Where-Object { $_.FullName.StartsWith($Prefix) }) {
                    if (@($Entry.FullName.Substring($Prefix.Length) -split '/').Count -gt 3) { throw "Copilot skill folder exceeds depth 3: $($Entry.FullName)" }
                }
            }
            if ($MattArchive.GetEntry('plugin.json')) { throw 'Unexpected legacy root plugin manifest.' }
        }
        finally { $MattArchive.Dispose() }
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
