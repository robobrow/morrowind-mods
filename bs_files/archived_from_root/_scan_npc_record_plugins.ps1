$modsRoot = 'C:\Games\Morrowind mods\Mods'
$files = Get-ChildItem -Path $modsRoot -Recurse -File -Include *.esp,*.esm

function Get-Hits([string]$needle) {
    foreach ($f in $files) {
        try {
            $text = [System.Text.Encoding]::ASCII.GetString([System.IO.File]::ReadAllBytes($f.FullName))
            if ($text.IndexOf($needle, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
                $f.FullName
            }
        }
        catch {}
    }
}

Write-Output '=== trebonius artorius ==='
$treb = @(Get-Hits 'trebonius artorius' | Sort-Object -Unique)
if ($treb.Count -gt 0) { $treb } else { Write-Output '(none found)' }

Write-Output ''
Write-Output '=== rp_vivec_jeweller ==='
$jew = @(Get-Hits 'rp_vivec_jeweller' | Sort-Object -Unique)
if ($jew.Count -gt 0) { $jew } else { Write-Output '(none found)' }
