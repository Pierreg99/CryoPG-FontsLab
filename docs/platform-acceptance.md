# Platform acceptance / Plattformabnahme
- Studio: drag anchors/control points, keyboard arrows, library save/load/delete, bounded transactional JSON import, pair kerning and JSON export; generate a new TTF with GPOS kern feature.
- Browser: install Playwright + Chromium, run tests/browser/test_vector.py. No external fonts or network in the test page.
- Desktop: automated per-user installation/discovery/removal on disposable Linux/macOS runners; Debian package install/discovery/purge. macOS runner availability and CoreText registration must be proven.
- Manual workflow Native platform acceptance (one target per dispatch): Windows installs/removes CLI via MSI, Android emulator installs/launches/removes debug app, Arch and Alpine build/install/remove toolkit packages in disposable containers, Nix builds and runs CLI, FreeBSD builds/installs/removes a generated font package in a disposable VM. Nix store garbage collection not performed. These do not prove system-wide Windows font registration or physical Android-device behavior.
- Recipes and third-party CI actions require review and successful execution. No public package release; project license still unresolved. No test status may be promoted without exact-commit evidence. Use only disposable test hosts. / Nur isolierte Testsysteme verwenden.

## v0.6 routing
Chromium checks also run in existing Ubuntu PR CI; MSI install/remove and Android emulator smoke run in existing native build workflow. Manual platform jobs remain for Arch, Nix, Alpine and FreeBSD. This is test routing, not evidence of success.

## Sequential native wave
Android API 35 emulator acceptance passed on PR #9 head 90f96c1. The next push-triggered target is Arch only; manual dispatch remains available for other targets. The Arch test builds a package with a locally generated source checksum, installs it inside a disposable container, checks the four CLI entrypoints and removes the package. This is not a signed public package release.

## RPM acceptance (phase 027)
Staged Fedora 43 disposable-container test builds a locally generated original font RPM, checks RPM digests (not production signature), installs, verifies package ownership and font/license bytes, refreshes fontconfig, removes and checks discovery and package/file absence. No host package changes. Actual success requires the exact CI receipt.

## Windows user font candidate
`cryofont install-user original.ttf --confirm` and `cryofont remove-user original.ttf --confirm` are explicit TTF-only Windows user operations. Preserve old `install` viewer behavior. HKCU font key, LocalAppData font directory, hash-bound filename and no overwrite. New CI generates an original font, verifies fresh-process GDI glyph rasterization, injects registration and file deletion failures to check rollback, and verifies registry/file removal. No HKLM changes or automatic elevation. A hosted Windows Server runner is not evidence for Windows 10/11 or physical devices. Not production signing or MSI transaction rollback.

## Windows ownership receipt (candidate)
`cryofont status-user original.ttf` reports absent/owned/interrupted/conflict without writes. `cryofont recover-user original.ttf --confirm` clears an interrupted receipt only when target file and registration are absent and no conflicting references exist; otherwise manual review. Install persists a matching receipt before changes; remove requires installed receipt and exact file/registry ownership. Earlier registrations without a receipt require Windows Settings removal and explicit reinstall; never auto-adopt. Test installs in a separate process and checks durable registry/file/receipt and fresh-process GDI; no logoff/reboot proof. Same-user concurrent mutation is not fully serialized.
