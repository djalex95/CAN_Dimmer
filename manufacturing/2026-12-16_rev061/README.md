# CAN LED Dimmer · Rev. 0.6.1 · 16.12.2026

**[Gerber und Bohrdaten für die unbestückte Platine](CAN_LED_Dimmer_Rev061_Gerber.zip)** · [Prüfsummen](manifest.json) · [Hardware-Release](https://github.com/djalex95/CAN_Dimmer/releases/tag/hw-v0.6.1)

**Prototyp mit vorläufiger Bestückung für F203 und F204.** Die ältere Platine Rev. 0.6 hat diese Polyfuses noch nicht. Vor der Fertigung die [elektrischen und thermischen Grenzen](../../STATUS.md#vor-der-festlegung-von-f203-und-f204) prüfen. Die Wahl eines anderen Typs kann eine Anpassung des Footprints erfordern.

Die ZIP-Datei enthält die zwölf [Einzeldateien](gerbers/) dieser Revision direkt im Stammverzeichnis. Für die Bestellung die ZIP-Datei unverändert verwenden. Die von GitHub automatisch angebotenen Quellarchive enthalten das gesamte Projekt einschließlich älterer Revisionen.

```text
b356ac4988a32e9fa9ec05bbfce3dd146fec8f0cb1cb942d795109005154d2b9  CAN_LED_Dimmer_Rev061_Gerber.zip
```

## Fertigungsvorgaben

| Merkmal | Rev. 0.6.1 |
| --- | --- |
| Außenkontur | 100 × 80 mm, gemessen auf der Mittellinie von Edge.Cuts. Die Jobdatei gibt einschließlich der 0,10 mm breiten Konturlinie 100,1 × 80,1 mm an. |
| Aufbau | FR4, 1,6 mm, vier Lagen, bleifreies HAL laut KiCad-Projekt |
| Kupfer von oben nach unten | F.Cu 35 µm · In1.Cu 17,5 µm · In2.Cu 17,5 µm · B.Cu 35 µm |
| Gerber X2 | Vier Kupferlagen, zwei Lötstoppmasken, zwei Bestückungsdrucke, Außenkontur und eine Jobdatei. Maskenöffnungen vom Bestückungsdruck abgezogen. |
| Bohrdaten | Zwei Excellon-Dateien, mm, absolute Koordinaten, 591 metallisierte und 24 nicht metallisierte Bohrungen |
| Vias | 535 beidseitig abgedeckt. Außendurchmesser/Bohrung in mm bei 114 × 0,45/0,30, 105 × 0,50/0,30, 266 × 0,60/0,30 und 50 × 0,80/0,40 |
| Engstellen | Lokal 0,10 mm Leiterbreite und Abstand im BLE-Fanout, kleinster Via-Restring 0,075 mm. Kleinste getrennte Maskenstege vorn 0,135 mm und hinten 0,314 mm. |

Pastenlagen und Bestückungskoordinaten sind nicht Teil der ZIP-Datei. Die [Stückliste](../../docs/design/checks_rev061_20261216/BOM.csv) liegt separat vor. JP101 bleibt als geschlossene Kupferbrücke auf der Unterseite mit gemeinsamer Maskenöffnung erhalten. Die MINI-Sicherungen für die Halter F201 und F202 separat beschaffen.

## Prüfung und Grenzen

- KiCad 10.0.6 meldet im [DRC](../../docs/design/checks_rev061_20261216/DRC.rpt) keine Fehler, offenen Verbindungen oder Schaltplanabweichungen. Die einzige Warnung betrifft die absichtlich ungespiegelte Lagenziffer „4“ auf B.Cu. Der [ERC](../../docs/design/checks_rev061_20261216/ERC.rpt) meldet weder Fehler noch Warnungen.
- [Abgleich der Fertigungsdaten](../../docs/design/checks_rev061_20261216/gerber_review.py) mit dem PCB für Kontur, Bohrungen, 2.364 Durchkontaktierungs- und Padabbildungen auf den vier Kupferlagen, Maske an den Bohrungen, JP101 und 288 Wärmestege der Klemmen. Alle zwölf ZIP-Einträge stimmen bytegenau mit den Einzeldateien überein.
- Die Kathoden D205.C und D206.C führen getrennt zu F203.1 und F204.1. Erst F203.2 und F204.2 speisen gemeinsam V_MCU. Die vier Sicherungspads messen 1,00 × 1,80 mm mit je 1,05 × 1,85 mm Maskenöffnung. [Lage auf der Oberseite](../../docs/design/checks_rev061_20261216/PPTC_Positionen.png)
- In der CAM-Vorschau des Fertigers besonders Lagenfolge, Kontur, abgedeckte Vias, Maskenstege, JP101 und Lesbarkeit der kleinen Beschriftungen prüfen. Die Lagenziffern 1 bis 4 sollen in Durchsicht gleich orientiert sein.
- Die Revision ist für **12-V-Prototypen** vorgesehen. Die [Simulation](../../sim/kanal1/results/ergebnisse.md) ersetzt keine Messungen an der Hardware. Vor einem Serieneinsatz sind insbesondere Abschaltspitzen, Kurzschlussstrom und Erwärmung bei gleichzeitiger Last aller vier Kanäle zu prüfen. Die Firmware für Rev. 0.5 ist inkompatibel. [Weitere offene Prüfungen](../../STATUS.md#offene-arbeiten)
