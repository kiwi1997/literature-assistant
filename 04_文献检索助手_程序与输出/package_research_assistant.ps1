param(
    [string]$OutputDir = "ResearchAssistant_Portable",
    [switch]$IncludeLiterature
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$PackageDir = Join-Path $Root $OutputDir
$ZipPath = Join-Path $Root ($OutputDir + ".zip")

if (Test-Path -LiteralPath $PackageDir) {
    Remove-Item -LiteralPath $PackageDir -Recurse -Force
}
New-Item -ItemType Directory -Path $PackageDir | Out-Null

$CoreFiles = @(
    "literature_assistant.py",
    "research_assistant_plus.py",
    "research_assistant_web.py",
    "requirements.txt",
    "ResearchAssistant_PersonDiscovery_使用说明.md",
    "ResearchAssistant_联网与前端升级说明.md",
    "ResearchAssistant_迁移部署指南.md"
)

foreach ($file in $CoreFiles) {
    $src = Join-Path $Root $file
    if (Test-Path -LiteralPath $src) {
        Copy-Item -LiteralPath $src -Destination $PackageDir -Force
    }
}

foreach ($dir in @("_vendor_pypdf", "_vendor_pptx")) {
    $src = Join-Path $Root $dir
    if (Test-Path -LiteralPath $src) {
        Copy-Item -LiteralPath $src -Destination (Join-Path $PackageDir $dir) -Recurse -Force
    }
}

$Launcher = @'
@echo off
cd /d %~dp0
py research_assistant_web.py --root . --out literature_assistant_web_output --port 8765
pause
'@
Set-Content -LiteralPath (Join-Path $PackageDir "start_research_assistant.bat") -Value $Launcher -Encoding ASCII

$Example = @'
@echo off
cd /d %~dp0
py research_assistant_plus.py --root . --out literature_assistant_output_plus --query "V1 V2 V4 visual cortex optogenetic BCI shape color motion" --top-people 12 --ppt
pause
'@
Set-Content -LiteralPath (Join-Path $PackageDir "run_example_offline.bat") -Value $Example -Encoding ASCII

if ($IncludeLiterature) {
    $LitDir = Join-Path $PackageDir "literature"
    New-Item -ItemType Directory -Path $LitDir | Out-Null
    $Patterns = @("*.pdf", "*.md", "*.txt", "*.json", "*.pptx", "*.bib", "*.ris", "*.csv", "*.xlsx")
    foreach ($pattern in $Patterns) {
        Get-ChildItem -LiteralPath $Root -Filter $pattern -File -ErrorAction SilentlyContinue |
            Where-Object {
                $_.Name -notlike "~$*" -and
                $_.Name -notlike "research_assistant_web.log" -and
                $_.Name -notlike "research_assistant_web.err.log"
            } |
            Copy-Item -Destination $LitDir -Force
    }
}

if (Test-Path -LiteralPath $ZipPath) {
    Remove-Item -LiteralPath $ZipPath -Force
}
Compress-Archive -LiteralPath $PackageDir -DestinationPath $ZipPath -Force

Write-Host "Package folder: $PackageDir"
Write-Host "Zip package:     $ZipPath"
if ($IncludeLiterature) {
    Write-Host "Included local literature files in package/literature."
} else {
    Write-Host "Assistant-only package created. Use --root on the target computer to scan its literature/data folder."
}
