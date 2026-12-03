param(
    [Parameter(Mandatory = $false)]
    [string]$Root = '.'
)

$ErrorActionPreference = 'Stop'
$resolvedRoot = (Resolve-Path -LiteralPath $Root).Path
$excludedDirs = @('.git', '.codex', '.agents')

function Test-ExcludedPath([string]$FullName) {
    $relative = $FullName.Substring($resolvedRoot.Length).TrimStart('\')
    foreach ($name in $excludedDirs) {
        if ($relative -eq $name -or $relative.StartsWith("$name\")) { return $true }
    }
    return $false
}

$files = Get-ChildItem -LiteralPath $resolvedRoot -Recurse -Force -File |
    Where-Object { -not (Test-ExcludedPath $_.FullName) }

Write-Output "PROJECT_ROOT=$resolvedRoot"
Write-Output "INPUT_EXISTS=$(Test-Path -LiteralPath (Join-Path $resolvedRoot 'Input'))"
Write-Output "OUTPUT_EXISTS=$(Test-Path -LiteralPath (Join-Path $resolvedRoot 'Output'))"
Write-Output "PROGRESS_EXISTS=$(Test-Path -LiteralPath (Join-Path $resolvedRoot 'PROJECT_PROGRESS.md'))"

$outputRoot = Join-Path $resolvedRoot 'Output'
$mdReportFolderName = -join ([char[]](109, 100, 25253, 21578, 25991, 20214))
Write-Output "`nOUTPUT_LAYOUT"
if (Test-Path -LiteralPath $outputRoot) {
    $looseOutputFiles = Get-ChildItem -LiteralPath $outputRoot -Force -File |
        Where-Object { $_.Name -notlike '~$*' }
    $looseScripts = @($looseOutputFiles | Where-Object { $_.Extension -in @('.py', '.ps1') })
    $looseFigureExtensions = @('.pdf', '.png', '.tif', '.tiff', '.svg')
    $looseFigureCandidates = @($looseOutputFiles | Where-Object { $looseFigureExtensions -contains $_.Extension.ToLowerInvariant() })
    $looseJson = @($looseOutputFiles | Where-Object { $_.Extension -ieq '.json' })
    $looseDocx = @($looseOutputFiles | Where-Object { $_.Extension -ieq '.docx' })
    $looseMarkdown = @($looseOutputFiles | Where-Object { $_.Extension -ieq '.md' })
    Write-Output "SCRIPTS_DIR_EXISTS=$(Test-Path -LiteralPath (Join-Path $outputRoot 'Scripts'))"
    Write-Output "FIGURES_DIR_EXISTS=$(Test-Path -LiteralPath (Join-Path $outputRoot 'Figures'))"
    Write-Output "JSON_DIR_EXISTS=$(Test-Path -LiteralPath (Join-Path $outputRoot 'Json'))"
    Write-Output "MANUSCRIPT_DIR_EXISTS=$(Test-Path -LiteralPath (Join-Path $outputRoot 'Manuscript'))"
    Write-Output "MD_REPORT_DIR_EXISTS=$(Test-Path -LiteralPath (Join-Path $outputRoot $mdReportFolderName))"
    Write-Output "LOOSE_SCRIPT_COUNT=$($looseScripts.Count)"
    Write-Output "LOOSE_FIGURE_CANDIDATE_COUNT=$($looseFigureCandidates.Count)"
    Write-Output "LOOSE_JSON_COUNT=$($looseJson.Count)"
    Write-Output "LOOSE_DOCX_COUNT=$($looseDocx.Count)"
    Write-Output "LOOSE_MD_COUNT=$($looseMarkdown.Count)"
    foreach ($file in $looseScripts) { Write-Output "LOOSE_SCRIPT`t$($file.Name)" }
    foreach ($file in $looseFigureCandidates) { Write-Output "LOOSE_FIGURE_CANDIDATE`t$($file.Name)" }
    foreach ($file in $looseJson) { Write-Output "LOOSE_JSON`t$($file.Name)" }
    foreach ($file in $looseDocx) { Write-Output "LOOSE_DOCX`t$($file.Name)" }
    foreach ($file in $looseMarkdown) { Write-Output "LOOSE_MD`t$($file.Name)" }
} else {
    Write-Output "SCRIPTS_DIR_EXISTS=False"
    Write-Output "FIGURES_DIR_EXISTS=False"
    Write-Output "JSON_DIR_EXISTS=False"
    Write-Output "MANUSCRIPT_DIR_EXISTS=False"
    Write-Output "MD_REPORT_DIR_EXISTS=False"
    Write-Output "LOOSE_SCRIPT_COUNT=0"
    Write-Output "LOOSE_FIGURE_CANDIDATE_COUNT=0"
    Write-Output "LOOSE_JSON_COUNT=0"
    Write-Output "LOOSE_DOCX_COUNT=0"
    Write-Output "LOOSE_MD_COUNT=0"
}

Write-Output "`nFILE_TYPES"
$files |
    Where-Object { $_.Name -notlike '~$*' } |
    Group-Object { if ([string]::IsNullOrWhiteSpace($_.Extension)) { '[no extension]' } else { $_.Extension.ToLowerInvariant() } } |
    Sort-Object Name |
    ForEach-Object { Write-Output "$($_.Name)`t$($_.Count)" }

Write-Output "`nROOT_FILES"
Get-ChildItem -LiteralPath $resolvedRoot -Force -File |
    ForEach-Object {
        $kind = if ($_.Name -like '~$*') { 'LOCK_FILE' } elseif ($_.Name -eq 'PROJECT_PROGRESS.md') { 'CONTROL_FILE' } else { 'LOOSE_FILE' }
        Write-Output "$kind`t$($_.Name)"
    }

Write-Output "`nUNCHECKED_TODOS"
$todoCount = 0
$markdownFiles = $files | Where-Object { $_.Extension -ieq '.md' }
foreach ($file in $markdownFiles) {
    $lineNumber = 0
    foreach ($line in Get-Content -LiteralPath $file.FullName -Encoding UTF8) {
        $lineNumber++
        if ($line -match '^\s*-\s+\[ \]\s+(.+)$') {
            $todoCount++
            $relative = $file.FullName.Substring($resolvedRoot.Length).TrimStart('\')
            Write-Output "$relative`:$lineNumber`t$($Matches[1])"
        }
    }
}
Write-Output "TODO_COUNT=$todoCount"
