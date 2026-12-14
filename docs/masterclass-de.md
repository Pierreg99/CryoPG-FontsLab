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

## Praktischer Lernpfad v0.6
1. Grundlagen: `python -m pip install .`, `cryofont inspect MyFont.ttf`. Dokumentiere Format, Hash, Rechte und sichere Herkunft. Ungültige Eingaben müssen abgewiesen werden.
2. Metadaten/SDK: `cryofont-tools metadata MyFont.ttf`, konvertiere lizenziertes TTF nach WOFF2 und vergleiche cmap, Achsen und Familie; versuche bewusst eine unzulässige Konvertierung.
3. Variable Typografie: `python -m http.server 8000`; öffne Studio lokal, wähle zwei vertrauenswürdige Schriften, verändere wght/wdth sofern vorhanden, vergleiche denselben Text. WOFF-Achsen werden nicht automatisch erkannt.
4. Glyphen: öffne vector.html, erstelle M/L/Q/C/Z-Konturen, ziehe Kontrollpunkte, teste Undo/Redo, speichere A und V und setze Kerning -80. Exportiere JSON; `cryofont-generate font-project.json original.ttf --confirm-original`. Prüfe cmap und GPOS.
5. Projekte: speichere Glyphen in einem lokalen Slot, lade nach Reload und prüfe ungültige Importe. Exportiere ein Backup. Keine Cloud oder verschlüsselte Speicherung.
6. Sicherheit: `cryofont-security audit MyFont.ttf`; teste Größen- und Zeitgrenzen; Docker-Isolation nur auf einem geeigneten Host. SBOM und Lizenzinformationen prüfen, keine Sandbox-Garantie ableiten.
7. Desktop: auf Wegwerf-Runnern Schrift installieren, Erkennung prüfen, entfernen. MSI installiert das Toolkit, nicht systemweit Fonts. DEB/RPM/PKG-Inhalt prüfen und Rücknahme separat testen.
8. Mobil und Linux/BSD: pro Testziel den nativen Abnahmeworkflow ausführen; Android-Emulator Start/Entfernung, Arch/Alpine/Paket-Removal, Nix-Build, FreeBSD-VM. Physische Geräte separat.
9. Release: SHA, Job-ID, Testprotokoll, Artefakt-Hash, Lizenz, Signatur und Rücknahme dokumentieren. BLOCKED/NOT_RUN bleiben offen; keine Veröffentlichung ohne Freigabe.

[Studio-Leitfaden](studio-v06.md) · [Plattformabnahme](platform-acceptance.md) · [100 Phasen](phases.md). Lernziele sind keine bestandenen Abnahmen.

## Studio-Praxis (v0.6)
1. Zwei eigene TTF/OTF-Dateien in Studio A und B laden, denselben Beispieltext, Größe und Richtung einstellen. Variable Achsen erscheinen für unkomprimierte SFNT-Fonts mit fvar. WOFF/WOFF2-Vorschau ohne automatische Achsenerkennung.
2. In Vector Studio eigene Konturen zeichnen, Kontrollpunkte verschieben, Pfadänderungen mit Undo/Redo zurücknehmen. Glyphen speichern und Kerning-Paare setzen. Historie gilt für den aktuellen Pfad, nicht alle Projektoperationen.
3. Projekt lokal speichern, Seite neu laden und wiederherstellen. JSON exportieren; Browserdaten löschen kann lokale Projekte entfernen. Keine Schriftdateien in localStorage. Für Sicherungen JSON behalten.
4. `cryofont-generate font-project.json original.ttf --confirm-original`; mit `cryofont-tools metadata original.ttf` Familie und Zeichen prüfen. GPOS-Kerning mit Testschrift prüfen.
5. `node tests/test_axes.cjs`; `python -m unittest discover -s tests -v`; Playwright installieren und `python tests/browser/test_vector.py` sowie `python tests/browser/test_compare.py` ausführen. Abnahme: echte Protokolle, keine bloßen Testdateien.
6. Native Workflow-Matrix aus [Plattformabnahme](platform-acceptance.md) einzeln auf isolierten Hosts ausführen. Paketbau, Installation, Entfernung, Geräte und Signierung getrennt protokollieren.
7. Release-Gate: Lizenz, SBOM, Parser-Risiko, native Signaturen, Rollback und exakte Commit-Nachweise prüfen. Keine Veröffentlichung ohne Freigabe.

### WOFF2 und Projektverlauf
`cryofont-tools axes-manifest MyFont.woff2 axes.json` erzeugt lokale Achsenmetadaten. Lade WOFF2 und JSON in Studio, teste einen falschen Hash. Prüfe Undo/Redo für Kerning, Glyphenlöschung, Import und Konturen. Lokale Speicherlöschungen und Dateiexporte sind nicht rückgängig zu machen. Abnahme nur anhand des aktuellen CI-Protokolls.
