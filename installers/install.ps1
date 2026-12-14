param([Parameter(Mandatory=$true)][string]$Font)
$ErrorActionPreference = 'Stop'
python (Join-Path $PSScriptRoot '../fontslab.py') install $Font
exit $LASTEXITCODE
