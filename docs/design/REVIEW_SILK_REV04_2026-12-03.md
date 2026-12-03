# Bestückungsdruck-Review CAN LED Dimmer Rev. 0.4 – 03.12.2026

## Ergebnis

Alle angeforderten 16 Bestückungsdruckwarnungen behoben: 14 Überschneidungen zwischen Konturen/Markierungen und zwei Markierungen über Lötflächen. Der ausdrücklich gewünschte ungespiegelte Kupfer-Lagenmarker „4“ bleibt unverändert.

## Änderungen

- 13 kollidierende Konturabschnitte auf F.Silkscreen entfernt: R41, R3, C10, R42, D3, R44, R16, R20, D4, C12, D6 und zwei Abschnitte von U4. Die vollständigen Gehäusekonturen auf F.Fab bleiben erhalten; Bauteile wurden nicht verschoben.
- Pin-1-Markierungen auf freie Positionen versetzt: Q1 um −0,5/+0,1 mm, Q5 um −0,45/−0,1 mm, Y1 um 0/−1,0 mm (PCB-Koordinaten). Die Markierungen wurden nicht entfernt.
- Dieselben Grafikänderungen in den 15 zugehörigen lokalen Bibliotheks-Footprints nachvollzogen. Keine neuen Bibliotheksabweichungen im DRC.
- Revision in Layout, Bestückungsdruck und allen vier Schaltplanblättern von 0.3 auf 0.4 erhöht. Keine Schaltungs- oder BOM-Änderung.

## Nachweise

- Strukturvergleich der PCB vor der Revisionsänderung: ausschließlich F.Silkscreen-Linien/Kreise geändert. Leiterbahnen, Vias, Pads, Netze, Zonen einschließlich Füllung, Platinenkontur, Rückseitengrafik, Positionen, F.Fab und Courtyards unverändert.
- Entsprechender Strukturvergleich der Bibliotheken: nur die genannten F.Silkscreen-Grafiken geändert.
- Projekt- und benutzerdefinierte Designregeln bytegleich; keine Warnung durch Abschwächen einer Regel unterdrückt.
- DRC mit Zonenfüllung: **0 Fehler, 0 offene Verbindungen, keine silk_overlap-/silk_over_copper-Warnungen**.
- Einzige verbleibende Layoutwarnung: bewusst ungespiegelter Lagenmarker „4“ auf B.Cu.
- Separat unverändert eine Paritätswarnung: C6-Datenblattfeld im PCB belegt, im Schaltplan leer. Kein elektrischer Netzunterschied.
- ERC: **0 Verstöße**.
- Renderings, Schaltplan-SVGs, Gerber und Bohrdaten aktualisiert. Exportdateien und ZIP-Integrität geprüft; Quellhashes im Fertigungsmanifest.

## Übergabe für weitere KI-Agenten

Aktueller Fertigungsstand ist [Rev. 0.4](../../manufacturing/2026-12-03_rev04/README.md). [Geometrienachweis und Änderungsliste](checks_rev04_20261203/verified.json), DRC/ERC liegen im selben Ordner. Der ungespiegelte Lagenmarker ist eine ausdrückliche Nutzerentscheidung und soll nicht korrigiert werden.

Die offene C6-Metadatenabweichung war nicht Gegenstand dieses Auftrags. Die bisherigen Prototypen-Prüfgrenzen aus dem [Via-Review](REVIEW_VIAS_REV03_2026-12-03.md) bleiben bestehen, insbesondere Last/Temperatur, 12-V-Betrieb, Sicherungsangaben und Einkaufs-BOM für D22/R49. Keine unabhängige CAM- oder Hardware-Freigabe durch diesen reinen Bestückungsdruck-Fix.
