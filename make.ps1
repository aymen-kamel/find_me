# Équivalent Windows du Makefile : .\make.ps1 <cible>   (ex. .\make.ps1 up)
param([Parameter(Position = 0)][string]$Target = "help")

# "Continue" et non "Stop" : Windows PowerShell 5.1 traite la sortie stderr des outils
# (progression de docker, npm…) comme une erreur. On se fie uniquement à $LASTEXITCODE.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot

# uv : celui du PATH, sinon le module installé avec pip.
if (Get-Command uv -ErrorAction SilentlyContinue) { $UvCmd = @("uv") } else { $UvCmd = @("py", "-3.11", "-m", "uv") }
$Compose = @("docker", "compose", "-f", "infra/docker-compose.yml", "--env-file", ".env")

function Invoke-Step([string[]]$Cmd) {
    Write-Host "> $($Cmd -join ' ')" -ForegroundColor DarkGray
    $exe, $rest = $Cmd
    & $exe @rest
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
function Invoke-Uv([string[]]$Args_) { Invoke-Step ($UvCmd + $Args_) }
function Invoke-Web([string[]]$Args_) { Invoke-Step (@("npm", "--prefix", "apps/web") + $Args_) }
function Initialize-Env { if (-not (Test-Path .env)) { Copy-Item .env.example .env } }

switch ($Target) {
    "install" { Invoke-Uv @("sync"); Invoke-Web @("ci") }
    "models" { Invoke-Uv @("run", "python", "scripts/download_models.py") }
    "up" { Initialize-Env; Invoke-Step ($Compose + @("up", "-d", "--build", "--wait")) }
    "down" { Invoke-Step ($Compose + @("down")) }
    "logs" { Invoke-Step ($Compose + @("logs", "-f")) }
    "migrate" { Write-Host "Pas encore de migrations : Alembic arrive à l'étape 7." }
    "test" { Invoke-Uv @("run", "pytest"); Invoke-Web @("test") }
    "test-unit" { Invoke-Uv @("run", "pytest", "-m", "not integration"); Invoke-Web @("test") }
    "lint" {
        Invoke-Uv @("run", "ruff", "check", ".")
        Invoke-Uv @("run", "ruff", "format", "--check", ".")
        Invoke-Uv @("run", "mypy")
        Invoke-Web @("run", "lint")
        Invoke-Web @("run", "typecheck")
    }
    "e2e" { Write-Host "Pas encore de tests e2e : Playwright arrive à l'étape 10." }
    "bench" { Invoke-Uv @("run", "python", "benchmark/run.py") }
    default {
        Write-Host "Cibles : install, models, up, down, logs, migrate, test, test-unit, lint, e2e, bench"
    }
}
