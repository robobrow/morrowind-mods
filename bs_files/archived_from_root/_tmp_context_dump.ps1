$ErrorActionPreference = 'Stop'

$profile = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado'
$base = Join-Path $profile 'loadorder.txt.2026_03_07_17_30_01'
$pretty = Join-Path $profile 'loadorder.txt.2026_03_07_19_37_03.pretty'

$a = @(Get-Content $base | Where-Object { $_ -and ($_ -notmatch '^#') })
$b = @(Get-Content $pretty | Where-Object { $_ -and ($_ -notmatch '^#') })

$moved = @(
    'Julan and OAAB_Data patch.esp',
    'Julan and Ashfall patch.esp',
    'VFWE - The Fires of Orc Patch.ESP',
    'Julan and Ebonheart Underworks patch.esp',
    'The Doors of Oblivion 1.4 - Script Fix.esp',
    'Balmora Guilds Expanded - Script Fix.esp',
    'OAAB Brother Junipers Twin Lamps - Script Fix.esp',
    'OAAB Brother Junipers Twin Lamps - Camonna Tong Compatibility Patch.esp',
    'Sotha Sil Expanded - Script Fix.esp',
    "Uvirith's Legacy_3.53 - Script Fix.esp",
    'CasinoGambling - WhiteSuran Patch.ESP'
)

$lines = [System.Collections.Generic.List[string]]::new()

function AddWindow {
    param(
        [string[]]$arr,
        [int]$idx,
        [string]$label,
        [ref]$linesRef
    )

    if ($idx -lt 0) {
        $linesRef.Value.Add("  $label context: MISSING")
        return
    }

    $start = [Math]::Max(0, $idx - 2)
    $end = [Math]::Min($arr.Count - 1, $idx + 2)
    $linesRef.Value.Add("  $label context:")

    for ($i = $start; $i -le $end; $i++) {
        $mark = if ($i -eq $idx) { '>>' } else { '  ' }
        $linesRef.Value.Add(('    {0} {1,4}: {2}' -f $mark, ($i + 1), $arr[$i]))
    }
}

foreach ($p in $moved) {
    $ia = [Array]::IndexOf($a, $p)
    $ib = [Array]::IndexOf($b, $p)

    $lines.Add("PLUGIN: $p")
    $lines.Add("  BASE_POS=$($ia + 1) PRETTY_POS=$($ib + 1)")
    AddWindow -arr $a -idx $ia -label 'BASE' -linesRef ([ref]$lines)
    AddWindow -arr $b -idx $ib -label 'PRETTY' -linesRef ([ref]$lines)
    $lines.Add('')
}

$out = 'C:\Games\Steam\steamapps\common\Morrowind\_pretty_context_windows.txt'
Set-Content -Path $out -Value $lines -Encoding utf8
Write-Output "WROTE=$out"
