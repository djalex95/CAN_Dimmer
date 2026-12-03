# Fertigungsdaten Rev 0.5 – 03.12.2026

Erneuter Abgleich am 03.12.2026: Alle Quell- und Fertigungsdateien stimmen mit den SHA-256-Werten im Manifest überein; alle 12 ZIP-Einträge stimmen mit den Einzeldateien überein. Aktuelle [DRC-](../../docs/design/checks_rev05_20261203/drc.json) und [ERC-Protokolle](../../docs/design/checks_rev05_20261203/erc.json) sind beigefügt. Zusätzlich zu den sechs DRC-Warnungen besteht die bekannte Paritätswarnung zum Datenblattfeld von C6. Ober- und Unterseitenrendering wurden aus diesem Quellstand neu erzeugt und visuell geprüft.

Aktuelle Bestelldatei: [CAN_LED_Dimmer_Rev05_Gerber.zip](CAN_LED_Dimmer_Rev05_Gerber.zip). Ersetzt Rev 0.4; nicht mit Dateien älterer Revisionen mischen.

- 4 Lagen, 100 × 80 mm, Dicke 1,6 mm. Kupfer außen 35 µm, innen 17,5 µm laut Projekt-Stackup; Oberfläche bleifreies HAL.
- Gerber X2 (Protel-Endungen), getrennte PTH-/NPTH-Excellon-Dateien, mm, absolute Koordinaten, ungespiegelt. Bestückungsdruck mit abgezogenen Maskenöffnungen.
- Keine Pasten- oder Bestückungsdaten enthalten.
- 0,1-mm-Leiterbahnen/-Abstände im Fanout des BLE-Moduls (IC1).
- Vias: 125 × 0,45/0,3 mm (Restring 0,075 mm), 300 × 0,6/0,3 mm; alle Via-Bohrungen 0,3 mm (425 gesamt). Bei JLCPCB 0,15 mm Durchmesserdifferenz (bevorzugt) erforderlich.
- RJ45 J3/J4 stehen 1 mm über die rechte Kontur; kein zusätzliches Fräsprofil.

Änderungen gegenüber Rev 0.4: Ausgangs-FET-Beschaltung neu platziert (Z-Dioden D7–D10 direkt am FET, Gateführung nur F.Cu, COUT C29/C31/C32 versetzt), Klemmenbeschriftung vorne, Lötstoppstege Q1/Q2/U4 verbreitert, Bestückungsdruck geordnet, Rev-Text 0.5.

Prüfung vor Export: DRC 0 Fehler, 0 offene Verbindungen; 6 Warnungen (5 × Schrifthöhe 0,6 mm der Zusatztexte vor J5, bewusst ungespiegelte Lagenmarker-„4“ auf B.Cu). ERC 0. Quellhashes und Dateihashes in `manifest.json`. Keine unabhängige CAM-Neuberechnung; die CAM-Vorschau von JLCPCB vor Bestellung prüfen.
