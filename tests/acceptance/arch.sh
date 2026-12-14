#!/usr/bin/env bash
set -euo pipefail
# Disposable container only, no host package modifications.
pacman -Syu --noconfirm --needed python python-fonttools python-brotli python-build python-installer python-setuptools python-wheel
useradd -m builder
work=/home/builder/work
mkdir -p "$work/cryopg-fontslab-0.5.0"
cp -R /source/. "$work/cryopg-fontslab-0.5.0/"
rm -rf "$work/cryopg-fontslab-0.5.0/.git"
cd "$work"
tar czf cryopg-fontslab-0.5.0.tar.gz cryopg-fontslab-0.5.0
cp /source/installers/arch/PKGBUILD .
sed -i "s/REPLACE_WITH_VERIFIED_SOURCE_SHA256/$(sha256sum cryopg-fontslab-0.5.0.tar.gz | cut -d' ' -f1)/" PKGBUILD
chown -R builder:builder "$work"
runuser -u builder -- makepkg --noconfirm
pkg=$(find "$work" -maxdepth 1 -name '*.pkg.tar.zst' -print -quit)
test -n "$pkg"
pacman -U --noconfirm "$pkg"
cryofont --help
pacman -R --noconfirm cryopg-fontslab
! command -v cryofont
