# ---------------------------------------------------------------------------
# Description   : Create ChatGPT plugin or skill archives from selected skills
# Context       : Agent-Toolkit - configurable, portable skill distribution
# Author        : Greg Tate & coding agent
# Last Modified : 2026-12-05
# Revision History:
#   2026-12-05 - Include bundle version in generated archive filenames
#   2026-11-30 - Allow explicit missing-license exceptions for selected skills
#   2026-11-30 - Remove cross-host parent skills and use root provenance
#   2026-11-29 - Expose peer skills and normalize Copilot frontmatter
#   2026-11-29 - Include the required OpenAI capabilities array
#   2026-11-29 - Set an explicit OpenAI interface category
#   2026-11-29 - Declare embedded skills for Claude discovery
#   2026-11-29 - Guard Agent Toolkit releases against changed archive contents
#   2026-11-29 - Validate Copilot manifest inputs during preview
#   2026-11-29 - Include required OpenAI interface metadata
#   2026-11-29 - Combine host manifests in one cross-app plugin archive
#   2026-11-29 - Add a Copilot archive layout without a root plugin manifest
#   2026-11-29 - Support optional Copilot manifest and icon assets
#   2026-11-29 - Package license and Cursor rule files with supported extensions
#   2026-11-29 - Limit embedded folder depth for plugin import
#   2026-11-27 - Locate bundle definitions and icons in bundle directories
#   2026-11-27 - Support an optional bundle routing skill
#   2026-11-25 - Rename packager to New-SkillArchive.ps1
#   2026-11-25 - Default to the consolidated Agent Toolkit bundle
#   2026-11-25 - Allow a display name without plugin icons
#   2026-11-25 - Support a separate plugin display name
#   2026-11-25 - Support a separate composer icon
#   2026-11-25 - Include the bundle changelog in the generated skill
#   2026-11-25 - Include optional plugin icon from bundle configuration
#   2026-11-24 - Add ChatGPT plugin ZIP output
#   2026-11-24 - Initial manifest-driven unified skill packaging
# ---------------------------------------------------------------------------
<#
.SYNOPSIS
    Create ChatGPT plugin or skill archives from selected skills.

.DESCRIPTION
    Reads a JSON bundle definition, validates selected skill directories, and
    embeds their complete contents in skill folders. Standalone archives include
    a generated SKILL.md that routes requests to the guidance. Preserves license
    files and records source Git revisions and file hashes in bundle-manifest.json.
    Creates a plugin ZIP under skills/_bundles by default. Use -Format Skill
    for the previous standalone .skill archive.
    Requires PowerShell 7. Supports -WhatIf without creating output or staging.

.PARAMETER ConfigPath
    JSON bundle definition. Relative paths resolve from the caller's directory.
    Skill paths inside the JSON always resolve from this script's skills directory.

.PARAMETER OutputDirectory
    Destination directory. Relative paths resolve from the caller's directory.

.PARAMETER Layout
    For Skill format, Root places SKILL.md at the archive root; Folder encloses
    the contents in a named directory. Plugin format always uses its root layout.

.PARAMETER Format
    Plugin (default) creates a plugin ZIP. A bundle with Copilot metadata uses
    nested OpenAI and Claude manifests and a root Copilot manifest. Skill creates
    a standalone .skill archive with the selected Layout. Copilot retains the
    earlier Copilot-only test layout.

.EXAMPLE
    ./skills/New-SkillArchive.ps1 -WhatIf

.EXAMPLE
    ./skills/New-SkillArchive.ps1 -ConfigPath ./skills/bundles/agent-toolkit/agent-toolkit.json

.CONTEXT
    Agent-Toolkit - manual ChatGPT skill import from maintained source folders.

.AUTHOR
    Greg Tate & coding agent
#>
#requires -Version 7.0

[CmdletBinding(SupportsShouldProcess, ConfirmImpact = 'Medium')]
param(
    [string]$ConfigPath = (Join-Path $PSScriptRoot 'bundles/agent-toolkit/agent-toolkit.json'),
    [string]$OutputDirectory = (Join-Path $PSScriptRoot '_bundles'),
    [ValidateSet('Plugin', 'Copilot', 'Skill')]
    [string]$Format = 'Plugin',
    [ValidateSet('Root', 'Folder')]
    [string]$Layout = 'Root',
    [switch]$EnforceRelease,
    [switch]$AllowMissingBaseline
)

# Resolve caller-relative arguments before the execution wrapper changes location.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ConfigPath = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ConfigPath)
$OutputDirectory = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)

#region MAIN
# Coordinate validation, planning, packaging, and structured results.
$Main = {
    . $Helpers

    # Build the entire file plan before permitting any output changes.
    $Definition = Get-BundleDefinition -Path $ConfigPath
    $Plan = New-BundlePlan -Definition $Definition
    if ($Definition.Contains('routingSkill') -and $Definition.routingSkill -cnotin @($Plan.Name)) {
        throw "Bundle routingSkill '$($Definition.routingSkill)' must name a selected skill."
    }
    # Check peer paths and Copilot compatibility during preview as well as packaging.
    if ($Format -in @('Plugin', 'Copilot') -and $Definition.name -in @($Plan.Name)) {
        throw 'The bundle name must differ from every selected skill name in a plugin.'
    }
    if ($Definition.Contains('copilotManifest') -and $Format -in @('Plugin', 'Copilot')) {
        foreach ($Skill in $Plan) {
            $SkillText = [System.IO.File]::ReadAllText((Join-Path $PSScriptRoot ($Skill.Path + '/SKILL.md')))
            $null = ConvertTo-CopilotFrontmatter -Text $SkillText -SkillName $Skill.Name
            if ($SkillText -match '(?m)^disable-model-invocation:\s*true\s*$') {
                Write-Warning "Skill '$($Skill.Name)' uses disable-model-invocation; the cross-host package replaces host enforcement with an instruction."
            }
        }
    }
    New-SkillArchive -Definition $Definition -Plan $Plan
}
#endregion

#region HELPERS
# Keep source validation and archive construction separate from orchestration.
$Helpers = {
    function Get-BundleDefinition {
        # Read a deliberately small JSON configuration with explicit skill selections.
        param([string]$Path)

        # Reject misspelled keys so an intended option cannot be silently ignored.
        $Definition = Get-Content -LiteralPath $Path -Raw -Encoding utf8 |
            ConvertFrom-Json -AsHashtable
        if ($Definition -isnot [System.Collections.IDictionary]) {
            throw 'Bundle configuration must be a JSON object.'
        }
        foreach ($Key in $Definition.Keys) {
            if ($Key -notin @('name', 'displayName', 'description', 'shortDescription', 'version', 'skills', 'licenseExceptions', 'icon', 'composerIcon', 'routingSkill', 'copilotManifest', 'copilotColorIcon', 'copilotOutlineIcon')) {
                throw "Unknown bundle configuration field '$Key'."
            }
        }

        # Require portable identity and a useful trigger description for the root skill.
        if ($Definition.name -isnot [string] -or $Definition.name -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*$' -or
            $Definition.name.Length -gt 64) {
            throw 'Bundle name must be at most 64 lowercase letters, digits, and single hyphens.'
        }
        if ($Definition.description -isnot [string] -or [string]::IsNullOrWhiteSpace($Definition.description) -or
            $Definition.description.Length -gt 1024) {
            throw 'Bundle description must contain 1 to 1024 characters.'
        }
        if ($Definition.Contains('displayName') -and
            ($Definition.displayName -isnot [string] -or [string]::IsNullOrWhiteSpace($Definition.displayName) -or
                $Definition.displayName.Length -gt 64)) {
            throw 'Bundle displayName must contain 1 to 64 characters.'
        }
        if ($Definition.Contains('shortDescription') -and
            ($Definition.shortDescription -isnot [string] -or [string]::IsNullOrWhiteSpace($Definition.shortDescription) -or
                $Definition.shortDescription.Length -gt 240 -or $Definition.shortDescription -match '[\r\n]')) {
            throw 'Bundle shortDescription must contain 1 to 240 characters on one line.'
        }
        if ($Definition.version -isnot [string] -or $Definition.version -notmatch '^\d+\.\d+\.\d+$') {
            throw 'Bundle version must use major.minor.patch format.'
        }
        if ($Definition.skills -isnot [array] -or $Definition.skills.Count -eq 0) {
            throw 'Bundle skills must be a nonempty JSON array of directory paths.'
        }
        if ($Definition.Contains('licenseExceptions')) {
            if ($Definition.licenseExceptions -isnot [array]) {
                throw 'Bundle licenseExceptions must be an array of selected community skill paths.'
            }
            foreach ($Exception in $Definition.licenseExceptions) {
                if ($Exception -isnot [string] -or $Exception -cnotmatch '^community/' -or
                    $Exception -cnotin $Definition.skills) {
                    throw 'Each license exception must exactly match a selected community skill path.'
                }
            }
        }
        if ($Definition.Contains('routingSkill') -and
            ($Definition.routingSkill -isnot [string] -or $Definition.routingSkill -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*$' -or
                $Definition.routingSkill.Length -gt 64)) {
            throw 'Bundle routingSkill must be a lowercase skill name of at most 64 characters.'
        }
        foreach ($IconKey in @('icon', 'composerIcon', 'copilotColorIcon', 'copilotOutlineIcon')) {
            if (-not $Definition.Contains($IconKey)) { continue }
            if ($Definition[$IconKey] -isnot [string] -or $Definition[$IconKey] -notmatch '^bundles[/\\][a-zA-Z0-9][a-zA-Z0-9_-]*[/\\][a-zA-Z0-9][a-zA-Z0-9._-]*\.png$') {
                throw "Bundle $IconKey must be a PNG file in a bundle directory under bundles/."
            }
            $Icon = Get-Item -LiteralPath (Join-Path $PSScriptRoot $Definition[$IconKey])
            if ($Icon.PSIsContainer -or ($Icon.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -or
                ($Icon.Directory.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
                throw "Bundle $IconKey must be a physical PNG file."
            }
        }
        # Require the complete Copilot asset set and restrict it to physical bundle files.
        $CopilotKeys = @('copilotManifest', 'copilotColorIcon', 'copilotOutlineIcon')
        $CopilotCount = @($CopilotKeys | Where-Object { $Definition.Contains($_) }).Count
        if ($CopilotCount -ne 0 -and $CopilotCount -ne $CopilotKeys.Count) {
            throw 'Copilot packaging requires copilotManifest, copilotColorIcon, and copilotOutlineIcon.'
        }
        if ($CopilotCount) {
            if (-not $Definition.Contains('shortDescription') -and
                ($Definition.description.Length -gt 240 -or $Definition.description -match '[\r\n]')) {
                throw 'A single-line shortDescription of at most 240 characters is required for this bundle.'
            }
            if ($Definition.copilotManifest -isnot [string] -or $Definition.copilotManifest -notmatch '^bundles[/\\][a-zA-Z0-9][a-zA-Z0-9_-]*[/\\][a-zA-Z0-9][a-zA-Z0-9._-]*\.json$') {
                throw 'copilotManifest must be a JSON file in a bundle directory under bundles/.'
            }
            $CopilotFile = Get-Item -LiteralPath (Join-Path $PSScriptRoot $Definition.copilotManifest)
            if ($CopilotFile.PSIsContainer -or ($CopilotFile.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -or
                ($CopilotFile.Directory.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) {
                throw 'copilotManifest must be a physical JSON file.'
            }
            # Validate the template before WhatIf returns so preview catches invalid inputs.
            try {
                $CopilotTemplate = Get-Content -LiteralPath $CopilotFile.FullName -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
            }
            catch {
                throw "Copilot manifest is not valid JSON: $($_.Exception.Message)"
            }
            if ($CopilotTemplate -isnot [System.Collections.IDictionary]) { throw 'Copilot manifest must be a JSON object.' }
            foreach ($Field in @('$schema', 'manifestVersion', 'id', 'accentColor')) {
                if ($CopilotTemplate[$Field] -isnot [string] -or [string]::IsNullOrWhiteSpace($CopilotTemplate[$Field])) {
                    throw "Copilot manifest requires a nonempty $Field."
                }
            }
            if ($CopilotTemplate.id -notmatch '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$') {
                throw 'Copilot manifest id must be a GUID.'
            }
            foreach ($Group in @('developer', 'name', 'description')) {
                if ($CopilotTemplate[$Group] -isnot [System.Collections.IDictionary]) { throw "Copilot manifest $Group must be an object." }
                $Fields = switch ($Group) { 'developer' { @('name', 'websiteUrl', 'privacyUrl', 'termsOfUseUrl') } default { @('short', 'full') } }
                foreach ($Field in $Fields) {
                    if ($CopilotTemplate[$Group][$Field] -isnot [string] -or [string]::IsNullOrWhiteSpace($CopilotTemplate[$Group][$Field])) {
                        throw "Copilot manifest $Group.$Field must be a nonempty string."
                    }
                }
            }
            # Enforce the Microsoft app manifest's documented text limits.
            foreach ($Limit in @(
                    @{ Group = 'name'; Field = 'short'; Maximum = 30 },
                    @{ Group = 'name'; Field = 'full'; Maximum = 100 },
                    @{ Group = 'description'; Field = 'short'; Maximum = 80 },
                    @{ Group = 'description'; Field = 'full'; Maximum = 4000 }
                )) {
                if ($CopilotTemplate[$Limit.Group][$Limit.Field].Length -gt $Limit.Maximum) {
                    throw "Copilot manifest $($Limit.Group).$($Limit.Field) exceeds $($Limit.Maximum) characters."
                }
            }
            # Check local app metadata and icon dimensions without resolving the configured URLs.
            if ($CopilotTemplate.accentColor -notmatch '^#[0-9a-fA-F]{6}$') { throw 'Copilot manifest accentColor must be a six-digit hex color.' }
            foreach ($Field in @('websiteUrl', 'privacyUrl', 'termsOfUseUrl')) {
                $Uri = $null
                if (-not [uri]::TryCreate($CopilotTemplate.developer[$Field], [System.UriKind]::Absolute, [ref]$Uri) -or $Uri.Scheme -ne 'https') {
                    throw "Copilot manifest developer.$Field must be an absolute HTTPS URL."
                }
            }
            foreach ($Asset in @(@{ Key = 'copilotColorIcon'; Size = 192 }, @{ Key = 'copilotOutlineIcon'; Size = 32 })) {
                $Bytes = [System.IO.File]::ReadAllBytes((Join-Path $PSScriptRoot $Definition[$Asset.Key]))
                if ($Bytes.Length -lt 24 -or [Convert]::ToHexString($Bytes[0..7]) -ne '89504E470D0A1A0A' -or
                    [System.Text.Encoding]::ASCII.GetString($Bytes, 12, 4) -ne 'IHDR') {
                    throw "Copilot $($Asset.Key) must be a PNG image."
                }
                $Width = [BitConverter]::ToUInt32([byte[]]@($Bytes[19], $Bytes[18], $Bytes[17], $Bytes[16]), 0)
                $Height = [BitConverter]::ToUInt32([byte[]]@($Bytes[23], $Bytes[22], $Bytes[21], $Bytes[20]), 0)
                if ($Width -ne $Asset.Size -or $Height -ne $Asset.Size) { throw "Copilot $($Asset.Key) must be $($Asset.Size) by $($Asset.Size) pixels." }
            }
        }
        return $Definition
    }

    function Resolve-SkillDirectory {
        # Restrict selections to real directories below personal or community.
        param([string]$RelativePath)

        # Prevent path traversal, wildcard selection, and Windows alternate data streams.
        if ($RelativePath -notmatch '^(personal|community)[/\\]' -or
            $RelativePath -match '(^|[/\\])\.\.?([/\\]|$)|[:*?\[\]]') {
            throw "Skill path '$RelativePath' must be an explicit path under personal/ or community/."
        }
        $FullPath = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot $RelativePath))
        $Directory = Get-Item -LiteralPath $FullPath
        if (-not $Directory.PSIsContainer) {
            throw "Skill path '$RelativePath' is not a directory."
        }

        # Reject linked ancestors rather than silently exporting files outside the source tree.
        $Current = $Directory
        while ($Current.FullName -ne $PSScriptRoot) {
            if ($Current.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                throw "Linked source '$($Current.FullName)' is unsupported. Select a physical skill directory."
            }
            $Current = $Current.Parent
        }
        if (-not (Test-Path -LiteralPath (Join-Path $FullPath 'SKILL.md') -PathType Leaf)) {
            throw "Skill '$RelativePath' is missing SKILL.md."
        }
        return $Directory
    }

    function ConvertFrom-SkillScalar {
        # Decode quoted metadata without carrying YAML escaping into generated prose.
        param([string]$Value)

        # Handle the single-quoted and JSON-compatible double-quoted forms used by sources.
        $Value = $Value.Trim()
        if ($Value.StartsWith("'")) {
            if ($Value.Length -lt 2 -or -not $Value.EndsWith("'")) {
                throw 'Unterminated single-quoted skill metadata.'
            }
            return $Value.Substring(1, $Value.Length - 2).Replace("''", "'")
        }
        if ($Value.StartsWith('"')) {
            return ConvertFrom-Json -InputObject $Value -NoEnumerate
        }
        return $Value
    }

    function Get-SkillMetadata {
        # Check frontmatter boundaries and the required portable skill identity fields.
        param([System.IO.DirectoryInfo]$Directory)

        # Read only supported scalar identity and scalar or block description forms.
        $Text = Get-Content -LiteralPath (Join-Path $Directory.FullName 'SKILL.md') -Raw -Encoding utf8
        $Frontmatter = [regex]::Match($Text, '\A---\r?\n(?<yaml>[\s\S]*?)\r?\n---(?:\r?\n|\z)')
        if (-not $Frontmatter.Success) {
            throw "Skill '$($Directory.Name)' needs YAML frontmatter delimited by --- lines."
        }
        $NameField = [regex]::Matches($Frontmatter.Groups['yaml'].Value, '(?m)^name:[ \t]*(?<value>[^\r\n]+)')
        $DescriptionField = [regex]::Matches($Frontmatter.Groups['yaml'].Value, '(?m)^description:[ \t]*(?<value>[^\r\n]*)')
        if ($NameField.Count -ne 1 -or $DescriptionField.Count -ne 1) {
            throw "Skill '$($Directory.Name)' needs exactly one name and description field."
        }
        $Name = ConvertFrom-SkillScalar -Value $NameField[0].Groups['value'].Value
        if ($Name -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*$' -or $Name.Length -gt 64 -or $Name -cne $Directory.Name) {
            throw "Skill name '$Name' must be a lowercase slug matching directory '$($Directory.Name)'."
        }
        $Description = $DescriptionField[0].Groups['value'].Value.Trim()
        if ($Description -match '^[>|][-+]?([1-9])?$') {
            $Block = [regex]::Match($Frontmatter.Groups['yaml'].Value, '(?m)^description:[^\r\n]*\r?\n(?<body>(?:[ \t]+[^\r\n]*(?:\r?\n|$))+)')
            $Description = ($Block.Groups['body'].Value -replace '\s+', ' ').Trim()
        }
        else {
            $Description = ConvertFrom-SkillScalar -Value $Description
        }
        if ([string]::IsNullOrWhiteSpace($Description) -or $Description -in @('null', '~', '[]', '{}') -or
            $Description.StartsWith('#') -or $Description.Length -gt 1024) {
            throw "Skill '$Name' needs a nonempty description of at most 1024 characters."
        }
        return [pscustomobject]@{ Name = $Name; Description = $Description }
    }

    function Get-SkillFile {
        # Enumerate portable content while pruning repository metadata and generated caches.
        param([System.IO.DirectoryInfo]$Directory, [string]$RelativePath = '')

        # Preserve hidden resources; exclude only known metadata and generated content.
        foreach ($Item in Get-ChildItem -LiteralPath $Directory.FullName -Force | Sort-Object Name) {
            if ($Item.Name -in @('.git', '.github', '__pycache__', '.pytest_cache', '.mypy_cache',
                    '.ruff_cache', '.venv', 'venv', 'node_modules', '.DS_Store', 'Thumbs.db', 'Desktop.ini') -or
                $Item.Extension -in @('.pyc', '.pyo')) {
                continue
            }
            if ($Item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                throw "Linked content '$($Item.FullName)' is unsupported. Materialize it before packaging."
            }
            $ChildPath = ($RelativePath + '/' + $Item.Name).TrimStart('/')
            if ($Item.PSIsContainer) {
                Get-SkillFile -Directory $Item -RelativePath $ChildPath
            }
            else {
                [pscustomobject]@{ Source = $Item.FullName; RelativePath = $ChildPath }
            }
        }
    }

    function Get-SourceProvenance {
        # Record the current checkout honestly, including local changes to the selected source.
        param([System.IO.DirectoryInfo]$Directory)

        # Git metadata is optional for personal directories but required for community checkouts.
        $Repository = & git -C $Directory.FullName rev-parse --show-toplevel 2>$null
        if ($LASTEXITCODE -ne 0) {
            return [ordered]@{ repository = $null; commit = $null; dirty = $null }
        }
        $Commit = & git -C $Directory.FullName rev-parse HEAD
        $Remote = & git -C $Directory.FullName config --get remote.origin.url
        $Dirty = @(& git -C $Directory.FullName status --porcelain -- .).Count -gt 0
        return [ordered]@{
            repository = ($Remote -join '')
            commit     = ($Commit -join '')
            dirty      = $Dirty
        }
    }

    function New-BundlePlan {
        # Validate every selection and collect source files before creating an archive.
        param([System.Collections.IDictionary]$Definition)

        # Track portable names so two repositories cannot silently overwrite the same skill.
        $Names = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
        foreach ($Selection in $Definition.skills) {
            if ($Selection -isnot [string] -or [string]::IsNullOrWhiteSpace($Selection)) {
                throw 'Each skills entry must be a nonempty directory path string.'
            }
            $Directory = Resolve-SkillDirectory -RelativePath $Selection
            $Metadata = Get-SkillMetadata -Directory $Directory
            if (-not $Names.Add($Metadata.Name)) {
                throw "Duplicate skill name '$($Metadata.Name)' in bundle selection."
            }
            $Files = @(Get-SkillFile -Directory $Directory)

            # Preserve ancestor licenses alongside each skill without altering its own files.
            $LicenseFiles = @()
            $Ancestor = $Directory.Parent
            $CommunityRoot = Join-Path $PSScriptRoot 'community'
            $PersonalRoot = Join-Path $PSScriptRoot 'personal'
            while ($Ancestor.FullName -notin @($PSScriptRoot, $CommunityRoot, $PersonalRoot)) {
                foreach ($License in Get-ChildItem -LiteralPath $Ancestor.FullName -File -Force |
                        Where-Object { $_.Name -match '^(LICENSE|LICENCE|COPYING|NOTICE)([.-].*)?$' }) {
                    if ($License.Attributes -band [System.IO.FileAttributes]::ReparsePoint) {
                        throw "Linked license '$($License.FullName)' is unsupported."
                    }
                    $LicenseFiles += [pscustomobject]@{
                        Source       = $License.FullName
                        RelativePath = "licenses/$($LicenseFiles.Count)-$($License.Name)"
                    }
                }
                $Ancestor = $Ancestor.Parent
            }
            $Provenance = Get-SourceProvenance -Directory $Directory
            if ($Selection -match '^community[/\\]' -and $Provenance.commit -eq $null) {
                throw "Community skill '$Selection' must be in a Git checkout for provenance."
            }
            if ($Selection -match '^community[/\\]' -and $LicenseFiles.Count -eq 0 -and
                -not ($Files.RelativePath -match '(^|/)(LICENSE|LICENCE|COPYING)([.-].*)?$')) {
                if (-not $Definition.Contains('licenseExceptions') -or $Selection -cnotin $Definition.licenseExceptions) {
                    throw "No license file found for '$Selection'. Review its licensing before packaging."
                }
                Write-Warning "No license file found for '$Selection'; the configured exception permits packaging but does not grant redistribution rights."
            }

            # Reject paths deeper than the importer permits before creating an archive.
            foreach ($File in @($Files) + @($LicenseFiles)) {
                if (@($File.RelativePath -split '/').Count -gt 3) {
                    throw "Skill '$($Metadata.Name)' contains '$($File.RelativePath)', which exceeds the maximum folder depth of 3 in the composed skill."
                }
                if ([string]::IsNullOrEmpty([System.IO.Path]::GetExtension($File.RelativePath)) -and
                    [System.IO.Path]::GetFileName($File.RelativePath) -notmatch '^(\d+-)?(LICENSE|LICENCE|COPYING|NOTICE)$') {
                    throw "Skill '$($Metadata.Name)' contains extensionless file '$($File.RelativePath)'; review its compatibility before packaging."
                }
            }
            [pscustomobject]@{
                Name             = $Metadata.Name
                Description      = $Metadata.Description
                Path             = $Selection.Replace('\', '/')
                Files            = $Files
                Licenses         = $LicenseFiles
                Provenance       = $Provenance
                LicenseException = ($Definition.Contains('licenseExceptions') -and $Selection -cin $Definition.licenseExceptions)
            }
        }
    }

    function New-BundleEntryPoint {
        # Generate a concise router that loads only guidance relevant to the user's request.
        param([System.Collections.IDictionary]$Definition, [object[]]$Plan, [bool]$PeerSkills)

        # Serialize the description as a quoted YAML-compatible JSON string.
        $Description = ConvertTo-Json -InputObject $Definition.description -Compress
        $Lines = @(
            '---', "name: $($Definition.name)", "description: $Description", '---', '',
            "# $($Definition.name)", '',
            'Use the following embedded guidance when it matches the request. Read the linked',
            'SKILL.md before applying it; load its supporting files only as needed.', '',
            '## Included guidance', ''
        )
        $LinkPrefix = if ($PeerSkills) { '../' } else { '' }
        if ($Definition.Contains('routingSkill')) {
            $Lines += "For requests covered by this bundle, first read and follow the [$($Definition.routingSkill) routing guidance]($LinkPrefix$($Definition.routingSkill)/SKILL.md).", ''
        }
        foreach ($Skill in $Plan) {
            $Lines += "- [$($Skill.Name)]($LinkPrefix$($Skill.Name)/SKILL.md): $($Skill.Description)"
        }
        $Lines += @(
            '', '## Applying the guidance', '',
            '- Select only the guidance needed for the current task; combine it when useful.',
            '- Resolve embedded relative references from the containing skill directory.',
            '- Follow the user''s request and applicable host instructions when guidance conflicts.',
            '- Use tools actually available in ChatGPT. If a required capability is unavailable,',
            '  explain the limitation instead of claiming the workflow ran.',
            '- Treat scripts as supporting resources; inspect them before running them.',
            '- Source revisions, licenses, and file hashes are recorded in bundle-manifest.json.'
        )
        # Include release history from the matching configuration when available.
        $ChangelogPath = [System.IO.Path]::ChangeExtension($ConfigPath, '.changelog.md')
        if (Test-Path -LiteralPath $ChangelogPath -PathType Leaf) {
            $Lines += '', (Get-Content -LiteralPath $ChangelogPath -Raw -Encoding utf8).TrimEnd()
        }
        return ($Lines -join "`n") + "`n"
    }

    function ConvertTo-CopilotFrontmatter {
        # Move supported extra scalar fields into metadata without changing source files.
        param([string]$Text, [string]$SkillName)
        $Match = [regex]::Match($Text, '\A---\r?\n(?<yaml>[\s\S]*?)\r?\n---(?=\r?\n|\z)')
        if (-not $Match.Success) { throw "Skill '$SkillName' has invalid frontmatter." }
        $Yaml = $Match.Groups['yaml'].Value
        $Extra = [ordered]@{}
        foreach ($Field in [regex]::Matches($Yaml, '(?m)^(?<key>[a-zA-Z_][a-zA-Z0-9_-]*):(?<value>[^\r\n]*)')) {
            $Key = $Field.Groups['key'].Value
            if ($Key -in @('name', 'description', 'license', 'metadata', 'compatibility')) { continue }
            if ($Key -notin @('version', 'last_updated', 'tags', 'disable-model-invocation') -or $Extra.Contains($Key)) {
                throw "Skill '$SkillName' has unsupported Copilot frontmatter field '$Key'."
            }
            $Value = $Field.Groups['value'].Value.Trim()
            if (-not $Value -or $Value -match '^[>|]') { throw "Skill '$SkillName' has an unsupported value for '$Key'." }
            if ($Value.StartsWith('"') -and $Value.EndsWith('"')) { $Value = ConvertFrom-Json -InputObject $Value }
            elseif ($Value.StartsWith("'") -and $Value.EndsWith("'")) { $Value = $Value.Substring(1, $Value.Length - 2).Replace("''", "'") }
            $Extra[$Key] = $Value
        }
        if (-not $Extra.Count) { return $Text }
        if ($Yaml -match '(?m)^metadata:') { throw "Skill '$SkillName' has extra fields and existing metadata; normalize its frontmatter before packaging." }
        foreach ($Key in $Extra.Keys) { $Yaml = [regex]::Replace($Yaml, "(?m)^$([regex]::Escape($Key)):[^\r\n]*(?:\r?\n|$)", '') }
        $Yaml = $Yaml.TrimEnd("`r", "`n") + "`nmetadata:"
        foreach ($Key in $Extra.Keys) { $Yaml += "`n  ${Key}: " + (ConvertTo-Json -InputObject $Extra[$Key] -Compress) }
        $Result = $Text.Substring(0, $Match.Groups['yaml'].Index) + $Yaml + $Text.Substring($Match.Groups['yaml'].Index + $Match.Groups['yaml'].Length)
        if ($Extra.Contains('disable-model-invocation')) {
            if ($Extra['disable-model-invocation'] -cne 'true') { throw "Skill '$SkillName' has an unsupported disable-model-invocation value." }
            $Closing = [regex]::new('(?m)^---\r?\n(?=\r?\n)')
            if (-not $Closing.IsMatch($Result)) { throw "Skill '$SkillName' needs a blank line after its frontmatter." }
            $Result = $Closing.Replace($Result, "---`n`nUse this skill only when the user explicitly requests it.`n", 1)
        }
        return $Result
    }

    function Add-ArchiveText {
        # Write generated UTF-8 text directly to a ZIP entry without a staging tree.
        param([System.IO.Compression.ZipArchive]$Archive, [string]$Name, [string]$Text)

        # Dispose the writer even when a write fails.
        $Entry = $Archive.CreateEntry($Name)
        $Writer = [System.IO.StreamWriter]::new($Entry.Open(), [System.Text.UTF8Encoding]::new($false))
        try {
            $Writer.Write($Text)
        }
        finally {
            $Writer.Dispose()
        }
    }

    function ConvertTo-CanonicalValue {
        # Preserve array order while sorting object keys for stable manifest comparison.
        param($Value)
        if ($Value -is [System.Collections.IDictionary]) {
            $Result = [ordered]@{}
            foreach ($Key in @($Value.Keys | Sort-Object -CaseSensitive)) { $Result[$Key] = ConvertTo-CanonicalValue -Value $Value[$Key] }
            return $Result
        }
        if ($Value -is [array]) {
            $Result = @($Value | ForEach-Object { ConvertTo-CanonicalValue -Value $_ })
            return ,$Result
        }
        return $Value
    }

    function Confirm-ArchiveRelease {
        # Compare proposed content with the previous local release before replacement.
        param([string]$CandidatePath, [string]$BaselinePath, [System.Collections.IDictionary]$Definition)
        $Baseline = $null
        $BaselineReady = $false
        try {
            $Baseline = [System.IO.Compression.ZipFile]::OpenRead($BaselinePath)
            $PreviousEntry = $Baseline.GetEntry("skills/$($Definition.name)/bundle-manifest.json")
            if ($null -eq $PreviousEntry) { $PreviousEntry = $Baseline.GetEntry('bundle-manifest.json') }
            if ($null -eq $PreviousEntry) { throw 'Bundle manifest is missing.' }
            $Reader = [System.IO.StreamReader]::new($PreviousEntry.Open())
            try { $Previous = $Reader.ReadToEnd() | ConvertFrom-Json -AsHashtable } finally { $Reader.Dispose() }
            if ($Previous.version -notmatch '^\d+\.\d+\.\d+$') { throw 'Bundle version is missing or invalid.' }
            $BaselineReady = $true
            $Candidate = [System.IO.Compression.ZipFile]::OpenRead($CandidatePath)
            try {
                # Ignore ZIP timestamps and the manifest generation time, but compare all packaged bytes.
                $OldEntries = @{}; $NewEntries = @{}
                foreach ($Pair in @(@{ Zip = $Baseline; Index = $OldEntries }, @{ Zip = $Candidate; Index = $NewEntries })) {
                    foreach ($Entry in $Pair.Zip.Entries) {
                        if ($Pair.Index.ContainsKey($Entry.FullName)) { throw "Duplicate archive entry: $($Entry.FullName)" }
                        $Stream = $Entry.Open()
                        try {
                            $Buffer = [System.IO.MemoryStream]::new()
                            try { $Stream.CopyTo($Buffer); $Bytes = $Buffer.ToArray() } finally { $Buffer.Dispose() }
                        } finally { $Stream.Dispose() }
                        if ($Entry.FullName -in @('manifest.json', 'plugin.json', '.codex-plugin/plugin.json', '.claude-plugin/plugin.json', 'bundle-manifest.json', "skills/$($Definition.name)/bundle-manifest.json")) {
                            $Content = [System.Text.Encoding]::UTF8.GetString($Bytes) | ConvertFrom-Json -AsHashtable
                            if ($Entry.FullName -in @('bundle-manifest.json', "skills/$($Definition.name)/bundle-manifest.json")) { $Content.generatedUtc = '' }
                            $Canonical = ConvertTo-CanonicalValue -Value $Content
                            $Bytes = [System.Text.Encoding]::UTF8.GetBytes((ConvertTo-Json -InputObject $Canonical -Depth 100 -Compress))
                        }
                        $Pair.Index[$Entry.FullName] = [Convert]::ToHexString([System.Security.Cryptography.SHA256]::HashData($Bytes))
                    }
                }
                $Changed = $OldEntries.Count -ne $NewEntries.Count
                foreach ($Name in $NewEntries.Keys) {
                    if (-not $OldEntries.ContainsKey($Name) -or $OldEntries[$Name] -cne $NewEntries[$Name]) { $Changed = $true }
                }
            } finally { $Candidate.Dispose() }
        }
        catch {
            if ($BaselineReady) { throw }
            if (-not $AllowMissingBaseline) { throw "Release baseline unavailable or unreadable. Review the release and use -AllowMissingBaseline to acknowledge: $($_.Exception.Message)" }
            Write-Warning "Release comparison incomplete; missing or unreadable baseline acknowledged: $($_.Exception.Message)"
            return
        }
        finally { if ($null -ne $Baseline) { $Baseline.Dispose() } }

        # Require a new version and matching release notes for any meaningful change.
        if ($Changed) {
            if ([version]$Definition.version -le [version]$Previous.version) { throw "Archive content changed. Set a version greater than $($Previous.version)." }
            $ChangelogPath = [System.IO.Path]::ChangeExtension($ConfigPath, '.changelog.md')
            if (-not (Test-Path -LiteralPath $ChangelogPath -PathType Leaf)) { throw 'Archive content changed. A matching changelog is required.' }
            $Changelog = Get-Content -LiteralPath $ChangelogPath -Raw -Encoding utf8
            if ($Changelog -notmatch ('(?m)^##\s+' + [regex]::Escape($Definition.version) + '(?:\s|$)')) { throw "Archive content changed. Add a changelog section for version $($Definition.version)." }
        }
    }

    function Get-BundleBaselinePath {
        # Compare against the highest-version archive, preferring the current target when it exists.
        param([string]$Name, [string]$Extension, [string]$TargetPath)

        if (Test-Path -LiteralPath $TargetPath -PathType Leaf) { return $TargetPath }

        $VersionPattern = '^' + [regex]::Escape($Name) + '-(?<Version>\d+\.\d+\.\d+)' + [regex]::Escape($Extension) + '$'
        $Archives = @(Get-ChildItem -LiteralPath $OutputDirectory -File -ErrorAction SilentlyContinue | Where-Object {
            $_.Name -match $VersionPattern
        } | Sort-Object { [version]([regex]::Match($_.Name, $VersionPattern).Groups['Version'].Value) } -Descending)
        if ($Archives.Count) { return $Archives[0].FullName }

        # Continue supporting bundles built before versioned archive names were introduced.
        $LegacyPath = Join-Path $OutputDirectory ($Name + $Extension)
        if (Test-Path -LiteralPath $LegacyPath -PathType Leaf) { return $LegacyPath }
        return $null
    }

    function New-SkillArchive {
        # Construct and verify a temporary ZIP before writing the versioned bundle.
        param([System.Collections.IDictionary]$Definition, [object[]]$Plan)

        # Keep generated output away from sources, including when a custom destination is used.
        foreach ($SourceRoot in @('personal', 'community')) {
            $ProtectedRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot $SourceRoot))
            if ($OutputDirectory -eq $ProtectedRoot -or
                $OutputDirectory.StartsWith($ProtectedRoot + [System.IO.Path]::DirectorySeparatorChar,
                    [System.StringComparison]::OrdinalIgnoreCase)) {
                throw 'OutputDirectory must be outside personal/ and community/.'
            }
        }
        if ($Format -in @('Plugin', 'Copilot') -and $Layout -ne 'Root') {
            throw 'Plugin and Copilot formats require the Root layout.'
        }
        if ($Format -eq 'Copilot' -and -not $Definition.Contains('copilotManifest')) {
            throw 'Copilot format requires the Copilot manifest and icon configuration.'
        }
        $Extension = switch ($Format) { 'Plugin' { '.plugin.zip' } 'Copilot' { '-copilot.plugin.zip' } default { '.skill' } }
        $BundlePath = Join-Path $OutputDirectory ($Definition.name + '-' + $Definition.version + $Extension)
        if (-not $PSCmdlet.ShouldProcess($BundlePath, "Package $(@($Plan).Count) selected skills")) {
            return [pscustomobject]@{ Bundle = $BundlePath; Status = 'Skipped'; SkillCount = @($Plan).Count }
        }

        # Use a unique temporary file in the destination so validation precedes replacement.
        [System.IO.Directory]::CreateDirectory($OutputDirectory) | Out-Null
        $TemporaryPath = Join-Path $OutputDirectory ('.package-' + [guid]::NewGuid().ToString('N') + '.tmp')
        $Prefix = ''
        if ($Format -in @('Plugin', 'Copilot')) {
            $Prefix = 'skills/' + $Definition.name + '/'
        }
        elseif ($Layout -eq 'Folder') {
            $Prefix = $Definition.name + '/'
        }
        $Inventory = [System.Collections.Generic.List[object]]::new()
        $Expected = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)
        $PeerPlugin = $Definition.Contains('copilotManifest') -and $Format -in @('Plugin', 'Copilot')
        try {
            $Archive = [System.IO.Compression.ZipFile]::Open($TemporaryPath, 'Create')
            try {
                # Identify the plugin and expose the composed skill to the plugin host.
                if ($Format -in @('Plugin', 'Copilot')) {
                    $PluginManifest = [ordered]@{
                        '$schema'   = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
                        name        = $Definition.name
                        version     = $Definition.version
                        description = $Definition.description
                    }
                    $Interface = @{}
                    foreach ($IconKey in @('icon', 'composerIcon')) {
                        if (-not $Definition.Contains($IconKey)) { continue }
                        $IconPath = Join-Path $PSScriptRoot $Definition[$IconKey]
                        $IconBytes = [System.IO.File]::ReadAllBytes($IconPath)
                        $AssetPath = if ($IconKey -eq 'icon') { 'assets/icon.png' } else { 'assets/composer-icon.png' }
                        $IconStream = $Archive.CreateEntry($AssetPath).Open()
                        try {
                            $IconStream.Write($IconBytes, 0, $IconBytes.Length)
                        }
                        finally {
                            $IconStream.Dispose()
                        }
                        $Expected.Add($AssetPath) | Out-Null
                        if ($IconKey -eq 'icon') { $Interface.logo = './assets/icon.png' }
                        else { $Interface.composerIcon = './assets/composer-icon.png' }
                    }
                    if ($Interface.ContainsKey('logo') -and -not $Interface.ContainsKey('composerIcon')) {
                        $Interface.composerIcon = $Interface.logo
                    }
                    if ($Interface.Count -gt 0) {
                        $PluginManifest.extensions = @{ 'com.openai' = @{ interface = $Interface } }
                    }
                    if ($Definition.Contains('displayName')) {
                        if (-not $PluginManifest.Contains('extensions')) {
                            $PluginManifest.extensions = @{ 'com.openai' = @{ interface = @{} } }
                        }
                        $PluginManifest.extensions['com.openai'].interface.displayName = $Definition.displayName
                    }
                    if ($Definition.Contains('copilotManifest')) {
                        # Give each host its own manifest while avoiding a root plugin manifest.
                        $Interface.displayName = if ($Definition.Contains('displayName')) { $Definition.displayName } else { $Definition.name }
                        $Interface.shortDescription = if ($Definition.Contains('shortDescription')) { $Definition.shortDescription } else { $Definition.description }
                        $Interface.longDescription = $Definition.description
                        $Interface.developerName = 'Greg Tate'
                        $Interface.category = 'Productivity'
                        $Interface.capabilities = @()
                        $OpenAIManifest = [ordered]@{
                            name        = $Definition.name
                            version     = $Definition.version
                            description = $Definition.description
                            author      = @{ name = 'Greg Tate' }
                            skills      = './skills/'
                            interface   = $Interface
                        }
                        Add-ArchiveText -Archive $Archive -Name '.codex-plugin/plugin.json' -Text (($OpenAIManifest | ConvertTo-Json -Depth 6) + "`n")
                        $Expected.Add('.codex-plugin/plugin.json') | Out-Null
                        # Let Claude discover the peer skills in its default directory.
                        $ClaudeManifest = [ordered]@{
                            name        = $Definition.name
                            version     = $Definition.version
                            description = $Definition.description
                            author      = @{ name = 'Greg Tate' }
                        }
                        Add-ArchiveText -Archive $Archive -Name '.claude-plugin/plugin.json' -Text (($ClaudeManifest | ConvertTo-Json -Depth 4) + "`n")
                        $Expected.Add('.claude-plugin/plugin.json') | Out-Null
                    }
                    else {
                        Add-ArchiveText -Archive $Archive -Name 'plugin.json' -Text (($PluginManifest | ConvertTo-Json -Depth 4) + "`n")
                        $Expected.Add('plugin.json') | Out-Null
                    }

                    # Add the independent Copilot manifest and the icons it references.
                    if ($Definition.Contains('copilotManifest')) {
                        $Copilot = Get-Content -LiteralPath (Join-Path $PSScriptRoot $Definition.copilotManifest) -Raw -Encoding utf8 |
                            ConvertFrom-Json -AsHashtable
                        $Copilot.version = $Definition.version
                        $Copilot.agentSkills = @($Plan | ForEach-Object { @{ folder = "./skills/$($_.Name)" } })
                        $Copilot.icons = @{ color = 'color.png'; outline = 'outline.png' }
                        Add-ArchiveText -Archive $Archive -Name 'manifest.json' -Text (($Copilot | ConvertTo-Json -Depth 12) + "`n")
                        $Expected.Add('manifest.json') | Out-Null
                        foreach ($Asset in @(@{ key = 'copilotColorIcon'; name = 'color.png' }, @{ key = 'copilotOutlineIcon'; name = 'outline.png' })) {
                            $Bytes = [System.IO.File]::ReadAllBytes((Join-Path $PSScriptRoot $Definition[$Asset.key]))
                            $Stream = $Archive.CreateEntry($Asset.name).Open()
                            try { $Stream.Write($Bytes, 0, $Bytes.Length) } finally { $Stream.Dispose() }
                            $Expected.Add($Asset.name) | Out-Null
                        }
                    }
                }
                # Retain the composed entry point for standalone and legacy archives.
                if (-not $PeerPlugin) {
                    Add-ArchiveText -Archive $Archive -Name ($Prefix + 'SKILL.md') -Text (
                        New-BundleEntryPoint -Definition $Definition -Plan $Plan -PeerSkills ($Format -in @('Plugin', 'Copilot'))
                    )
                    $Expected.Add($Prefix + 'SKILL.md') | Out-Null
                }

                # Preserve skill files and hash the exact bytes archived, including normalized frontmatter.
                foreach ($Skill in $Plan) {
                    foreach ($File in @($Skill.Files) + @($Skill.Licenses)) {
                        $PackagedPath = $File.RelativePath
                        if ([string]::IsNullOrEmpty([System.IO.Path]::GetExtension($PackagedPath)) -or
                            [System.IO.Path]::GetExtension($PackagedPath) -eq '.mdc') {
                            $PackagedPath += '.source.txt'
                        }
                        $EntryName = if ($Format -in @('Plugin', 'Copilot')) { "skills/$($Skill.Name)/$PackagedPath" } else { $Prefix + "$($Skill.Name)/$PackagedPath" }
                        if (-not $Expected.Add($EntryName)) {
                            throw "Duplicate archive path '$EntryName'."
                        }
                        $Bytes = [System.IO.File]::ReadAllBytes($File.Source)
                        if ($Definition.Contains('copilotManifest') -and $Format -in @('Plugin', 'Copilot') -and $File.RelativePath -eq 'SKILL.md') {
                            $Text = [System.Text.Encoding]::UTF8.GetString($Bytes)
                            $Converted = ConvertTo-CopilotFrontmatter -Text $Text -SkillName $Skill.Name
                            if ($Converted -cne $Text) { $Bytes = [System.Text.UTF8Encoding]::new($false).GetBytes($Converted) }
                        }
                        $Stream = $Archive.CreateEntry($EntryName).Open()
                        try {
                            $Stream.Write($Bytes, 0, $Bytes.Length)
                        }
                        finally {
                            $Stream.Dispose()
                        }
                        $Hasher = [System.Security.Cryptography.SHA256]::Create()
                        try {
                            $Hash = [System.BitConverter]::ToString($Hasher.ComputeHash($Bytes)).Replace('-', '').ToLowerInvariant()
                        }
                        finally {
                            $Hasher.Dispose()
                        }
                        $InventoryPath = if ($PeerPlugin) { $EntryName } elseif ($Format -in @('Plugin', 'Copilot')) { '../' + $EntryName.Substring('skills/'.Length) } else { $EntryName.Substring($Prefix.Length) }
                        $Inventory.Add([ordered]@{ path = $InventoryPath; sha256 = $Hash })
                    }
                }

                # Keep provenance portable by recording source-relative paths rather than local absolute paths.
                $Manifest = [ordered]@{
                    name         = $Definition.name
                    version      = $Definition.version
                    generatedUtc = [datetime]::UtcNow.ToString('o')
                    skills       = @($Plan | Select-Object Name, Path, Provenance, LicenseException)
                    files        = $Inventory.ToArray()
                }
                $ManifestPath = if ($PeerPlugin) { 'bundle-manifest.json' } else { $Prefix + 'bundle-manifest.json' }
                Add-ArchiveText -Archive $Archive -Name $ManifestPath -Text (
                    ($Manifest | ConvertTo-Json -Depth 12) + "`n"
                )
                $Expected.Add($ManifestPath) | Out-Null
            }
            finally {
                $Archive.Dispose()
            }

            # Reopen the finished ZIP and verify every planned entry before publication.
            $Archive = [System.IO.Compression.ZipFile]::OpenRead($TemporaryPath)
            try {
                $Actual = @($Archive.Entries.FullName)
                if ($Actual.Count -ne $Expected.Count -or @($Actual | Where-Object { -not $Expected.Contains($_) }).Count) {
                    throw 'Archive entries do not match the validated file plan.'
                }
            }
            finally {
                $Archive.Dispose()
            }
            # Protect the Agent Toolkit release before replacing the prior archive.
            # Compare against its current or highest available local version.
            if ($EnforceRelease) {
                $BaselinePath = Get-BundleBaselinePath -Name $Definition.name -Extension $Extension -TargetPath $BundlePath
                if ($BaselinePath) {
                    Confirm-ArchiveRelease -CandidatePath $TemporaryPath -BaselinePath $BaselinePath -Definition $Definition
                }
                elseif (-not $AllowMissingBaseline) {
                    throw 'Release baseline unavailable. Review the release and use -AllowMissingBaseline to acknowledge.'
                }
                else {
                    Write-Warning 'Release comparison incomplete; no prior archive was found and the missing baseline was acknowledged.'
                }
            }
            [System.IO.File]::Move($TemporaryPath, $BundlePath, $true)
            [pscustomobject]@{
                Bundle     = $BundlePath
                Status     = 'Packaged'
                SkillCount = @($Plan).Count
                EntryCount = $Expected.Count
                SizeBytes  = (Get-Item -LiteralPath $BundlePath).Length
            }
        }
        finally {
            # Delete only this invocation's exact temporary file; never remove source directories.
            if ([System.IO.File]::Exists($TemporaryPath)) {
                [System.IO.File]::Delete($TemporaryPath)
            }
        }
    }
}
#endregion

# Restore the caller's location on both success and failure.
try {
    Push-Location -LiteralPath $PSScriptRoot
    & $Main
}
finally {
    Pop-Location
}
