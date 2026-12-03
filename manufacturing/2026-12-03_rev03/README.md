# Fertigungsdaten Rev 0.3 – 03.12.2026

Aktuelle Bestelldatei: [CAN_LED_Dimmer_Rev03_Gerber.zip](CAN_LED_Dimmer_Rev03_Gerber.zip). Nicht mit Dateien älterer Revisionen mischen.

- 4 Lagen, 100 × 80 mm, projektierte Dicke 1,6 mm.
- Kupfer: außen 35 µm, innen 17,5 µm laut Projekt-Stackup. Oberfläche im Projekt: bleifreies HAL.
- 0,1-mm-Fanout und 0,2-mm-metallisierte Bohrungen erforderlich.
- Gerber X2, getrennte PTH-/NPTH-Excellon-Dateien, mm, absolute Koordinaten, ungespiegelt.
- Keine Pasten- oder Bestückungsdaten enthalten.
- 1 mm RJ45-Gehäuseüberstand über die Kontur. Die Buchsenkontur außerhalb der PCB ist kein Kupfer und kein zusätzliches Fräsprofil.
- Bestückungsdruck mit abgezogenen Maskenöffnungen. Die RJ45-Drucklinien bleiben innerhalb der Kontur.

[Review](../../docs/design/REVIEW_VIAS_REV03_2026-12-03.md). Maßgebend sind Quellhashes in `manifest.json`; `drill_report.txt` enthält die Bohrstatistik. Das ZIP wurde auf Integrität geprüft, alle erwarteten Lagen und beide Bohrdateien sind enthalten. Keine vollständige unabhängige CAM-Neuberechnung oder thermische Freigabe.

Via-Geometrie: 137 × 0,45/0,3 mm (Restring 0,075 mm), 301 × 0,6/0,3 mm. Alle Via-Bohrungen 0,3 mm. Die Fertigung muss die bevorzugte JLCPCB-Via-Durchmesserdifferenz von 0,15 mm unterstützen.
