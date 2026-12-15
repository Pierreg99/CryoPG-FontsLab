<p align="center"><img src="assets/logo.svg" width="128" alt="CryoPG FontsLab logo"></p>
<h1 align="center">CryoPG FontsLab</h1>
<p align="center">Universal font engineering · Typography · Platform installers</p>
<p align="center"><a href="docs/platforms.md">Platform matrix</a> · <a href="docs/guide-de.md">Deutsch</a> · <a href="docs/roadmap.md">Roadmap</a> · <a href="installers/">Installers</a></p>

## Quick start / Schnellstart

Requires Python 3.10+ and a trusted, licensed local TTF or OTF file.

```sh
python fontslab.py inspect MyFont.ttf
python fontslab.py install MyFont.ttf
python fontslab.py remove MyFont.ttf
python fontslab.py export web MyFont.ttf output --license OFL.txt
python fontslab.py export android MyFont.ttf android-output --license OFL.txt
python -m unittest discover -s tests -v
```

Linux/BSD and macOS: per-user font copy; no elevated permissions.
Windows: opens the system font viewer for user-confirmed installation; remove through Settings.
Web/mobile/game targets: resource export, not system-wide font installation.
No fonts are distributed by this repository. Do not install untrusted fonts. Structural inspection is not a security audit. Restart applications after installation. Native packaging, signing and device acceptance are pending.

## Evidence
The CI workflow runs unit tests on three desktop operating systems. Successful CI and actual font rendering must be verified before release.

## Studio / SDK / Native packages (0.2 development)

[<img src="assets/studio.svg" width="42" alt="Studio"> **Font Studio**](studio/index.html) · [<img src="assets/installer.svg" width="42" alt="Installer"> **Native packaging**](docs/packaging.md) · [**100 phases**](docs/phases.md) · [**Masterclass EN**](docs/masterclass-en.md) · [**Masterclass DE**](docs/masterclass-de.md) · [**Agents**](AGENTS.md)

Open studio/index.html locally for font preview. Install the optional engineering toolkit with `python -m pip install .`.

```sh
cryofont-tools metadata MyFont.ttf
cryofont-tools convert MyFont.ttf MyFont.woff2 --confirm-license
cryofont-tools inventory ./fonts
```

Conversion preserves outline type; no TTF-to-CFF transformation. Font parsing is not a sandbox. DEB/RPM/PKG and unsigned Apple profile builders are source implementations, not validated released installers. CI and device tests are separate gates.

## v0.3 native candidates / Native Kandidaten

[Windows EXE/MSI](installers/windows/) · [Android APK](android/README.md) · [Glyph Sketcher](studio/glyph.html) · [Security gates](docs/security.md) · [Evidence](docs/evidence-v03.md)

`cryofont-security audit MyFont.ttf` runs metadata in a bounded subprocess (not a sandbox). `cryofont-security subset MyFont.ttf Subset.ttf --text ABC --confirm-license` exports a licensed SFNT subset. Windows packages install the CLI toolkit; Android APK provides local preview, not system fonts. No signed release or device acceptance claimed.

## v0.4 vector fonts and security
[Vector Designer](studio/vector.html) · [TTF generator and isolation guide](docs/vector-and-isolation.md) · [Evidence](docs/evidence-v04.md). Original TTF generation, cubic-to-quadratic approximation, optional restricted Linux Docker parser, CI-generated Python SBOM. New build and runtime acceptance pending.

## v0.5 Studio & platform acceptance
[Vector Designer](studio/vector.html) · [Platform tests](docs/platform-acceptance.md) · [Evidence](docs/evidence-v05.md). Drag-and-drop, library, JSON import and GPOS pair kerning; browser and native acceptance candidates. Results require exact-commit CI evidence.

## v0.6 specimen and persistent projects
[Studio](studio/index.html) · [Vector Editor](studio/vector.html) · [Studio guide](docs/studio-v06.md) · [Evidence](docs/evidence-v06.md) · [DE Masterclass](docs/masterclass-de.md) · [EN Masterclass](docs/masterclass-en.md). Variable SFNT axes, independent font comparison, outline undo/redo and local named project slots. Native QA remains evidence-gated.

## v0.6 comparison & project workflow
[Font Studio](studio/index.html) · [Vector Studio](studio/vector.html) · [DE Masterclass](docs/masterclass-de.md) · [EN Masterclass](docs/masterclass-en.md) · [Evidence](docs/evidence-v06.md). Two local preview fonts, SFNT fvar axis controls, bounded outline undo/redo and explicit local glyph-project save/restore. Browser and native acceptance integrated into existing CI; check exact-SHA results.

## v0.7 work wave — WOFF2 & project history
[Studio](studio/index.html) · [Guide](docs/studio-v06.md) · [Evidence](docs/evidence-v07.md). Local hash-bound WOFF2 axis manifest and unified project history. Android acceptance is staged first; other native targets remain manual. Package version remains 0.6.0 pending alignment.

## Toolkit v0.7.0 candidate
Python, Arch, Alpine, Nix, MSI and Android version metadata aligned. All historical native gates documented; fresh candidate builds are pending sequential acceptance. Generated font packages have independent versions. [Evidence](docs/evidence-v07.md) · [Autonomous delivery](docs/autonomous-delivery.md).

### Format and security wave
`cryofont-security sanitize trusted.woff2 clean.ttf --confirm-license` (local native OTS required); generated TTC indexed-face regression and bounded synthetic performance measurements. See [security gates](docs/security.md) and [evidence](docs/evidence-v07.md). New acceptance requires exact CI results.

### Dependency evidence
Linux/Python 3.12 runtime wheel lock and offline replay candidate: [Security gates](docs/security.md) · [Evidence](docs/evidence-v07.md). Full release SBOM remains open.

### Bounded security wave
[Threat model / Bedrohungsmodell](docs/threat-model.md) · [Runtime lock](requirements/runtime-linux-py312.lock) · [Security evidence](docs/evidence-v07.md). Linux-only metadata isolation and deterministic mutation smoke candidate; no security certification.

### Windows user font registration (candidate)
Explicit trusted TTF operations: `cryofont install-user original.ttf --confirm` and `cryofont remove-user original.ttf --confirm`. Existing viewer-based install remains unchanged. [Platform acceptance](docs/platform-acceptance.md).

Windows ownership candidate: `cryofont status-user original.ttf`; explicit empty interrupted receipt recovery via `cryofont recover-user original.ttf --confirm`. See [platform acceptance](docs/platform-acceptance.md).
