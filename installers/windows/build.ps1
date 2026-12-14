$ErrorActionPreference = 'Stop'
Set-Location (Join-Path $PSScriptRoot '../..')
python -m pip install . 'pyinstaller>=6.11,<7'
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
python -m PyInstaller --clean --noconfirm --onefile --name cryofont fontslab.py
if ($LASTEXITCODE -ne 0) { throw 'EXE build failed' }
& .\dist\cryofont.exe --help
if ($LASTEXITCODE -ne 0) { throw 'EXE smoke test failed' }
wix build -arch x64 installers/windows/FontsLab.wxs -o dist/FontsLab-x64.msi
if ($LASTEXITCODE -ne 0) { throw 'MSI build failed' }
