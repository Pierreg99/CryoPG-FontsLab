$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') { throw 'Disposable CI only' }
$path = Join-Path $env:LOCALAPPDATA 'CryoPG FontsLab/cryofont.exe'
if (Test-Path $path) { throw 'Existing installation' }
$msi = (Resolve-Path 'dist/FontsLab-x64.msi').Path
function Invoke-Msi($mode) {
  $p = Start-Process msiexec.exe -ArgumentList "$mode `"$msi`" /qn /norestart" -Wait -PassThru
  if ($p.ExitCode -ne 0) { throw "msiexec $mode returned $($p.ExitCode)" }
}
try {
  Invoke-Msi '/i'
  if (!(Test-Path $path)) { throw 'Missing installed CLI' }
  & $path --help
  if ($LASTEXITCODE -ne 0) { throw 'Installed CLI failed' }
} finally {
  if (Test-Path $path) { Invoke-Msi '/x' }
}
if (Test-Path $path) { throw 'Uninstall left CLI' }
Write-Host 'MSI toolkit install/CLI smoke/uninstall passed'
