$root = 'C:\Games\Morrowind mods\Mods'
$patterns = @('rp_vivec_jeweller', 'key_vivec_jeweller')
Get-ChildItem -Path $root -Recurse -Include *.esp,*.esm -File | ForEach-Object {
    try {
        $hit = Select-String -Path $_.FullName -Pattern $patterns -SimpleMatch -List -ErrorAction Stop
        if ($hit) { $_.FullName }
    }
    catch {}
}
