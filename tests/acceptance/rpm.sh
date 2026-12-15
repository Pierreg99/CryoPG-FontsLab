#!/usr/bin/env bash
set -euo pipefail
# Disposable CI container only; never run package changes on the host.
test "${CRYOFONT_DISPOSABLE_RPM_QA:-}" = 1
test "$(id -u)" = 0
test -f /.dockerenv
dnf -y install rpm-build python3 python3-fonttools fontconfig diffutils
work=$(mktemp -d)
package=""
cleanup() {
  if [[ -n "$package" ]] && rpm -q "$package" >/dev/null 2>&1; then rpm -e "$package"; fi
  rm -rf "$work"
}
trap cleanup EXIT
cd /source
family=$(PYTHONPATH=/source python3 tests/acceptance/fixture.py "$work/test.ttf")
printf 'Original generated QA fixture; for this test only.\n' > "$work/LICENSE.txt"
python3 installers/build_native.py rpm "$work/test.ttf" "$work/LICENSE.txt" "$work/font.rpm" --confirm-redistribution
candidate=$(rpm -qp --qf '%{NAME}' "$work/font.rpm")
[[ "$candidate" =~ ^cryofont-[a-f0-9]{24}$ ]]
if rpm -q "$candidate" >/dev/null 2>&1; then echo 'Package already exists'; exit 1; fi
# Local, generated unsigned QA artifact; no production signing claim.
rpm -K --nosignature "$work/font.rpm"
package=$candidate
rpm -i "$work/font.rpm"
rpm -q "$package"
font=$(rpm -ql "$package" | grep '\.ttf$')
license=$(rpm -ql "$package" | grep '/FONT-LICENSE.txt$')
cmp "$work/test.ttf" "$font"
cmp "$work/LICENSE.txt" "$license"
rpm -qf "$font"
rpm -V "$package"
fc-cache -f
fc-list -f '%{family}\n' | grep -Fx "$family"
rpm -e "$package"
if rpm -q "$package"; then exit 1; fi
test ! -e "$font" && test ! -L "$font"
test ! -e "$license" && test ! -L "$license"
fc-cache -f
if fc-list -f '%{family}\n' | grep -Fx "$family"; then exit 1; fi
package=""
echo 'RPM build, digest, install, font/license content, discovery and removal passed'
