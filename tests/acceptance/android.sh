#!/usr/bin/env bash
set -euo pipefail
package=it.cryopg.fontslab
apk=android/app/build/outputs/apk/debug/app-debug.apk
if adb shell pm path "$package" | grep -q '^package:'; then echo "Existing app"; exit 1; fi
trap 'adb uninstall "$package" >/dev/null || true' EXIT
adb install "$apk"
adb shell am start -W -n "$package/.MainActivity" | tee /tmp/fontslab-launch.log
grep -q 'Status: ok' /tmp/fontslab-launch.log
adb shell pidof "$package" | grep -E '[0-9]+'
adb uninstall "$package" | grep -Fx Success
if adb shell pm path "$package" | grep -q '^package:'; then exit 1; fi
trap - EXIT
echo "Android emulator install, activity launch and uninstall passed"
