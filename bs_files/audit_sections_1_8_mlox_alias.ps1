$ErrorActionPreference = 'Stop'

$root = 'c:\Games\Steam\steamapps\common\Morrowind'
$modsRoot = 'c:\Games\Morrowind mods\Mods'
$modlistPath = Join-Path $root 'modlist_working.txt'
$mloxPath = Join-Path $root 'mlox_base.txt'
$outTxt = Join-Path $root 'bs_files\section1_8_mlox_alias_audit.txt'
$outJson = Join-Path $root 'bs_files\section1_8_mlox_alias_audit.json'

$modLines = Get-Content -LiteralPath $modlistPath
$mloxLines = Get-Content -LiteralPath $mloxPath

$mods = @()
$section = 0
foreach ($line in $modLines) {
    if ($line -match '^# === SECTION ([0-9]+):') {
        $section = [int]$Matches[1]
        continue
    }
    if ($line -match '^# === SECTION 9:') { break }

    if ($section -ge 1 -and $section -le 8 -and $line -match '^\+(.+)$') {
        $mods += [pscustomobject]@{
            Section = $section
            ModName = $Matches[1].Trim()
        }
    }
}

function Add-Alias([System.Collections.Generic.HashSet[string]]$set, [string]$value) {
    if ([string]::IsNullOrWhiteSpace($value)) { return }
    [void]$set.Add($value.Trim())
}

function Get-PluginTokens([string]$line) {
    return [regex]::Matches($line, '[A-Za-z0-9_\-''\.&\+\(\) ]+\.(esp|esm|omwaddon|omwgame)') |
        ForEach-Object { $_.Value.Trim() } |
        Select-Object -Unique
}

$results = @()
foreach ($m in $mods) {
    $aliases = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)

    Add-Alias $aliases $m.ModName

    $folderPath = Join-Path $modsRoot $m.ModName
    if (Test-Path -LiteralPath $folderPath) {
        $plugins = Get-ChildItem -LiteralPath $folderPath -Recurse -File -ErrorAction SilentlyContinue |
            Where-Object { $_.Extension -match '^\.(esp|esm|omwaddon|omwgame)$' }

        foreach ($p in $plugins) {
            Add-Alias $aliases $p.Name
            Add-Alias $aliases ([System.IO.Path]::GetFileNameWithoutExtension($p.Name))
        }
    }

    $hits = @()
    for ($i = 0; $i -lt $mloxLines.Count; $i++) {
        $rule = $mloxLines[$i]

        $matchedAlias = $null
        foreach ($a in $aliases) {
            $esc = [regex]::Escape($a)
            if ($rule -match $esc) {
                $matchedAlias = $a
                break
            }
        }

        if ($matchedAlias) {
            $type = 'OTHER'
            if ($rule -match '^\s*ORDER\s*:') { $type = 'ORDER' }
            elseif ($rule -match '^\s*REQUIRES\s*:') { $type = 'REQUIRES' }
            elseif ($rule -match '^\s*CONFLICT\s*:') { $type = 'CONFLICT' }
            elseif ($rule -match '^\s*PATCH\s*:') { $type = 'PATCH' }
            elseif ($rule -match '^\s*NOTE\s*:') { $type = 'NOTE' }

            $refs = Get-PluginTokens $rule
            $hits += [pscustomobject]@{
                Line = $i + 1
                RuleType = $type
                MatchedAlias = $matchedAlias
                RuleText = $rule.Trim()
                ReferencedPlugins = @($refs)
            }
        }
    }

    $results += [pscustomobject]@{
        Section = $m.Section
        ModName = $m.ModName
        Aliases = @($aliases)
        FolderFound = (Test-Path -LiteralPath $folderPath)
        FoundInMlox = ($hits.Count -gt 0)
        HitCount = $hits.Count
        Hits = $hits
    }
}

$results | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $outJson -Encoding UTF8

$sb = New-Object System.Text.StringBuilder
$sections = 1..8
foreach ($s in $sections) {
    $block = $results | Where-Object { $_.Section -eq $s }
    $found = ($block | Where-Object { $_.FoundInMlox }).Count
    $total = $block.Count

    [void]$sb.AppendLine(('SECTION {0}: {1}/{2} alias-matched in mlox_base' -f $s, $found, $total))

    foreach ($item in $block) {
        if ($item.FoundInMlox) {
            $types = ($item.Hits | ForEach-Object { $_.RuleType } | Select-Object -Unique) -join ','
            [void]$sb.AppendLine(('  [FOUND][{0}] {1} (hits={2})' -f $types, $item.ModName, $item.HitCount))

            foreach ($h in ($item.Hits | Select-Object -First 3)) {
                $refs = if (($h.ReferencedPlugins | Measure-Object).Count -gt 0) { $h.ReferencedPlugins -join '; ' } else { '(none parsed)' }
                [void]$sb.AppendLine(('    - L{0} via "{1}" refs: {2}' -f $h.Line, $h.MatchedAlias, $refs))
            }
        }
        else {
            $folderState = if ($item.FolderFound) { 'folder=yes' } else { 'folder=no' }
            [void]$sb.AppendLine(('  [MISSING] {0} ({1})' -f $item.ModName, $folderState))
        }
    }

    [void]$sb.AppendLine('')
}

$sb.ToString() | Set-Content -LiteralPath $outTxt -Encoding UTF8

Write-Output ('Wrote: {0}' -f $outTxt)
Write-Output ('Wrote: {0}' -f $outJson)
