#!/bin/sh
set -eu
# Disposable container only.
apk add --no-cache alpine-sdk python3 py3-fonttools py3-brotli py3-build py3-installer py3-setuptools py3-wheel
adduser -D builder
addgroup builder abuild
work=/home/builder/work
version=$(sed -n 's/^pkgver=//p' /source/installers/alpine/APKBUILD)
test -n "$version"
mkdir -p "$work/cryopg-fontslab-$version"
cp -R /source/. "$work/cryopg-fontslab-$version/"
rm -rf "$work/cryopg-fontslab-$version/.git"
cd "$work"
tar czf cryopg-fontslab-$version.tar.gz cryopg-fontslab-$version
cp /source/installers/alpine/APKBUILD .
chown -R builder:builder "$work"
su builder -c "cd '$work' && abuild-keygen -an"
# Trust only the freshly generated public test key in this disposable container.
# The repository index is verified during abuild, so trust must precede the build.
cp /home/builder/.abuild/*.rsa.pub /etc/apk/keys/
su builder -c "cd '$work' && abuild checksum && abuild -r"
pkg=$(find /home/builder/packages -name 'cryopg-fontslab-*.apk' | head -n 1)
test -n "$pkg"
apk add "$pkg"
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  path=$(command -v "$cli")
  test -x "$path"
  apk info --who-owns "$path"
  "$cli" --help
  printf '%s\n' "$path" >> "$work/installed-paths"
done
apk info -e cryopg-fontslab
apk del cryopg-fontslab
hash -r
if apk info -e cryopg-fontslab; then echo 'Package still installed' >&2; exit 1; fi
while IFS= read -r path; do
  if [ -e "$path" ] || [ -L "$path" ]; then echo "Executable remains: $path" >&2; exit 1; fi
done < "$work/installed-paths"
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  if command -v "$cli"; then echo "CLI remains: $cli" >&2; exit 1; fi
done
echo 'Alpine package build, install, CLI smoke and removal passed'
