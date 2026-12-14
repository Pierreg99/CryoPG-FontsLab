# Installer entry points

- Linux/macOS/BSD: `sh installers/install.sh FONT.ttf`
- Windows: `powershell -File installers/install.ps1 FONT.ttf` (opens font viewer; confirm Install).
- Removal: `python fontslab.py remove FONT.ttf` on Unix; Windows Settings on Windows.
- Other platforms: see [matrix](../docs/platforms.md) and `python fontslab.py export --help`.

No elevated permissions, root tools, registry bypasses or binary packages are shipped.

New unsigned DEB/RPM/PKG and Apple profile builders: see [packaging guide](../docs/packaging.md). No released binaries.
