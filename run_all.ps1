# Usage: .\run_all.ps1 -Zip C:\path\WebTours.zip
param([Parameter(Mandatory)][string]$Zip, [string]$AppDir = "C:\WebTours", [string]$Repo = "webtours-tests")
$ErrorActionPreference = "Stop"; $ProgressPreference = "SilentlyContinue"
Set-Location $PSScriptRoot
function Refresh { $env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User") }
function Need($cmd, $id) { if (-not (Get-Command $cmd -EA SilentlyContinue)) { winget install -e --id $id --accept-source-agreements --accept-package-agreements; Refresh } }
function Check { if ($LASTEXITCODE -ne 0) { throw "Previous command failed" } }

# 1. Tools. Newer Perl breaks this old app, so 5.10.1 is required.
if (-not (Get-Command perl -EA SilentlyContinue)) {
  Invoke-WebRequest https://strawberryperl.com/download/5.10.1.0/strawberry-perl-5.10.1.0.msi -OutFile "$env:TEMP\perl.msi"
  Start-Process msiexec -ArgumentList "/i `"$env:TEMP\perl.msi`" /qn" -Wait -Verb RunAs; Refresh
}
if ((perl -e "print $]") -notlike "5.010*") { Write-Warning "Perl is not 5.10; the app may fail. Uninstall it and rerun." }
Need git Git.Git; Need gh GitHub.cli
python --version 2>$null; if ($LASTEXITCODE -ne 0) { winget install -e --id Python.Python.3.12; Refresh }
foreach ($j in 8,21) { winget install -e --id "EclipseAdoptium.Temurin.$j.JDK" --accept-source-agreements --accept-package-agreements }

# 2. Start Web Tours
if (-not (Test-Path "$AppDir\StartServer.bat")) { Expand-Archive $Zip $AppDir -Force }
Start-Process cmd -ArgumentList "/c StartServer.bat" -WorkingDirectory $AppDir -WindowStyle Minimized
Start-Sleep 5

# 3. Tests and reports (test failures are expected: they are the bugs)
python -m pip install -r requirements.txt; Check
python -m playwright install chromium; Check
python -m pytest --junitxml=results.xml
python tools\build_docs.py; Check

# 4. JIRA + Xray
if (Test-Path .env) { python tools\push_to_jira.py } else { Write-Warning "No .env file: JIRA/Xray skipped" }

# 5. Git + GitHub (private repo)
if (-not (Test-Path .git)) { git init -b main }
if (-not (git config user.name)) { git config user.name "Ghassen"; git config user.email "ghassen@users.noreply.github.com" }
git add .; git commit -m "Web Tours automated tests"
gh auth status 2>$null; if ($LASTEXITCODE -ne 0) { gh auth login --web }
if (-not (git remote)) { gh repo create $Repo --private --source . --push } else { git push -u origin main }

# 6. Jenkins
& .\tools\jenkins.ps1
