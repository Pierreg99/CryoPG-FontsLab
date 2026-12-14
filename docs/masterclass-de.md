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

## Studio-Praxis (v0.6)
1. Zwei eigene TTF/OTF-Dateien in Studio A und B laden, denselben Beispieltext, Größe und Richtung einstellen. Variable Achsen erscheinen für unkomprimierte SFNT-Fonts mit fvar. WOFF/WOFF2-Vorschau ohne automatische Achsenerkennung.
2. In Vector Studio eigene Konturen zeichnen, Kontrollpunkte verschieben, Pfadänderungen mit Undo/Redo zurücknehmen. Glyphen speichern und Kerning-Paare setzen. Historie gilt für den aktuellen Pfad, nicht alle Projektoperationen.
3. Projekt lokal speichern, Seite neu laden und wiederherstellen. JSON exportieren; Browserdaten löschen kann lokale Projekte entfernen. Keine Schriftdateien in localStorage. Für Sicherungen JSON behalten.
4. `cryofont-generate font-project.json original.ttf --confirm-original`; mit `cryofont-tools metadata original.ttf` Familie und Zeichen prüfen. GPOS-Kerning mit Testschrift prüfen.
5. `node tests/test_axes.cjs`; `python -m unittest discover -s tests -v`; Playwright installieren und `python tests/browser/test_vector.py` sowie `python tests/browser/test_compare.py` ausführen. Abnahme: echte Protokolle, keine bloßen Testdateien.
6. Native Workflow-Matrix aus [Plattformabnahme](platform-acceptance.md) einzeln auf isolierten Hosts ausführen. Paketbau, Installation, Entfernung, Geräte und Signierung getrennt protokollieren.
7. Release-Gate: Lizenz, SBOM, Parser-Risiko, native Signaturen, Rollback und exakte Commit-Nachweise prüfen. Keine Veröffentlichung ohne Freigabe.
