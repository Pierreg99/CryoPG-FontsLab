# Font Engineering Masterclass (DE)

| Modul | Übung | Abnahme |
|---|---|---|
| Core | TTF/OTF mit cryofont prüfen | Hash und Format protokollieren |
| Metadaten | cryofont-tools metadata aufrufen | Familie, cmap, Achsen prüfen |
| Konvertierung | Lizenzierte TTF nach WOFF2 konvertieren | Metadaten vergleichen |
| Bibliothek | Lokalen Ordner inventarisieren | Fehler und Hash-Duplikate prüfen |
| Typografie | studio/index.html öffnen | Fallback und Schriftsysteme vergleichen |
| Installer | Desktop-Skript ausführen | Installieren, rendern, entfernen |
| Pakete | DEB, RPM oder PKG lokal erstellen | Inhalt prüfen; nur Testumgebung |
| Apple | Unsigniertes mobileconfig erzeugen | Payload und Gerät prüfen |
| Mobile | Android- und SwiftUI-Beispiele integrieren | SDK-Build und Gerätetest |
| Games | Godot-Beispiel integrieren | Glyphenabdeckung prüfen |
| Web | Font mit CSS exportieren | Browser, Lizenz, Ladezeit prüfen |
| Release | CI, Abhängigkeiten und Lizenzen prüfen | Grüne Checks, Signaturen, Rollback |

Nur vertrauenswürdige Fonts verwenden. Font-Parsing ist keine Sicherheits-Sandbox. Keine automatische Rechteerhöhung, Signierung oder Veröffentlichung. Paketbau ist keine erfolgreiche Installation.

## Studio- und Abnahmelabor
1. Mit `python -m pip install .` installieren; `python -m unittest discover -s tests -v` und `node tests/test_font_axes.js` ausführen. SHA und Versionen festhalten.
2. Lizenzierte variable TTF/OTF mit `cryofont-tools metadata font.ttf` prüfen. Schriften A/B lokal in Studio laden, fvar-Regler verändern und gemeinsamen Text vergleichen. WOFF/WOFF2 nur Vorschau; Fallback prüfen.
3. Geschlossene M/L/Q/C/Z-Konturen zeichnen, Punkte ziehen oder per Tastatur verändern, Unicode-Glyphen und Kerning-Paare speichern. Undo/Redo erfasst abgeschlossene Änderungen (50 Zustände). Projekt explizit lokal speichern, neu laden und wiederherstellen; JSON als portables Backup exportieren. Fontdateien werden nicht gespeichert.
4. Eigene TTF erzeugen: `cryofont-generate project.json original.ttf --confirm-original`. cmap, Metriken und GPOS prüfen; Schriftprobe rendern. Keine Produktionsqualität ohne Shaping- und Hinting-Tests behaupten.
5. Playwright und Chromium installieren, tests/browser/test_vector.py und tests/browser/test_studio.py ausführen. Echte Interaktionsassertionen verlangen.
6. Nur wegwerfbare CI-Runner für Schriftinstallation und Debian-Purge verwenden. Windows-MSI installiert das Toolkit, nicht Systemschriften. Android-Emulator prüft Installation/Start/Entfernung; SAF und echte Geräte separat testen. Arch/Nix/Alpine/FreeBSD einzeln ausführen und tatsächliche Nachweise verlangen.
7. [Sicherheit](security.md), [Plattformabnahme](platform-acceptance.md), [Phasenregister](phases.md) und [Nachweise](evidence-v06.md) prüfen. Docker-Isolation ist begrenzt, keine Sicherheitsgarantie. SBOM ist kein Schwachstellenscan oder reproduzierbarer Lock. Release erst mit genehmigter Lizenz, Signatur, Rollback und Zielplattformnachweisen.
