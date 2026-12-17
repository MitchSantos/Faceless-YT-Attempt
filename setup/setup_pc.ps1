# One-time setup of the Cubópolis pipeline on Windows (run in PowerShell from the repo root):
#   powershell -ExecutionPolicy Bypass -File setup\setup_pc.ps1
# Safe to re-run: every step checks before it changes anything.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
function Ok($m)   { Write-Host "  OK   $m" -ForegroundColor Green }
function Warn($m) { Write-Host "  !!   $m" -ForegroundColor Yellow; $script:Problems += $m }
$Problems = @()

Write-Host "`n[1/6] Python 3.13"
$py = $null
try { $v = & py -3.13 -c "import sys; print(sys.version)" 2>$null; if ($LASTEXITCODE -eq 0) { $py = "py -3.13"; Ok "Python $v" } } catch {}
if (-not $py) {
  Write-Host "  installing Python 3.13 with winget..."
  winget install -e --id Python.Python.3.13 --accept-package-agreements --accept-source-agreements
  Warn "Python 3.13 was just installed: close this window, open a new PowerShell and run this script again."
  exit 1
}

Write-Host "`n[2/6] virtual environment + packages (bpy is ~400 MB, first time takes a while)"
if (-not (Test-Path ".venv\Scripts\python.exe")) { & py -3.13 -m venv .venv }
$VPy = Join-Path $Root ".venv\Scripts\python.exe"
& $VPy -m pip install --upgrade pip -q
& $VPy -m pip install -r requirements.txt -q
if ($LASTEXITCODE -ne 0) { Warn "pip install failed"; exit 1 }
Ok (& $VPy -c "import bpy, PIL; print('bpy', bpy.app.version_string, '+ pillow', PIL.__version__)")

Write-Host "`n[3/6] ffmpeg (with libass, for captions)"
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  winget install -e --id Gyan.FFmpeg --accept-package-agreements --accept-source-agreements
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
if (Get-Command ffmpeg -ErrorAction SilentlyContinue) {
  if ((& ffmpeg -hide_banner -filters 2>$null | Select-String " subtitles ")) { Ok "ffmpeg with subtitles filter" }
  else { Warn "ffmpeg has no libass/subtitles filter: install the Gyan.FFmpeg build" }
} else { Warn "ffmpeg not on PATH: open a new PowerShell after the winget install and re-run" }

Write-Host "`n[4/6] Claude Code CLI (writers and reviewers)"
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
  Write-Host "  installing Claude Code..."
  irm https://claude.ai/install.ps1 | iex
}
if (Get-Command claude -ErrorAction SilentlyContinue) {
  $r = & claude -p "Reply with just: ok" --tools "" 2>&1
  if ("$r" -match "ok") { Ok "claude CLI answers" } else { Warn "claude CLI did not answer: run 'claude' once and log in, then re-run. Output: $r" }
} else { Warn "claude CLI not found after install: open a new PowerShell and re-run" }

Write-Host "`n[5/6] ElevenLabs key"
$key = [Environment]::GetEnvironmentVariable("ELEVENLABS_API_KEY", "User")
if (-not $key) {
  $sec = Read-Host "  Paste your ElevenLabs API key (stored as a user environment variable, never in the repo)" -AsSecureString
  $key = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))
  if ($key) { [Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", $key, "User") }
}
if ($key) {
  try {
    $u = Invoke-RestMethod -Uri "https://api.elevenlabs.io/v1/user/subscription" -Headers @{ "xi-api-key" = $key }
    Ok "ElevenLabs: $($u.tier), $($u.character_count)/$($u.character_limit) characters used"
  } catch { Warn "ElevenLabs rejected the key: $($_.Exception.Message)" }
} else { Warn "no ElevenLabs key: voices will fail" }

Write-Host "`n[6/6] GPU render smoke test"
New-Item -ItemType Directory -Force logs | Out-Null
$env:PYTHONUTF8 = "1"
$tl = "episodes\o-bop-n-o-deixa-ningu-m-passar\timeline.json"
$t = Measure-Command { & $VPy tools\animation\director.py $tl --preview logs\smoke --res 1080x1920 --samples 48 --device gpu | Select-String "director\]" | ForEach-Object { Write-Host "  $_" } }
if ($LASTEXITCODE -eq 0) { Ok ("GPU preview stills in logs\smoke ({0:N0}s); open one to eyeball it" -f $t.TotalSeconds) }
else { Warn "GPU render failed: update the NVIDIA driver (Studio or Game Ready, 2025 or newer) and re-run" }

Write-Host ""
if ($Problems.Count -eq 0) { Write-Host "All good. Next: setup\run_overnight.bat" -ForegroundColor Green }
else { Write-Host "Fix these, then re-run:" -ForegroundColor Yellow; $Problems | ForEach-Object { Write-Host "  - $_" } }
