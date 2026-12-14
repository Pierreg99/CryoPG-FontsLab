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

## Studio practice (v0.6)
1. Load two original TTF/OTF files into Studio A and B, choose shared specimen, size and direction. Variable axes appear for uncompressed SFNT fonts with fvar. WOFF/WOFF2 preview has no automatic axis detection.
2. Draw original contours in Vector Studio, move handles, undo/redo path edits. Save glyphs and set kerning pairs. History applies to the current path, not all project operations.
3. Save locally, reload and restore. Export JSON; clearing browser data can remove local projects. Font binaries are not stored. Keep JSON backups.
4. Run `cryofont-generate font-project.json original.ttf --confirm-original`; inspect with `cryofont-tools metadata original.ttf`. Validate GPOS kerning with a test font.
5. Run `node tests/test_axes.cjs`, `python -m unittest discover -s tests -v`, install Playwright and run `python tests/browser/test_vector.py` and `python tests/browser/test_compare.py`. Acceptance requires actual logs, not test files alone.
6. Run [platform acceptance](platform-acceptance.md) one target at a time on isolated hosts. Record build, installation, removal, device and signing separately.
7. Release gate: review license, SBOM, parser risk, native signatures, rollback and exact-commit evidence. No publication without approval.
