# Copy every skill in skills/ into the skill directories of the selected agents (offline, no network).
# Usage:
#   powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1
#   powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -Agents claude,codex
#   powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -ProjectRoot E:\path\to\repo
#   powershell -ExecutionPolicy Bypass -File .\tools\setup.ps1 -DryRun
param(
  [string[]]$Agents = @("claude", "codex", "trae", "dsh"),
  [string]$ProjectRoot = "",
  [switch]$DryRun
)

$root = Split-Path -Parent $PSScriptRoot
$skillsDir = Join-Path $root "skills"
$skills = Get-ChildItem $skillsDir -Directory -ErrorAction SilentlyContinue |
  Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") }

if (-not $skills) {
  Write-Host "No skill folders with SKILL.md under skills/. Run fetch-upstream.ps1 first." -ForegroundColor Yellow
  exit 1
}

$userDirs = @{
  claude = Join-Path $env:USERPROFILE ".claude\skills"
  codex  = Join-Path $env:USERPROFILE ".agents\skills"
  trae   = Join-Path $env:USERPROFILE ".trae\skills"
  dsh    = Join-Path $env:USERPROFILE ".dsh\skills"
}
$projectSub = @{ claude = ".claude"; codex = ".agents"; trae = ".trae"; dsh = ".dsh" }

$targets = @()
foreach ($a in $Agents) {
  if (-not $userDirs.ContainsKey($a)) {
    Write-Host ("skip unknown agent: " + $a) -ForegroundColor Yellow
    continue
  }
  $targets += [pscustomobject]@{ Agent = $a; Dir = $userDirs[$a] }
  if ($ProjectRoot) {
    $targets += [pscustomobject]@{ Agent = $a; Dir = (Join-Path $ProjectRoot ($projectSub[$a] + "\skills")) }
  }
}

$fail = 0
foreach ($t in $targets) {
  foreach ($s in $skills) {
    $dest = Join-Path $t.Dir $s.Name
    if ($DryRun) {
      Write-Host ("[dry] " + $t.Agent + "  " + $s.Name + " -> " + $dest)
      continue
    }
    New-Item -ItemType Directory -Path $t.Dir -Force | Out-Null
    & robocopy $s.FullName $dest /E /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -le 7) {
      Write-Host ("OK   " + $t.Agent + "  " + $s.Name + " -> " + $dest) -ForegroundColor Green
    } else {
      Write-Host ("FAIL " + $t.Agent + "  " + $s.Name + " (robocopy " + $LASTEXITCODE + ")") -ForegroundColor Red
      $fail++
    }
  }
}

Write-Host ""
if ($DryRun) {
  Write-Host "Dry run finished, nothing written."
} elseif ($fail -eq 0) {
  Write-Host "Done. Restart the agent to pick up new skills." -ForegroundColor Green
} else {
  Write-Host ("FAILED: " + $fail + " target(s)") -ForegroundColor Red
  exit 2
}
