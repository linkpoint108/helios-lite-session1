param(
  [string]$Proj = "$env:USERPROFILE\Documents\helios-lite-session1\agent_hub"
)
$ErrorActionPreference = "Stop"
Set-Location $Proj

# Ensure venv exists
$venv = ".venv-agent311"
if (-not (Test-Path "$venv\Scripts\python.exe")) {
  throw "Missing $venv. Activate or create it before running."
}

# Activate venv and run pipeline
. "$venv\Scripts\Activate.ps1"
$env:PYTHONIOENCODING = "utf-8"
$env:HELIOS_INPUT = "$Proj\data\data_probe.csv"   # change if needed
$env:HELIOS_WINDOW = "20"
$env:HELIOS_Z = "2.0"

python -m helios.pipeline
