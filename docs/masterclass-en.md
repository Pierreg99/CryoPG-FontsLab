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
