# kogaion installer for Windows. Runs the lab inside WSL2 (Ubuntu), which is where the
# solvers, Lean and GAP build. Run in PowerShell:
#   irm https://raw.githubusercontent.com/TRBF/kogaion/main/install.ps1 | iex
# Re-run after a reboot if WSL had to be installed first.
$ErrorActionPreference = "Stop"

function Say($m) { Write-Host "`n$m" -ForegroundColor White }

$wsl = Get-Command wsl.exe -ErrorAction SilentlyContinue
if (-not $wsl) {
  Say "WSL is not available. Install it from an elevated PowerShell with:  wsl --install -d Ubuntu"
  Say "Then reboot and run this installer again."
  exit 1
}

$distros = (& wsl.exe -l -q 2>$null | ForEach-Object { $_ -replace "`0", "" } | Where-Object { $_.Trim() -ne "" })
if (-not $distros) {
  Say "No Linux distribution found. Installing Ubuntu into WSL (this needs admin rights and a reboot)."
  & wsl.exe --install -d Ubuntu
  Say "Reboot, open Ubuntu once to create your Linux user, then run this installer again."
  exit 0
}

Say "Installing kogaion inside WSL ($($distros[0]))"
& wsl.exe -e bash -lc "curl -fsSL https://raw.githubusercontent.com/TRBF/kogaion/main/install.sh | bash"
if ($LASTEXITCODE -ne 0) { Say "The Linux installer reported an error (see above)."; exit $LASTEXITCODE }

Say "Done. To use the lab:"
Write-Host "  wsl                         # open the Linux shell"
Write-Host "  cd ~/kogaion"
Write-Host "  claude                      # then /hunt, or /attack ""<your conjecture>"""
Write-Host "  (no claude yet?  npm install -g @anthropic-ai/claude-code   inside WSL)"
