#!/usr/bin/env bash
set -euo pipefail
# Disposable CI runner; never modify the default Nix profile.
test "${GITHUB_ACTIONS:-}" = true
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
profile="$work/profile"
out=$(nix-build installers/nix/default.nix --no-out-link)
test -d "$out/bin"
nix-env -p "$profile" -i "$out"
nix-env -p "$profile" -q
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  test -x "$profile/bin/$cli"
  "$profile/bin/$cli" --help
done
nix-env -p "$profile" -e cryopg-fontslab
if nix-env -p "$profile" -q | grep -q '^cryopg-fontslab'; then
  echo 'Toolkit remains in test profile' >&2; exit 1
fi
for cli in cryofont cryofont-tools cryofont-generate cryofont-security; do
  if [[ -e "$profile/bin/$cli" || -L "$profile/bin/$cli" ]]; then
    echo "CLI remains in test profile: $cli" >&2; exit 1
  fi
done
echo 'Nix package build, isolated profile installation, CLI smoke and removal passed'
