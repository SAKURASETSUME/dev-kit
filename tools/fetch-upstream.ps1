# Fetch the upstream skills listed in upstream.json into skills/ (first setup / update).
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\tools\fetch-upstream.ps1
#   powershell -ExecutionPolicy Bypass -File .\tools\fetch-upstream.ps1 -UseProxy
#   powershell -ExecutionPolicy Bypass -File .\tools\fetch-upstream.ps1 -ProxyUrl http://127.0.0.1:7897
param(
  [switch]$UseProxy,
  [string]$ProxyUrl = "http://127.0.0.1:7897"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$skillsDir = Join-Path $root "skills"
$manifestPath = Join-Path $PSScriptRoot "upstream.json"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
  Write-Host "git not found. Alternatives:" -ForegroundColor Yellow
  Write-Host "  1) run in any agent terminal: npx skills add anthropics/skills   (pick the ones you need)"
  Write-Host "  2) download each repo manually and copy the skill folders into skills/"
  exit 1
}

if ($UseProxy) {
  $env:HTTPS_PROXY = $ProxyUrl
  $env:HTTP_PROXY = $ProxyUrl
  Write-Host ("proxy set to " + $ProxyUrl)
}

$manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json
$tmp = Join-Path $env:TEMP ("devkit-" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $tmp -Force | Out-Null

$ok = New-Object System.Collections.Generic.List[string]
$fail = New-Object System.Collections.Generic.List[string]

foreach ($src in $manifest.sources) {
  $repo = $src.repo
  $dest = Join-Path $tmp ($repo -replace "[\\/:]", "_")
  Write-Host ("clone " + $repo + " ...")
  try {
    & git clone --depth 1 ("https://github.com/" + $repo + ".git") $dest 2>&1 | Out-Null
    if (-not (Test-Path $dest)) { throw "clone did not produce a folder" }
  } catch {
    $fail.Add($repo + " clone failed: " + $_.Exception.Message)
    continue
  }
  foreach ($name in $src.skills) {
    $found = Get-ChildItem $dest -Recurse -Directory -Filter $name -ErrorAction SilentlyContinue |
      Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") } |
      Select-Object -First 1
    if (-not $found) {
      $fail.Add($repo + "/" + $name + " not found (no folder with SKILL.md)")
      continue
    }
    $target = Join-Path $skillsDir $name
    if (Test-Path $target) { Remove-Item $target -Recurse -Force }
    Copy-Item $found.FullName $target -Recurse
    $ok.Add($repo + "/" + $name)
  }
}

Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue

Write-Host ""
Write-Host ("installed " + $ok.Count + ": " + ($ok -join ", ")) -ForegroundColor Green
if ($fail.Count -gt 0) {
  Write-Host ("failed " + $fail.Count + ":") -ForegroundColor Yellow
  $fail | ForEach-Object { Write-Host ("  - " + $_) }
  Write-Host "If the network is blocked, use: npx skills add <owner>/<repo>"
  exit 2
}
Write-Host "Done. Next: .\tools\validate.ps1"
