#!/usr/bin/env bash
set -euo pipefail
test "${GITHUB_ACTIONS:-}" = true
work=$(mktemp -d)
package=""
cleanup(){ if [[ -n "$package" ]] && dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null | grep -qx installed; then sudo dpkg --purge "$package"; fi; rm -rf "$work"; }
trap cleanup EXIT
family=$(python tests/acceptance/fixture.py "$work/test.ttf")
printf 'Original generated QA fixture; for this test only.\n' > "$work/LICENSE.txt"
python installers/build_native.py deb "$work/test.ttf" "$work/LICENSE.txt" "$work/font.deb" --confirm-redistribution
candidate=$(dpkg-deb -f "$work/font.deb" Package)
if dpkg-query -W "$candidate" >/dev/null 2>&1; then echo "Package already exists"; exit 1; fi
package=$candidate
sudo dpkg -i "$work/font.deb"
dpkg-query -W -f='${db:Status-Status}' "$package" | grep -qx installed
font=$(dpkg -L "$package" | grep '\.ttf$')
cmp "$work/test.ttf" "$font"
sudo fc-cache -f
fc-list -f '%{family}\n' | grep -Fx "$family"
sudo dpkg --purge "$package"
test ! -e "$font"
sudo fc-cache -f
if fc-list -f '%{family}\n' | grep -Fx "$family"; then exit 1; fi
package=""
echo "DEB install, checksum, discovery and purge passed"
