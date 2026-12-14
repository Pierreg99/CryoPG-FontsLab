#!/usr/bin/env bash
set -euo pipefail
# Disposable container only, no host package modifications.
pacman -Syu --noconfirm --needed python python-fonttools python-brotli python-build python-installer python-setuptools python-wheel
useradd -m builder
work=/home/builder/work
version=$(sed -n 's/^pkgver=//p' /source/installers/arch/PKGBUILD)
test -n "$version"
mkdir -p "$work/cryopg-fontslab-$version"
cp -R /source/. "$work/cryopg-fontslab-$version/"
rm -rf "$work/cryopg-fontslab-$version/.git"
cd "$work"
tar czf cryopg-fontslab-$version.tar.gz cryopg-fontslab-$version
cp /source/installers/arch/PKGBUILD .
sed -i "s/REPLACE_WITH_VERIFIED_SOURCE_SHA256/$(sha256sum cryopg-fontslab-$version.tar.gz | cut -d' ' -f1)/" PKGBUILD
chown -R builder:builder "$work"
runuser -u builder -- makepkg --noconfirm
pkg=$(find "$work" -maxdepth 1 -name '*.pkg.tar.zst' -print -quit)
test -n "$pkg"
pacman -U --noconfirm "$pkg"
cryofont --help
cryofont-tools --help
cryofont-generate --help
cryofont-security --help
pacman -Q cryopg-fontslab
# Capture the installed, package-owned executable paths before removal.
declare -a installed_paths=()
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  path=$(type -P "$cli")
  test -f "$path"
  pacman -Qo "$path"
  installed_paths+=("$path")
done
pacman -R --noconfirm cryopg-fontslab
# Bash caches paths of executed commands even after their files are removed.
hash -r
if pacman -Q cryopg-fontslab; then
  echo 'Package still registered in pacman database' >&2; exit 1
fi
for path in "${installed_paths[@]}"; do
  if [[ -e "$path" || -L "$path" ]]; then
    echo "Installed executable still present: $path" >&2; exit 1
  fi
done
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  if type -P "$cli"; then
    echo "Executable still discoverable: $cli" >&2; exit 1
  fi
done
echo 'Arch package build, install, CLI smoke and removal passed'
