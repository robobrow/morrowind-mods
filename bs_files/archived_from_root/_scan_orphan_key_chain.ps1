$ErrorActionPreference = 'Stop'

$ini = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\Morrowind.ini'
$modsRoot = 'C:\Games\Morrowind mods\Mods'
$outPath = 'C:\Games\Steam\steamapps\common\Morrowind\_scan_orphan_key_chain.txt'

$plugins = @()
Get-Content $ini | ForEach-Object {
    if ($_ -match '^GameFile\d+=(.+)$') {
        $plugins += $matches[1].Trim()
    }
}

$pluginPaths = @{}
Get-ChildItem $modsRoot -Recurse -File -Include *.esp,*.esm | ForEach-Object {
    $name = $_.Name.ToLowerInvariant()
    if (-not $pluginPaths.ContainsKey($name)) { $pluginPaths[$name] = @() }
    $pluginPaths[$name] += $_.FullName
}

$targets = @(
    @{ Name = 'Trebonius NPC'; Pattern = 'trebonius artorius' },
    @{ Name = 'Trebonius key'; Pattern = '_MD_MageKey' },
    @{ Name = 'Jeweller NPC'; Pattern = 'rp_vivec_jeweller' },
    @{ Name = 'Jeweller key'; Pattern = 'key_vivec_jeweller' }
)

$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('Order`tPlugin`tTarget`tPath')

for ($i = 0; $i -lt $plugins.Count; $i++) {
    $p = $plugins[$i]
    $k = $p.ToLowerInvariant()
    if (-not $pluginPaths.ContainsKey($k)) { continue }

    foreach ($path in $pluginPaths[$k]) {
        $text = [System.Text.Encoding]::ASCII.GetString([System.IO.File]::ReadAllBytes($path))
        foreach ($t in $targets) {
            if ($text.IndexOf($t.Pattern, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
                $lines.Add("$i`t$p`t$($t.Name)`t$path")
            }
        }
    }
}

$lines | Set-Content -Path $outPath -Encoding ascii
Write-Output $outPath
