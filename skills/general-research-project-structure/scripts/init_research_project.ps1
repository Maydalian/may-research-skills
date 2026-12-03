param(
    [Parameter(Mandatory = $false)]
    [string]$Root = '.',

    [Parameter(Mandatory = $false)]
    [string]$ProjectName = 'Research project'
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Root)) {
    New-Item -ItemType Directory -Path $Root | Out-Null
}

$resolvedRoot = (Resolve-Path -LiteralPath $Root).Path
$inputPath = Join-Path $resolvedRoot 'Input'
$outputPath = Join-Path $resolvedRoot 'Output'
$progressPath = Join-Path $resolvedRoot 'PROJECT_PROGRESS.md'

foreach ($path in @($inputPath, $outputPath)) {
    if (-not (Test-Path -LiteralPath $path)) {
        New-Item -ItemType Directory -Path $path | Out-Null
        Write-Output "CREATED_DIR=$path"
    }
    else {
        Write-Output "EXISTS_DIR=$path"
    }
}

if (-not (Test-Path -LiteralPath $progressPath)) {
    $templatePath = Join-Path (Split-Path $PSScriptRoot -Parent) 'assets\PROJECT_PROGRESS.template.md'
    $content = Get-Content -LiteralPath $templatePath -Raw -Encoding UTF8
    $content = $content.Replace('{{PROJECT_NAME}}', $ProjectName)
    $content = $content.Replace('{{DATE}}', (Get-Date -Format 'yyyy-MM-dd'))
    [System.IO.File]::WriteAllText($progressPath, $content, (New-Object System.Text.UTF8Encoding($false)))
    Write-Output "CREATED_PROGRESS=$progressPath"
}
else {
    Write-Output "PRESERVED_PROGRESS=$progressPath"
}

