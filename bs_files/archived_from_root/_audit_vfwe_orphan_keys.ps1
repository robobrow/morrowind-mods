$ErrorActionPreference = 'SilentlyContinue'

$ini = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\Morrowind.ini'
$out = 'C:\Games\Steam\steamapps\common\Morrowind\_vfwe_orphan_audit.tsv'

# Parse active plugin order from Morrowind.ini [Game Files] entries.
$orderedPlugins = @()
Get-Content $ini | ForEach-Object {
    if ($_ -match '^GameFile\d+=(.+)$') {
        $orderedPlugins += $matches[1].Trim()
    }
}

# Build plugin index across installed mods by file name.
$pluginFiles = @{}
Get-ChildItem 'C:\Games\Morrowind mods\Mods' -Recurse -File -Include *.esp,*.esm | ForEach-Object {
    $name = $_.Name.ToLowerInvariant()
    if (-not $pluginFiles.ContainsKey($name)) { $pluginFiles[$name] = @() }
    $pluginFiles[$name] += $_.FullName
}

$rows = @()
$targets = @(
    @{ npc = 'trebonius artorius'; key = '_MD_MageKey' },
    @{ npc = 'rp_vivec_jeweller'; key = 'key_vivec_jeweller' }
)

for ($i = 0; $i -lt $orderedPlugins.Count; $i++) {
    $pluginName = $orderedPlugins[$i]
    $k = $pluginName.ToLowerInvariant()
    if (-not $pluginFiles.ContainsKey($k)) { continue }

    foreach ($path in $pluginFiles[$k]) {
        $text = [System.IO.File]::ReadAllText($path)
        foreach ($t in $targets) {
            $hasNpc = $text.IndexOf($t.npc, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
            $hasKey = $text.IndexOf($t.key, [System.StringComparison]::OrdinalIgnoreCase) -ge 0
            if ($hasNpc -or $hasKey) {
                $rows += [pscustomobject]@{
                    Order = $i
                    Plugin = $pluginName
                    Path = $path
                    NPC = $t.npc
                    Key = $t.key
                    HasNPC = $hasNpc
                    HasKey = $hasKey
                }
            }
        }
    }
}

$rows | Sort-Object NPC,Order,Plugin | Export-Csv -Path $out -Delimiter "`t" -NoTypeInformation
Write-Output $out
