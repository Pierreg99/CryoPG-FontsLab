# Native font packages / Native Schriftpakete

Use a trusted local font and the actual license. These builders are unsigned, do not install automatically and have not yet been accepted on real devices.

- Debian: `python installers/build_native.py deb font.ttf LICENSE.txt font.deb --confirm-redistribution` (Linux with dpkg-deb).
- RPM: same command with rpm and font.rpm (Linux with rpmbuild).
- macOS: same command with pkg and font.pkg (macOS with pkgbuild). Package installs into /Library/Fonts; user approves installation. Before deployment define and test removal; no automatic receipt deletion.
- Apple device profile: `python installers/apple_profile.py font.ttf font.mobileconfig --confirm-license`. Review the unsigned profile before any installation; platform support and management policy vary.
- Windows: existing PowerShell entry point requires user confirmation; MSI/EXE packaging remains open.
- Arch, Nix, Alpine, BSD: current Unix user installer; native package recipes pending.
- Android/HarmonyOS: resources only; full APK/HAP builds pending.
- Web and engines: resources and examples, not system installers.
- Debian/RPM removal: use the native package manager with the generated cryofont package name; confirm package ownership first.

Sources: [Apple font payload](https://developer.apple.com/documentation/devicemanagement/font), [fontTools](https://fonttools.readthedocs.io/en/latest/ttLib/ttFont.html).

## v0.3 candidates
Windows x64: Python 3.12, WiX 4/5, run installers/windows/build.ps1; EXE/MSI installs CLI only; user-confirmed font viewer, remove CLI via Apps & Features. Android: see [APK project](../android/README.md). Arch: [PKGBUILD](../installers/arch/PKGBUILD) requires an audited local archive and verified SHA256, replace placeholder before makepkg. Nix: `nix-build installers/nix/default.nix` (pin nixpkgs for reproducibility). FreeBSD: `python3 installers/freebsd/build_pkg.py font.ttf LICENSE.txt font.pkg --confirm-redistribution` requires pkg. These are unverified candidate recipes, not released packages. Do not redistribute until licensing is resolved.
