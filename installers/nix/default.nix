{ pkgs ? import <nixpkgs> {} }:
pkgs.python3Packages.buildPythonApplication {
  pname = "cryopg-fontslab";
  version = "0.3.0";
  src = ../..;
  pyproject = true;
  build-system = [ pkgs.python3Packages.setuptools ];
  dependencies = with pkgs.python3Packages; [ fonttools brotli ];
  checkPhase = "python -m unittest discover -s tests -v";
}
