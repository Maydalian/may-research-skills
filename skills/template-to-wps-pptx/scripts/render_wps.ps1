[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$InputPptx,

    [Parameter(Mandatory = $true)]
    [string]$OutputDir,

    [ValidateRange(320, 7680)]
    [int]$Width = 1600,

    [ValidateRange(180, 4320)]
    [int]$Height = 900
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $InputPptx -PathType Leaf)) {
    throw "Input PPTX does not exist: $InputPptx"
}

$inputPath = (Resolve-Path -LiteralPath $InputPptx).Path
if ([System.IO.Path]::GetExtension($inputPath) -notin @('.pptx', '.ppt')) {
    throw "Input must be a .pptx or .ppt file: $inputPath"
}

if (Test-Path -LiteralPath $OutputDir) {
    $existing = @(Get-ChildItem -LiteralPath $OutputDir -Force)
    if ($existing.Count -gt 0) {
        throw "Output directory must be empty or new: $OutputDir"
    }
}
else {
    [void](New-Item -ItemType Directory -Path $OutputDir)
}
$outputPath = (Resolve-Path -LiteralPath $OutputDir).Path

$wps = $null
$presentation = $null
try {
    $wps = New-Object -ComObject 'KWPP.Application'
    $version = $null
    try { $version = [string]$wps.Version } catch {}

    $presentation = $wps.Presentations.Open($inputPath, $true, $true, $false)
    $slideCount = [int]$presentation.Slides.Count
    $presentation.Export($outputPath, 'PNG', $Width, $Height)

    $rendered = @(Get-ChildItem -LiteralPath $outputPath -File | Where-Object { $_.Extension -match '^\.(png|jpg|jpeg)$' }).Count
    if ($rendered -ne $slideCount) {
        throw "WPS exported $rendered images for $slideCount slides."
    }

    [ordered]@{
        input = $inputPath
        output = $outputPath
        wps_version = $version
        slide_count = $slideCount
        rendered_count = $rendered
        width = $Width
        height = $Height
    } | ConvertTo-Json -Depth 3
}
finally {
    if ($null -ne $presentation) {
        try { $presentation.Close() } catch {}
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($presentation)
    }
    if ($null -ne $wps) {
        try { $wps.Quit() } catch {}
        [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($wps)
    }
}
