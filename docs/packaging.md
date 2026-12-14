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
