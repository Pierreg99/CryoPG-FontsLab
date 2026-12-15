# 100 prioritized phases / 100 priorisierte Phasen

SOURCE = code/docs present; not a passed acceptance test. OPEN = remaining or only partially accepted. VERIFIED = scoped acceptance observed on a recorded historical SHA; not a release-wide certification.

| # | Area | Task | State |
|---|---|---|---|
| 001 | Core | Inventory baseline | SOURCE |
| 002 | Core | CLI entry point | SOURCE |
| 003 | Core | TTF signature | SOURCE |
| 004 | Core | OTF signature | SOURCE |
| 005 | Core | Table bounds | SOURCE |
| 006 | Core | SHA256 | SOURCE |
| 007 | Core | Metadata family/style | SOURCE |
| 008 | Core | Unicode cmap | SOURCE |
| 009 | Core | Variable axis metadata | SOURCE |
| 010 | Core | TTC indexed read | SOURCE |
| 011 | Windows | User font viewer | SOURCE |
| 012 | Windows | PowerShell launcher | SOURCE |
| 013 | Windows | Win11 render test | OPEN |
| 014 | Windows | Win10 render test | OPEN |
| 015 | Windows | Server GUI test | OPEN |
| 016 | Windows | Server Core strategy | OPEN |
| 017 | Windows | Per-user registry installer | VERIFIED |
| 018 | Windows | MSI build | VERIFIED |
| 019 | Windows | EXE build | VERIFIED |
| 020 | Windows | Signed install/remove | OPEN |
| 021 | Linux/BSD | XDG install | SOURCE |
| 022 | Linux/BSD | Hash-bound removal | SOURCE |
| 023 | Linux/BSD | Fontconfig refresh | SOURCE |
| 024 | Linux/BSD | DEB builder | SOURCE |
| 025 | Linux/BSD | RPM builder | SOURCE |
| 026 | Linux/BSD | DEB package acceptance | VERIFIED |
| 027 | Linux/BSD | RPM package acceptance | VERIFIED |
| 028 | Linux/BSD | Arch package | VERIFIED |
| 029 | Linux/BSD | Alpine/Nix packages | VERIFIED |
| 030 | Linux/BSD | BSD package and acceptance | VERIFIED |
| 031 | Apple | macOS user path | SOURCE |
| 032 | Apple | PKG builder | SOURCE |
| 033 | Apple | Profile builder | SOURCE |
| 034 | Apple | SwiftUI example | SOURCE |
| 035 | Apple | macOS Intel test | OPEN |
| 036 | Apple | macOS ARM test | OPEN |
| 037 | Apple | iOS profile test | OPEN |
| 038 | Apple | iPadOS profile test | OPEN |
| 039 | Apple | Watch/TV/Vision app tests | OPEN |
| 040 | Apple | Sign/notarize and remove | OPEN |
| 041 | Mobile | Android resource export | SOURCE |
| 042 | Mobile | Compose example | SOURCE |
| 043 | Mobile | HarmonyOS resource export | SOURCE |
| 044 | Mobile | Android APK project | VERIFIED |
| 045 | Mobile | Android emulator build | VERIFIED |
| 046 | Mobile | Android device test | OPEN |
| 047 | Mobile | HarmonyOS HAP | OPEN |
| 048 | Mobile | ChromeOS test | OPEN |
| 049 | Mobile | OEM font policy | OPEN |
| 050 | Mobile | Mobile accessibility | OPEN |
| 051 | Studio | Local file input | SOURCE |
| 052 | Studio | FontFace preview | SOURCE |
| 053 | Studio | Text and size | SOURCE |
| 054 | Studio | Weight control | SOURCE |
| 055 | Studio | RTL direction | SOURCE |
| 056 | Studio | Reset preview | SOURCE |
| 057 | Studio | Browser smoke test | VERIFIED |
| 058 | Studio | Variable axes UI | VERIFIED |
| 059 | Studio | Font comparison | VERIFIED |
| 060 | Studio | Glyph editor | VERIFIED |
| 061 | Formats | WOFF writer | SOURCE |
| 062 | Formats | WOFF2 writer | SOURCE |
| 063 | Formats | SFNT wrapper read | SOURCE |
| 064 | Formats | Outline mismatch rejection | SOURCE |
| 065 | Formats | Local inventory | SOURCE |
| 066 | Formats | Conversion roundtrip test source | SOURCE |
| 067 | Formats | TTC fixture test | VERIFIED |
| 068 | Formats | Subsetting | VERIFIED |
| 069 | Formats | Font sanitizer | VERIFIED |
| 070 | Formats | Performance benchmarks | VERIFIED |
| 071 | Web/Games | CSS resource export | SOURCE |
| 072 | Web/Games | Unity resource export | SOURCE |
| 073 | Web/Games | Unreal resource export | SOURCE |
| 074 | Web/Games | Godot sample | SOURCE |
| 075 | Web/Games | Container recipe | SOURCE |
| 076 | Web/Games | Embedded staging | SOURCE |
| 077 | Web/Games | Unity build | OPEN |
| 078 | Web/Games | Unreal build | OPEN |
| 079 | Web/Games | Godot render test | OPEN |
| 080 | Web/Games | Embedded rasterizer | OPEN |
| 081 | SDK/Security | Python packaging | SOURCE |
| 082 | SDK/Security | SDK API | SOURCE |
| 083 | SDK/Security | Input size bounds | SOURCE |
| 084 | SDK/Security | No overwrite | SOURCE |
| 085 | SDK/Security | License prompts | SOURCE |
| 086 | SDK/Security | Agent contracts | SOURCE |
| 087 | SDK/Security | Dependency lock and SBOM | OPEN |
| 088 | SDK/Security | Parser isolation | OPEN |
| 089 | SDK/Security | Fuzz tests | OPEN |
| 090 | SDK/Security | Threat model audit | OPEN |
| 091 | Release | DE/EN masterclass | SOURCE |
| 092 | Release | SVG icons | SOURCE |
| 093 | Release | README CTAs | SOURCE |
| 094 | Release | Desktop CI matrix | SOURCE |
| 095 | Release | Wheel artifact workflow | SOURCE |
| 096 | Release | 100 phase ledger | SOURCE |
| 097 | Release | CI success evidence | OPEN |
| 098 | Release | Native signing | OPEN |
| 099 | Release | Device acceptance report | OPEN |
| 100 | Release | Release approval | OPEN |

## v0.3 partial work (not accepted)
18/19 Windows MSI and EXE toolkit recipes; 28 Arch recipe with checksum placeholder; 29 Nix candidate present, Alpine pending; 30 FreeBSD package recipe, tests pending; 44 Android app project; 60 pixel SVG sketcher present, outline/font editing pending; 68 subsetting source; 88 timed subprocess present, OS sandbox pending. Existing phase states preserved until review. See evidence ledger for verified baseline only.

## v0.4 work and evidence
18/19: prior Windows native build job passed and combined artifact exists, individual file inspection unavailable. 44: Android source present, prior build failed on missing sdkmanager; SDK setup correction pending new CI. 60: vector command editing plus TTF generator source; 87: Python SBOM workflow, hash-pinned lock open; 88: Docker isolation candidate, cross-platform sandbox open. Phase states unchanged pending acceptance. See evidence-v04.md.

## v0.5 candidates
057 browser test; 060 drag/keyboard editor, library, import and GPOS kerning; 026/035/036 desktop acceptance workflows; 045 emulator smoke; 028/029/030 native package test recipes. All new acceptance gates require exact SHA results. Prior PR #4 MSI/EXE/APK build success and macOS pending recorded in evidence-v05.md. Phase states unchanged until review.

## v0.6 candidate work
057 automatic studio workflow push trigger; 058 SFNT fvar axis discovery; 059 two-font comparison; 060 outline undo/redo and local project persistence; 020 MSI toolkit install/remove test chained after browser. 045/028/029/030 remain manual target acceptance, not executed. Prior macOS queue and absent studio runs recorded in evidence-v06.md. No phase promoted without evidence.

057 browser routing and regression tests; 058 SFNT fvar controls; 059 dual preview; 060 outline undo/redo and local project storage; 020/045 native acceptance routing; 091 bilingual studio exercises. Existing states preserved until evidence review. See evidence-v06.md.

## v0.7 work wave
026 DEB installation/removal accepted on v0.6 conflict-resolution SHA; 057 Chromium accepted on that SHA; 020 MSI unsigned toolkit install/uninstall accepted on ed15cd3 (not full signed/transaction rollback). New WOFF2 manifest and project history pending current SHA tests. 045 Android first staged acceptance; 028/029/030 remain open. See evidence-v07.md.

## Evidence reconciliation (historical scoped gates)
- 018: Windows MSI artifact build.
- 019: Windows EXE artifact build.
- 026: DEB install/discovery/purge.
- 028: Arch install and four CLI/removal checks.
- 029: Nix isolated profile and Alpine signed test package.
- 044: Android debug APK built.
- 045: Android API 35 emulator install/start/remove.
- 057: Chromium browser regression.
- 058: SFNT axes and WOFF2 sidecar UI.
- 059: two-font browser comparison.
- 060: glyph editor, kerning, library and project history browser tests.
- 068: subsetting regression.
Windows native builds: v0.4 PR #4 native run 49398987728; DEB/Chromium/WOFF2/history: PR #9 run 49417177905; Android: 49417177824; Arch: 49418366592; Nix: 49418554200; Alpine: 49419037376; subsetting: Nix installCheckPhase. See evidence-v07.md and prior evidence. 020 signed install/remove, 030 FreeBSD, 087 full lock/SBOM, 088 comprehensive isolation, 097 complete CI, 098 signing, 099 hardware and 100 release approval remain open. No version release inferred.

FreeBSD historical phase 030: native generated font PKG accepted in run 49420766643 job 152120274588. Toolkit 0.7.0 candidate revalidation is separate.

## Format wave candidates
067 indexed TTC regression, 069 native OTS integration, 070 bounded synthetic benchmark implemented; acceptance pending exact-SHA tests. 089 malformed truncation smoke cases do not constitute full fuzzing. All previously accepted historical gates preserved.

## Security wave 087-A
067, 069 and 070 reconciled from PR #14 a94672d8b441dd0fee898ec89d78a2cef1cc6524 Ubuntu jobs 152130541058 and 152130572702: real TTC, native OTS and five-iteration synthetic benchmark. 087 runtime Linux/Python 3.12 wheel lock generation and offline replay candidate; actual lock artifact and committed-lock replay needed. Build/tool/OS dependencies and broader SBOM remain open. 088–090 not promoted.

## Security wave 087-B / 088–090 candidates
087-A actual wheel lock artifact verified; commit exact Linux runtime hash lock, immutable replay pending. 088 live Docker UID/cgroup/network/readonly/capability/timeout/output probes; 089 deterministic 36-case structural / 8-case isolated mutation smoke; 090 internal threat model. All four phase rows remain OPEN until scope-specific acceptance and remaining requirements are reconciled. No full-security claims.

## Security checkpoint and desktop wave
PR #15 a0a59eda28fc1b35509a259eb320872d299e2689: both immutable Linux runtime lock replays and both real Docker policy/fuzz jobs passed. 087 runtime lock/SBOM scoped verified, 088 Linux metadata isolation scoped verified, 089 bounded deterministic mutation smoke scoped verified; retain OPEN rows because build/native dependencies, other processing paths and coverage-guided fuzzing remain outstanding. 090 internal threat review exists; independent audit outstanding. Phase 027 RPM generated font install/discovery/removal candidate now staged. No promotion until actual receipt. Historical 16 VERIFIED/54 SOURCE/30 OPEN preserved.

## Native desktop wave
027 verified on 47ca748 job 152140162174 (Fedora 43 generated unsigned font RPM). 017 opt-in Windows HKCU TTF registration, fresh-process GDI glyph bitmap and failure-injection rollback candidate. Exact CI receipt required. Windows Server hosted runner does not prove Windows 10/11 desktop or Server Core compatibility; 013–017/020 remain open pending appropriate scopes. 035–040 remain gated on available macOS/device runners and approvals.

## Windows ownership follow-up
017 scoped VERIFIED on 7d52287 job 152141814607, Windows Server 2025 Datacenter, HKCU TTF install and GDI render, injected install/remove rollback and absence. Ownership receipt, conflict checks, process persistence and conservative interrupted-receipt recovery candidates added. Actual logon/reboot, Win10/11, Server Core and production signing remain open. 18 VERIFIED / 54 SOURCE / 28 OPEN.

## Build security candidate
PR #18 ownership receipt and process persistence verified; phase 017 preserved. 087 build backend hash replay, separate build SBOM and two clean wheel comparisons added. 089 Python line-transition coverage-guided campaign and deterministic replay candidate. These rows remain OPEN pending actual receipts and broader scope. 088 metadata policy and historical bounded fuzz receipts preserved. 090 independent audit open.
