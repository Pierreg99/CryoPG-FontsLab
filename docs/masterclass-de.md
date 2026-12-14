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
