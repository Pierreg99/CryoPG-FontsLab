# Platform support matrix

| Platform | Foundation | Future native packaging / acceptance |
|---|---|---|
| Windows desktop/server | PowerShell + user-confirmed font viewer | Signed MSI/EXE; Server GUI only, test Server Core separately |
| macOS Intel/ARM | User Fonts directory | Signed/notarized PKG; Font Book rendering |
| Debian/Ubuntu/Raspberry Pi OS | Shell + XDG/Fontconfig | DEB; x64/ARM64 |
| Fedora/RHEL/openSUSE | Shell + XDG/Fontconfig | RPM |
| Arch/Manjaro/SteamOS | Shell + XDG/Fontconfig | PKGBUILD |
| Alpine | Shell + XDG/Fontconfig when installed | APK package |
| NixOS | Shell + XDG/Fontconfig when enabled | Nix derivation |
| FreeBSD/OpenBSD/NetBSD/DragonFly | Shell + XDG/Fontconfig when configured | Native package and device tests |
| Android | res/font staging | Android Studio app and APK; no root |
| iOS/iPadOS/watchOS/tvOS/visionOS | Fonts staging | Xcode resources; user-font entitlement where supported |
| HarmonyOS | rawfile staging | DevEco integration |
| ChromeOS | Resource staging; Linux container may use Linux route | Device acceptance |
| Web/PWA | CSS + TTF/OTF export | WOFF2, browser tests |
| Docker | Resource staging | Image recipe with Fontconfig |
| Unity/Unreal/Godot | Resource staging | Native import and rendering tests |
| Embedded/RTOS | Source font staging | Rasterization, memory budgets and target builds |

Every target needs real-device or runner acceptance. Export does not install a system font or create an app package.

Official references: [Android resources](https://developer.android.com/guide/topics/resources/font-resource), [Apple custom fonts](https://developer.apple.com/documentation/xcode/configuring-custom-fonts/), [Microsoft font installation](https://learn.microsoft.com/en-us/windows/win32/gdi/font-installation-and-deletion).

## Development update
Unsigned DEB/RPM/PKG build scripts and Apple font-profile generation now exist; see [native packaging](packaging.md). Device verification remains pending.
