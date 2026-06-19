$ErrorActionPreference = 'Stop'

$profileDir = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado'
$source = 'C:\Users\kado\AppData\Local\ModOrganizer\Morrowind\profiles\Kado\loadorder.txt.2026_03_07_17_30_01'
if (-not $source) { throw 'No dated loadorder source found.' }

$stamp = Get-Date -Format 'yyyy_MM_dd_HH_mm_ss'
$dest = Join-Path $profileDir ("loadorder.txt.$stamp.pretty")
Copy-Item $source $dest -Force

$all = Get-Content $dest
$header = @($all | Where-Object { $_ -match '^#' })
$mods = [System.Collections.Generic.List[string]]::new()
($all | Where-Object { $_ -and ($_ -notmatch '^#') }) | ForEach-Object { [void]$mods.Add($_) }

function Normalize([string]$s) {
	$t = $s.ToLowerInvariant()
	$t = $t -replace '\.(esp|esm)$', ''
	$t = $t -replace '[^a-z0-9]+', ' '
	return $t.Trim()
}

function RebuildIndex([System.Collections.Generic.List[string]]$list) {
	$idx = @{}
	for ($i = 0; $i -lt $list.Count; $i++) {
		$n = Normalize $list[$i]
		if (-not $idx.ContainsKey($n)) { $idx[$n] = @() }
		$idx[$n] += $i
	}
	return $idx
}

function FindMasterIdx([string]$candidate, [hashtable]$normIndex) {
	if ([string]::IsNullOrWhiteSpace($candidate)) { return $null }
	$n = Normalize $candidate
	if ($n.Length -lt 6) { return $null }
	if ($normIndex.ContainsKey($n)) { return ($normIndex[$n] | Select-Object -First 1) }
	return $null
}

function FindAliasGroupPos([string[]]$aliases, [hashtable]$normIndex) {
	foreach ($a in $aliases) {
		$n = Normalize $a
		if ($normIndex.ContainsKey($n)) {
			return [pscustomobject]@{ Pos = ($normIndex[$n] | Select-Object -First 1); Alias = $a }
		}
	}
	return $null
}

function GetGuardMasterAliases([string]$plugin) {
	# Each inner array is an OR group. All groups are required.
	switch ($plugin) {
		'Julan and OAAB_Data patch.esp' {
			return @(
				@('KS_Julan_Ashlander Companion_3.0_beta.esp', 'KS_Julan_Ashlander_Companion_3.0_BCOM_TOTSP.esp'),
				@('OAAB_Data.esm')
			)
		}
		'Julan and Ashfall patch.esp' {
			return @(
				@('KS_Julan_Ashlander Companion_3.0_beta.esp', 'KS_Julan_Ashlander_Companion_3.0_BCOM_TOTSP.esp'),
				@('Ashfall.esp')
			)
		}
		'Julan and Ebonheart Underworks patch.esp' {
			return @(
				@('KS_Julan_Ashlander Companion_3.0_beta.esp', 'KS_Julan_Ashlander_Companion_3.0_BCOM_TOTSP.esp'),
				@('Ebonheart_Underworks.esp')
			)
		}
		'AFFresh - NM Hla Oad Patch.ESP' {
			return @(
				@('AFFresh.esm', 'AFFresh.ESP', 'AFFresh.esp'),
				@('Hla Oad.ESP', 'Hla Oad.esp', 'NM - Hla Oad.esp', 'NM Hla Oad.esp')
			)
		}
		default { return $null }
	}
}

$moved = @()
$pass = 1
$skippedManualReview = @()
$skippedMissingMasters = @()

function IsPatchLike([string]$s) {
	return ($s -match '(?i)(patch|script\s+fix|add-?on|addon)\.(esp|esm)$')
}

function GetCandidates([string]$m) {
	$cands = @()
	if ($m -match '^(.*?)(\s*-\s*Script\s+Fix)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.*?)(\s*-\s*Dialogue\s+Script\s+Fix)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.*?)(\s*-\s*.*?Patch)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.*?)(\s+Patch)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.*?)(\s*-\s*Add-?on)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.*?)(\s+Addon)\.(esp|esm)$') { $cands += $matches[1] }
	if ($m -match '^(.+?)\s+and\s+(.+?)\s+patch\.(esp|esm)$') { $cands += $matches[1]; $cands += $matches[2] }
	if ($m -match '^(.+?)\s*-\s*(.+?)\s+Patch\.(esp|esm)$') { $cands += $matches[1]; $cands += $matches[2] }
	return @($cands | Where-Object { $_ } | Select-Object -Unique)
}

$patchesToProcess = @($mods | Where-Object { IsPatchLike $_ })

foreach ($plugin in $patchesToProcess) {
	if ($plugin -eq 'Ashfront Sheogorad - OAAB Shipwrecks Patch.esp') {
		$skippedManualReview += $plugin
		continue
	}

	$i = [Array]::IndexOf($mods.ToArray(), $plugin)
	if ($i -lt 0) { continue }

	$cands = GetCandidates $plugin

	$index = RebuildIndex $mods
	$masterPos = @()
	$masterAliasesUsed = @()

	$guardGroups = GetGuardMasterAliases $plugin
	if ($guardGroups -ne $null) {
		$missing = $false
		foreach ($group in $guardGroups) {
			$hit = FindAliasGroupPos $group $index
			if ($hit -eq $null) {
				$missing = $true
				break
			}
			if ($hit.Pos -ne $i) { $masterPos += $hit.Pos }
			$masterAliasesUsed += $hit.Alias
		}
		if ($missing) {
			$skippedMissingMasters += $plugin
			continue
		}
	} else {
		if ($cands.Count -eq 0) { continue }
		foreach ($c in $cands) {
			$mi = FindMasterIdx $c $index
			if ($mi -ne $null -and $mi -ne $i) {
				$masterPos += $mi
				$masterAliasesUsed += $c
			}
		}
	}

	if ($masterPos.Count -eq 0) { continue }

	$target = ($masterPos | Measure-Object -Maximum).Maximum + 1
	if ($target -gt $mods.Count) { $target = $mods.Count }

	# Keep patch clusters stable by inserting after any existing patch-like entries following the master.
	while ($target -lt $mods.Count -and (IsPatchLike $mods[$target])) {
		$target++
	}

	if ($target -ne $i) {
		$finalTarget = $target
		if ($target -gt $i) { $finalTarget-- }
		if ($finalTarget -eq $i) { continue }

		$item = $mods[$i]
		$mods.RemoveAt($i)
		$mods.Insert($finalTarget, $item)

		$moved += [pscustomobject]@{
			Plugin  = $item
			From    = ($i + 1)
			To      = ($finalTarget + 1)
			Masters = ($masterAliasesUsed | Select-Object -Unique) -join ' | '
		}
	}
}

$final = @()
if ($header.Count -gt 0) {
	$final += $header[0]
} else {
	$final += '# This file was automatically generated by Mod Organizer.'
}
$final += $mods
Set-Content -Path $dest -Value $final -Encoding utf8

$dups = @($mods | Group-Object -CaseSensitive:$false | Where-Object { $_.Count -gt 1 })
$bad = @($mods | Where-Object { $_ -notmatch '\.(esp|esm|ESP|ESM)$' })

$summary = @()
$summary += "SOURCE=$source"
$summary += "OUTPUT=$dest"
$summary += "PASS_COUNT=$pass"
$summary += "MOVE_COUNT=$($moved.Count)"
$summary += "SKIPPED_MANUAL_REVIEW_COUNT=$($skippedManualReview.Count)"
$summary += "SKIPPED_MISSING_MASTERS_COUNT=$($skippedMissingMasters.Count)"
$summary += "DUP_COUNT=$($dups.Count)"
$summary += "MALFORMED_COUNT=$($bad.Count)"
$summary += 'SKIPPED_MANUAL_REVIEW:'
$summary += ($skippedManualReview | Select-Object -Unique | ForEach-Object { "  $_" })
$summary += 'SKIPPED_MISSING_MASTERS:'
$summary += ($skippedMissingMasters | Select-Object -Unique | ForEach-Object { "  $_" })
$summary += 'MOVED_PLUGINS:'
$summary += ($moved | Select-Object -First 200 | ForEach-Object { "  $($_.Plugin) | $($_.From)->$($_.To) | $($_.Masters)" })

$report = 'C:\Games\Steam\steamapps\common\Morrowind\_pretty_sort_report.txt'
Set-Content -Path $report -Value $summary -Encoding utf8
Write-Output "REPORT=$report"
