#!/bin/sh
set -eu
# Disposable container only.
apk add --no-cache alpine-sdk python3 py3-fonttools py3-brotli py3-build py3-installer py3-setuptools py3-wheel
adduser -D builder
addgroup builder abuild
work=/home/builder/work
mkdir -p "$work/cryopg-fontslab-0.6.0"
cp -R /source/. "$work/cryopg-fontslab-0.6.0/"
rm -rf "$work/cryopg-fontslab-0.6.0/.git"
cd "$work"
tar czf cryopg-fontslab-0.6.0.tar.gz cryopg-fontslab-0.6.0
cp /source/installers/alpine/APKBUILD .
chown -R builder:builder "$work"
su builder -c "cd '$work' && abuild-keygen -an && abuild checksum && abuild -r"
cp /home/builder/.abuild/*.rsa.pub /etc/apk/keys/
pkg=$(find /home/builder/packages -name 'cryopg-fontslab-*.apk' | head -n 1)
test -n "$pkg"
apk add "$pkg"
cryofont --help
apk del cryopg-fontslab
! command -v cryofont
