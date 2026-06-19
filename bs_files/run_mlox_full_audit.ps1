$ErrorActionPreference = 'Stop'
$root = 'c:\Games\Steam\steamapps\common\Morrowind'
$modsRoot = 'c:\Games\Morrowind mods\Mods'
$modlistPath = Join-Path $root 'modlist_working.txt'
$mloxPath = Join-Path $root 'mlox_base.txt'
$outDir = Join-Path $root 'bs_files'
if (!(Test-Path $outDir)) { New-Item -ItemType Directory -Path $outDir | Out-Null }
$timestamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$outJson = Join-Path $outDir ("mlox_base_full_modlist_audit_{0}.json" -f $timestamp)
$outTxt  = Join-Path $outDir ("mlox_base_full_modlist_audit_{0}.txt" -f $timestamp)

$modLines = Get-Content $modlistPath | Where-Object { $_ -match '^\+' }
$mods = $modLines | ForEach-Object { $_.Substring(1).Trim() }
$mlox = Get-Content $mloxPath
$mloxLower = $mlox | ForEach-Object { $_.ToLowerInvariant() }

function Get-RuleTag([int]$idx, [string[]]$linesLower) {
    $start = [Math]::Max(0, $idx - 8)
    for ($j = $idx; $j -ge $start; $j--) {
        $l = $linesLower[$j]
        if ($l -match '^\s*\[(order|requires|conflict|patch|note)\]') {
            return $Matches[1].ToUpperInvariant()
        }
    }
    return ''
}

$results = New-Object System.Collections.Generic.List[object]
foreach ($mod in $mods) {
    $aliases = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)
    [void]$aliases.Add($mod.ToLowerInvariant())

    $modFolder = Join-Path $modsRoot $mod
    $folderExists = Test-Path $modFolder
    $pluginNames = @()
    if ($folderExists) {
        $plugins = Get-ChildItem -Path $modFolder -Recurse -File -Include *.esp,*.esm,*.esl -ErrorAction SilentlyContinue
        foreach ($p in $plugins) {
            $name = $p.Name.ToLowerInvariant()
            $base = [System.IO.Path]::GetFileNameWithoutExtension($p.Name).ToLowerInvariant()
            [void]$aliases.Add($name)
            [void]$aliases.Add($base)
            $pluginNames += $p.Name
        }
    }

    $matchInfo = New-Object System.Collections.Generic.List[object]
    $tagSet = New-Object 'System.Collections.Generic.HashSet[string]' ([System.StringComparer]::OrdinalIgnoreCase)

    for ($i = 0; $i -lt $mloxLower.Count; $i++) {
        $line = $mloxLower[$i]
        foreach ($a in $aliases) {
            if ([string]::IsNullOrWhiteSpace($a)) { continue }
            $esc = [Regex]::Escape($a)
            if ($line -match "(?<![a-z0-9_])$esc(?![a-z0-9_])") {
                $tag = Get-RuleTag -idx $i -linesLower $mloxLower
                if ($tag) { [void]$tagSet.Add($tag) }
                $matchInfo.Add([PSCustomObject]@{ Line = $i + 1; Tag = $tag; Text = $mlox[$i] }) | Out-Null
                break
            }
        }
    }

    $sample = $matchInfo | Select-Object -First 12
    $results.Add([PSCustomObject]@{
        Mod = $mod
        FolderExists = $folderExists
        PluginCount = $pluginNames.Count
        Plugins = $pluginNames
        AliasCount = $aliases.Count
        MatchCount = $matchInfo.Count
        RuleTags = (@($tagSet) -join ',')
        SampleMatches = $sample
    }) | Out-Null
}

$results | ConvertTo-Json -Depth 6 | Set-Content -Path $outJson -Encoding UTF8

$summary = @()
$summary += "Full mlox_base audit generated: $outJson"
$summary += "Total mods audited: $($results.Count)"
$summary += "Mods with >=1 match in mlox_base: $((@($results | Where-Object { $_.MatchCount -gt 0 })).Count)"
$summary += "Mods with 0 match in mlox_base: $((@($results | Where-Object { $_.MatchCount -eq 0 })).Count)"
$summary += ""
$summary += "Top mods by match count:"
$summary += ($results | Sort-Object MatchCount -Descending | Select-Object -First 30 | ForEach-Object {
    "- {0} | matches={1} | tags={2} | plugins={3}" -f $_.Mod, $_.MatchCount, (if([string]::IsNullOrWhiteSpace($_.RuleTags)){'(none)'}else{$_.RuleTags}), $_.PluginCount
})
$summary += ""
$summary += "Mods with 0 matches (first 120):"
$summary += ($results | Where-Object { $_.MatchCount -eq 0 } | Select-Object -First 120 | ForEach-Object { "- " + $_.Mod })

$summary | Set-Content -Path $outTxt -Encoding UTF8
Write-Output ("REPORT_TXT={0}`nREPORT_JSON={1}`nTOTAL_MODS={2}`nWITH_MATCH={3}`nWITHOUT_MATCH={4}" -f $outTxt, $outJson, $results.Count, (@($results | Where-Object { $_.MatchCount -gt 0 })).Count, (@($results | Where-Object { $_.MatchCount -eq 0 })).Count)
