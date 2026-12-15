# CAN LED Dimmer · Rev. 0.6 · 15.12.2026

**[Gerber und Bohrdaten für die unbestückte Platine](CAN_LED_Dimmer_Rev06_Gerber.zip)** · [Prüfsummen](manifest.json) · [Hardware-Release](https://github.com/djalex95/CAN_Dimmer/releases/tag/hw-v0.6)

Die ZIP-Datei enthält die zwölf [Einzeldateien](gerbers/) dieser Revision direkt im Stammverzeichnis. Für die Bestellung die ZIP-Datei unverändert verwenden. Die von GitHub automatisch angebotenen Quellarchive enthalten das gesamte Projekt einschließlich älterer Revisionen.

```text
e8acfc24ffcbbb7d2f1dc56756e0d5157c98156173471ad45a3d1dd2b249f04a  CAN_LED_Dimmer_Rev06_Gerber.zip
```

## Fertigungsvorgaben

| Merkmal | Rev. 0.6 |
| --- | --- |
| Außenkontur | 100 × 80 mm, gemessen auf der Mittellinie von Edge.Cuts. Die Jobdatei gibt einschließlich der 0,10 mm breiten Konturlinie 100,1 × 80,1 mm an. |
| Aufbau | FR4, 1,6 mm, vier Lagen, bleifreies HAL laut KiCad-Projekt |
| Kupfer von oben nach unten | F.Cu 35 µm · In1.Cu 17,5 µm · In2.Cu 17,5 µm · B.Cu 35 µm |
| Gerber X2 | Vier Kupferlagen, zwei Lötstoppmasken, zwei Bestückungsdrucke, Außenkontur und eine Jobdatei. Maskenöffnungen vom Bestückungsdruck abgezogen. |
| Bohrdaten | Zwei Excellon-Dateien, mm, absolute Koordinaten, 591 metallisierte und 24 nicht metallisierte Bohrungen |
| Vias | 535 beidseitig abgedeckt. Außendurchmesser/Bohrung in mm bei 114 × 0,45/0,30, 105 × 0,50/0,30, 266 × 0,60/0,30 und 50 × 0,80/0,40 |
| Engstellen | Lokal 0,10 mm Leiterbreite und Abstand im BLE-Fanout, kleinster Via-Restring 0,075 mm. Kleinste getrennte Maskenstege vorn 0,135 mm und hinten 0,314 mm. |

Pastenlagen und Bestückungskoordinaten sind nicht Teil der ZIP-Datei. Die [Stückliste](../../docs/design/checks_rev06_20261215/BOM.csv) liegt separat vor. JP101 bleibt als geschlossene Kupferbrücke auf der Unterseite mit gemeinsamer Maskenöffnung erhalten. Die MINI-Sicherungen für die Halter F201 und F202 separat beschaffen.

## Prüfung und Grenzen

- KiCad 10.0.6 meldet im [DRC](../../docs/design/checks_rev06_20261215/DRC.rpt) keine Fehler, offenen Verbindungen oder Schaltplanabweichungen. Die einzige Warnung betrifft die absichtlich ungespiegelte Lagenziffer „4“ auf B.Cu. Der [ERC](../../docs/design/checks_rev06_20261215/ERC.rpt) meldet weder Fehler noch Warnungen.
- [Abgleich der Fertigungsdaten](../../docs/design/checks_rev06_20261215/gerber_review.py) mit dem PCB für Kontur, Bohrungen, 2.364 Durchkontaktierungs- und Padabbildungen auf den vier Kupferlagen, Maske an den Bohrungen, JP101 und 288 Wärmestege der Klemmen. Alle zwölf ZIP-Einträge stimmen bytegenau mit den Einzeldateien überein.
- In der CAM-Vorschau des Fertigers besonders Lagenfolge, Kontur, abgedeckte Vias, Maskenstege, JP101 und Lesbarkeit der kleinen Beschriftungen prüfen. Die Lagenziffern 1 bis 4 sollen in Durchsicht gleich orientiert sein.
- Die Revision ist für **12-V-Prototypen** vorgesehen. Die [Simulation](../../sim/kanal1/results/ergebnisse.md) ersetzt keine Messungen an der Hardware. Vor einem Serieneinsatz sind insbesondere Abschaltspitzen, Kurzschlussstrom und Erwärmung bei gleichzeitiger Last aller vier Kanäle zu prüfen. Die Firmware für Rev. 0.5 ist inkompatibel. [Weitere offene Prüfungen](../../STATUS.md#offene-arbeiten)
