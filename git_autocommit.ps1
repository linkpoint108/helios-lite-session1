param(
    [string]$msg = "Auto-commit"
)

$ErrorActionPreference = "Stop"
$proj = "C:\Users\BenPlunkett\Documents\helios-lite-session1\agent_hub"
Set-Location $proj

# Ensure we're inside a git repo
git rev-parse --is-inside-work-tree *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Not a git repo. Skipping commit."
    exit 0
}

# Skip if nothing changed
$dirty = git status --porcelain
if (-not $dirty) {
    Write-Host "No changes to commit."
    exit 0
}

git add -A
$time = Get-Date -Format "yyyy-MM-ddTHH:mm:ssK"
git commit -m "$msg :: $time"
exit $LASTEXITCODE
