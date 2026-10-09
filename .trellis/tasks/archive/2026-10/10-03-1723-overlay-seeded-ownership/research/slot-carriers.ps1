$ErrorActionPreference = 'Stop'
Import-Module (Join-Path (Get-Location) 'tools/lib/TrellisForgeOverlay.psm1') -Force
foreach ($syntax in @('#', '//')) {
    $source = "$syntax tf:slot rules START`nuser  `r`n$syntax tf:slot rules END`n"
    $document = Get-OverlaySlotDocument -Bytes ([System.Text.Encoding]::UTF8.GetBytes($source))
    if ($document.Slots.Count -ne 1 -or [System.Text.Encoding]::UTF8.GetString($document.Slots['rules'].Body) -cne "user  `r`n") {
        throw "Carrier failed: $syntax"
    }
    Write-Output "Carrier byte slice PASS: $syntax"
}
try {
    Get-OverlaySlotDocument -Bytes ([System.Text.Encoding]::UTF8.GetBytes("# tf:slot rules START`n// tf:slot rules END`n")) | Out-Null
    throw 'Mixed marker syntax was accepted'
}
catch {
    if ($_.Exception.Message -eq 'Mixed marker syntax was accepted') { throw }
    Write-Output 'Mixed syntax rejection PASS'
}
