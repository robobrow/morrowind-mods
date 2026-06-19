$modsRoot = 'C:\Games\Morrowind mods\Mods'
$outFile = 'C:\Games\Steam\steamapps\common\Morrowind\_scan_npc_record_exact.txt'
$tes3cmd = 'C:\Games\Steam\steamapps\common\Morrowind\tes3cmd.exe'

$plugins = Get-ChildItem -Path $modsRoot -Recurse -File -Include *.esp,*.esm
$targets = @('trebonius artorius', 'rp_vivec_jeweller')

$lines = @()
foreach ($target in $targets) {
    $lines += "=== $target (exact NPC_ record) ==="
    $found = @()
    foreach ($p in $plugins) {
        try {
            $dump = & $tes3cmd dump --type NPC_ --match $target "$($p.FullName)" 2>$null
            $needle = 'Record: NPC_ "{0}"' -f $target
            if ($dump -and (($dump -join "`n") -like "*${needle}*")) {
                $found += $p.FullName
            }
        }
        catch {}
    }
    if ($found.Count -eq 0) {
        $lines += '(none found)'
    }
    else {
        $lines += ($found | Sort-Object -Unique)
    }
    $lines += ''
}

$lines | Set-Content -Path $outFile -Encoding ascii
Write-Output $outFile
