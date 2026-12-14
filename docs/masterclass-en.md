# Font Engineering Masterclass (EN)

| Module | Exercise | Acceptance |
|---|---|---|
| Core | Inspect TTF/OTF with cryofont | Record hash and format |
| Metadata | Run cryofont-tools metadata | Review family, cmap, axes |
| Conversion | Convert a licensed TTF into WOFF2 | Reopen and compare metadata |
| Library | Inventory a local directory | Review errors and duplicates by hash |
| Typography | Open studio/index.html, compare scripts and weight | Record fallback behavior |
| Installer | Use desktop entry point | Observe install, restart, render, remove |
| Native packaging | Build a local DEB, RPM or PKG | Inspect contents; install only in test environment |
| Apple | Generate unsigned mobileconfig | Review payload; device acceptance required |
| Mobile | Adapt Android and SwiftUI examples | Build in target SDK and test a device |
| Games | Adapt Godot sample | Compare glyph coverage |
| Web | Export font plus CSS | Test browser rendering, licensing and loading |
| Release | Run CI, review dependencies and licenses | Require green checks, signatures and rollback |

Only use trusted fonts; font parsing is not a security sandbox. No automatic elevation, signing or distribution. Do not equate packaging with successful installation.

## Studio and acceptance laboratory
1. Install with `python -m pip install .`; run `python -m unittest discover -s tests -v` and `node tests/test_font_axes.js`. Record SHA and versions.
2. Inspect a licensed variable TTF/OTF with `cryofont-tools metadata font.ttf`. Load fonts A/B locally in Studio, adjust fvar sliders, compare shared text. WOFF/WOFF2 preview only; check fallback.
3. Draw closed M/L/Q/C/Z contours, drag or keyboard-adjust points, save Unicode glyphs and pair kerning. Undo/redo tracks committed edits (50 snapshots). Save local project explicitly; reload and restore; export JSON as portable backup. Font binaries are not stored.
4. Generate original TTF: `cryofont-generate project.json original.ttf --confirm-original`. Inspect cmap, metrics and GPOS; render a sample. No production typography claim without shaping and hinting tests.
5. Install Playwright and Chromium, execute tests/browser/test_vector.py and tests/browser/test_studio.py; require real interaction assertions.
6. Use disposable CI runners for font installation and Debian purge. Windows MSI installs toolkit, not system fonts. Android emulator proves install/launch/remove only; test SAF and actual devices separately. Arch/Nix/Alpine/FreeBSD require individual target receipts.
7. Review [security](security.md), [platform acceptance](platform-acceptance.md), [phase ledger](phases.md) and [evidence](evidence-v06.md). Docker isolation is bounded, not a safety guarantee. SBOM is not a vulnerability scan or reproducible lock. Release only with approved licensing, signing, rollback and target evidence.
