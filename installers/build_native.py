"""Build licensed single-font native packages on the corresponding build host."""
import argparse
import platform
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fontslab import inspect_font, name_for, write_new

def build(kind, font, license_file, destination):
    data, info = inspect_font(font)
    license_data = Path(license_file).read_bytes()
    if not license_data.strip():
        raise ValueError("License text required")
    package = "cryofont-" + info["sha256"][:24]
    output = Path(destination).resolve()
    expected = {"deb": ".deb", "pkg": ".pkg", "rpm": ".rpm"}[kind]
    if output.suffix != expected or output.exists() or output.is_symlink():
        raise ValueError("Choose a new output file with suffix " + expected)
    if not output.parent.is_dir():
        raise ValueError("Output parent must exist")
    host = {"deb": "Linux", "rpm": "Linux", "pkg": "Darwin"}[kind]
    if platform.system() != host:
        raise ValueError("Build host must be " + host)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        root = work / "root"
        if kind == "pkg":
            write_new(root / "Library/Fonts" / name_for(info), data)
            write_new(root / "Library/Application Support/CryoPG/FontLicenses" / (package+".txt"), license_data)
            artifact = work / "font.pkg"
            subprocess.run(["pkgbuild", "--root", str(root), "--identifier",
                            "it.cryopg." + package, "--version", "1.0", str(artifact)], check=True)
        elif kind == "deb":
            write_new(root / "usr/share/fonts/truetype" / package / name_for(info), data)
            write_new(root / "usr/share/doc" / package / "copyright", license_data)
            control = ("Package: " + package + "\nVersion: 1.0\nArchitecture: all\n"
                       "Maintainer: CryoPG FontsLab <maintainer@example.invalid>\n"
                       "Section: fonts\nPriority: optional\nDescription: Locally packaged font\n")
            write_new(root / "DEBIAN/control", control.encode())
            artifact = work / "font.deb"
            subprocess.run(["dpkg-deb", "--root-owner-group", "--build", str(root), str(artifact)], check=True)
        else:
            for folder in ("BUILD","BUILDROOT","RPMS","SOURCES","SPECS","SRPMS"):
                (work/folder).mkdir()
            filename = name_for(info)
            write_new(work/"SOURCES"/filename, data)
            write_new(work/"SOURCES"/"FONT-LICENSE.txt", license_data)
            spec = f"""Name: {package}
Version: 1.0
Release: 1
Summary: Locally packaged font
License: LicenseRef-Local
BuildArch: noarch
Source0: {filename}
Source1: FONT-LICENSE.txt
%description
Locally packaged font. Review the included license.
%install
install -Dm644 %{{SOURCE0}} %{{buildroot}}/usr/share/fonts/{package}/{filename}
install -Dm644 %{{SOURCE1}} %{{buildroot}}/usr/share/licenses/{package}/FONT-LICENSE.txt
%files
/usr/share/fonts/{package}/{filename}
%license /usr/share/licenses/{package}/FONT-LICENSE.txt
"""
            write_new(work/"SPECS"/"font.spec", spec.encode())
            subprocess.run(["rpmbuild", "-bb", "--define", "_topdir " + str(work), str(work/"SPECS"/"font.spec")], check=True)
            artifacts = list((work/"RPMS").rglob("*.rpm"))
            if len(artifacts) != 1:
                raise ValueError("Unexpected RPM output")
            artifact = artifacts[0]
        write_new(output, artifact.read_bytes())
    print(output)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=("deb","pkg","rpm"))
    p.add_argument("font", type=Path)
    p.add_argument("license", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--confirm-redistribution", action="store_true", required=True)
    a = p.parse_args()
    try:
        build(a.kind, a.font, a.license, a.output)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        p.exit(1, str(e)+"\n")

if __name__ == "__main__":
    main()
