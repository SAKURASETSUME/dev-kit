# Validate every skill folder under skills/: SKILL.md present, frontmatter has name/description, name matches folder.
# Usage: powershell -ExecutionPolicy Bypass -File .\tools\validate.ps1
$root = Split-Path -Parent $PSScriptRoot
$skillsDir = Join-Path $root "skills"
$dirs = Get-ChildItem $skillsDir -Directory -ErrorAction SilentlyContinue

if (-not $dirs) {
  Write-Host "skills/ is empty" -ForegroundColor Yellow
  exit 1
}

$bad = 0
$out = New-Object System.Collections.Generic.List[string]

foreach ($d in $dirs) {
  $md = Join-Path $d.FullName "SKILL.md"
  if (-not (Test-Path $md)) {
    $out.Add("X  " + $d.Name + "  missing SKILL.md")
    $bad++
    continue
  }
  $head = Get-Content $md -TotalCount 10 -Encoding UTF8
  $nameLine = $head | Where-Object { $_ -match "^name:\s*\S" } | Select-Object -First 1
  $descLine = $head | Where-Object { $_ -match "^description:\s*\S" } | Select-Object -First 1
  $files = (Get-ChildItem $d.FullName -Recurse -File | Measure-Object).Count
  if (-not $nameLine -or -not $descLine) {
    $out.Add("X  " + $d.Name + "  frontmatter missing name or description")
    $bad++
    continue
  }
  $declared = ($nameLine -replace "^name:\s*", "").Trim()
  if ($declared -ne $d.Name) {
    $out.Add("!  " + $d.Name + "  name=" + $declared + " does not match folder name")
  } else {
    $out.Add("OK " + $d.Name + "  (" + $files + " files)")
  }
}

$out | ForEach-Object { Write-Host $_ }
Write-Host ""
if ($bad -gt 0) {
  Write-Host ("FAILED: " + $bad + " skill(s)") -ForegroundColor Red
  exit 2
}
Write-Host "All checks passed." -ForegroundColor Green
