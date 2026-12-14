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
