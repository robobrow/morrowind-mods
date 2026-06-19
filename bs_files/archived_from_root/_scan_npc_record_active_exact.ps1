$ErrorActionPreference = 'Stop'

$ini = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\Morrowind.ini'
$modsRoot = 'C:\Games\Morrowind mods\Mods'
$tes3cmd = 'C:\Games\Steam\steamapps\common\Morrowind\tes3cmd.exe'
$outFile = 'C:\Games\Steam\steamapps\common\Morrowind\_scan_npc_record_active_exact.txt'

$active = @()
Get-Content $ini | ForEach-Object {
    if ($_ -match '^GameFile(\d+)=(.+)$') {
        $active += [pscustomobject]@{
            Order = [int]$matches[1]
            Plugin = $matches[2].Trim()
        }
    }
}

$pathIndex = @{}
Get-ChildItem -Path $modsRoot -Recurse -File -Include *.esp,*.esm | ForEach-Object {
    $n = $_.Name.ToLowerInvariant()
    if (-not $pathIndex.ContainsKey($n)) { $pathIndex[$n] = @() }
    $pathIndex[$n] += $_.FullName
}

$targets = @('trebonius artorius', 'rp_vivec_jeweller')
$lines = New-Object System.Collections.Generic.List[string]
$lines.Add('Order`tPlugin`tTarget`tPath')

foreach ($a in $active) {
    $k = $a.Plugin.ToLowerInvariant()
    if (-not $pathIndex.ContainsKey($k)) { continue }

    foreach ($pluginPath in $pathIndex[$k]) {
        foreach ($target in $targets) {
            $dump = & $tes3cmd dump --type NPC_ --match $target "$pluginPath" 2>$null
            if ($LASTEXITCODE -ne 0) { continue }
            $joined = ($dump -join "`n")
            $needle = 'Record: NPC_ "{0}"' -f $target
            if ($joined -like "*${needle}*") {
                $lines.Add("$($a.Order)`t$($a.Plugin)`t$target`t$pluginPath")
            }
        }
    }
}

$lines | Set-Content -Path $outFile -Encoding ascii
Write-Output $outFile
