[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$progId = 'KWPP.Application'
$result = [ordered]@{
    prog_id = $progId
    com_registered = $false
    version = $null
    build = $null
    application_path = $null
    executable = $null
}

$comType = [Type]::GetTypeFromProgID($progId)
if ($null -ne $comType) {
    $result.com_registered = $true
    $wps = $null
    try {
        $wps = New-Object -ComObject $progId
        try { $result.version = [string]$wps.Version } catch {}
        try { $result.build = [string]$wps.Build } catch {}
        try { $result.application_path = [string]$wps.Path } catch {}
        if ($result.application_path) {
            $candidate = Join-Path $result.application_path 'wpp.exe'
            if (Test-Path -LiteralPath $candidate) {
                $result.executable = (Resolve-Path -LiteralPath $candidate).Path
            }
        }
    }
    finally {
        if ($null -ne $wps) {
            try { $wps.Quit() } catch {}
            [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($wps)
        }
    }
}

if (-not $result.executable) {
    $command = Get-Command 'wpp.exe' -ErrorAction SilentlyContinue
    if ($command) {
        $result.executable = $command.Source
    }
}

$result | ConvertTo-Json -Depth 3
