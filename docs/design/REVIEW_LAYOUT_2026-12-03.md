# Layout-Review: Klemmen, Lötstoppmaske und Bestückungsdruck

Stand: 03.12.2026, KiCad 10.0.6. Lokaler Arbeitsstand auf Basis Rev. 0.4; noch kein neuer Fertigungsrelease. Die bestehenden Rev.-0.4-Gerber enthalten diese Änderungen nicht.

## 1. Beschriftung vor den Klemmleisten

Der vom Nutzer gezeigte freie Streifen zwischen 3D-Gehäuse und Platinenkante ist nutzbar. Die F.Fab-/Silkscreen-Kontur allein war als Abschätzung der tatsächlichen Gehäuseausdehnung zu konservativ. Platinenmaß bleibt 100 × 80 mm, Gehäusepositionen bleiben unverändert.

- J7–J10: jeweils `LED+` und `GND` zusätzlich vor den beiden Klemmenöffnungen; bestehende Beschriftung bleibt erhalten.
- J6: zusätzlich `+12B`, `GND`, `GND`, `+12A` in räumlicher Reihenfolge von y = 106,0036 bis 121,0036 mm. A entspricht dem bisherigen Eingang CH3/4, B dem Eingang CH1/2.
- J5: zusätzlich `BTN1`, `BTN2`, `BTN3`, `BTN4`, `GND` passend zu Pads 1–5.
- Je eine störende vordere Silkscreen-Linie bei J5 und J6 entfernt, auch in den projektlokalen Footprints. F.Fab-Konturen bleiben erhalten.

Pad-Netze und Positionen geprüft; tatsächliche Schriftkonturen ausgewertet und Rendering visuell kontrolliert. Die grünen Klemmen verwenden 0,8 mm Schrifthöhe und 0,12 mm Strichstärke. Die Schrift liegt sehr dicht an Gehäuse und Platinenkante; die Modellansicht bestätigt die geometrische Sichtbarkeit, jedoch keine Reserve für beliebige Gehäuse- oder Drucktoleranzen.

**Offener Fertigungshinweis J5:** Vor dem blauen Gehäuse ist die nutzbare Breite geringer. Damit die fünf Texte vollständig sichtbar bleiben, sind sie 0,6 mm hoch bei 0,12 mm Strichstärke. Das erzeugt fünf explizite DRC-Warnungen gegenüber der unveränderten Mindesthöhe von 0,8 mm. Nicht als garantiert lesbaren Fertigungsdruck behandeln. Die vorhandene größere Legende `J5: BTN1–4, GND` bleibt als zusätzliche Zuordnung erhalten. Für einen Release mit strikt eingehaltenen Mindesthöhen diese fünf Zusatztexte entfernen oder mechanisch mehr Platz vorsehen; Regeln nicht zur Unterdrückung der Warnungen absenken.

## 2. Lötstoppstege U4, Q1 und Q2

Nur lokale Lötstopp-Aufweitungen geändert; Kupferpads, Pastenflächen, Netze und Positionen unverändert. Änderungen sind in PCB und lokalen Bibliotheks-Footprints synchronisiert.

| Bauteil | Aufweitung vorher → nachher | Kleinster Steg vorher → nachher |
|---|---|---|
| Q1, Q2 | 0,1016 → 0,025 mm | ca. 0,0332 → 0,1864 mm |
| U4, seitliche Padreihen | 0,1016 → 0,025 mm | ca. 0,0568 → 0,2100 mm |
| U4, zusätzliche Pads desselben Netzes | 0,1016 → 0,025 mm | ca. 0,0468 → 0,2000 mm |
| B1 | 0,025 → 0,015 mm | ca. 0,1250 → 0,1450 mm |

Konservative Prüfung mit rechteckigen Hüllflächen der Pad-Maskenöffnungen: kein Paar unterschiedlicher Netze unter 0,10 mm. Weitere kleine Stege: U2 0,135 mm, U1 0,1764 mm, U3 0,20 mm. Die vollständigen Werte stehen in `checks_layout_20261203/mask_crosscheck.json`. Diese Prüfung ist eine geometrische Kontrolle der Padöffnungen, keine Fertigungssimulation.

Einordnung: [JLCPCB-Fertigungsmöglichkeiten](https://jlcpcb.com/capabilities/pcb-capabilities) unterscheiden unter anderem nach Kupferstärke und Maskenfarbe; 0,10 mm ist keine universelle Freigabe für jede Bestellkonfiguration. Die kleinen Zusatztexte liegen zudem unter der dort genannten Schrifthöhe von 1 mm und Strichstärke von 0,15 mm. Herstellerprüfung bzw. CAM-Vorschau bleibt für die konkrete Bestellung maßgeblich.

## 3. Zuordnung und Anordnung des Bestückungsdrucks

Sichtbare Bauteilreferenzen auf gleichmäßige Größe und bevorzugt zentrierte, wiederkehrende Positionen ausgerichtet. Wiederholte Leistungsstufen ähnlich beschriftet; bei dichter Bestückung lokale Abweichungen zur Kollisionsvermeidung. Zuordnungslinien unter anderem für Q1, Q5, Q10, Q12, R6 und R14. Kanal-LED-Legenden vereinheitlicht. J1 ist in `J1 SWD MCU` zusammengefasst, die doppelte Einzelreferenz ausgeblendet. R45 von dieser Legende abgerückt.

Die vorher bereits vorhandenen Nutzeränderungen wurden als Ausgangsbasis übernommen, nicht durch den letzten Git-Stand ersetzt. Bestehende Sammellegende für das dicht bestückte Tasternetzwerk bleibt erhalten.

## Prüfung und verbleibende Meldungen

- ERC: 0 Verstöße.
- DRC nach Zonenprüfung/-füllung: 0 Fehler, 0 unverbundene Elemente, 6 Warnungen.
- Davon fünf neue Warnungen zur Schrifthöhe an J5, siehe oben; eine bewusst verbleibende Warnung zur ungespiegelten „4“ auf B.Cu.
- Separat eine bestehende Schaltplan-Paritätswarnung: Datenblattfeld von C6 ist nur in der PCB befüllt.
- Keine verbleibenden Silkscreen-Überlappungswarnungen.
- Strukturvergleich mit dem Arbeitsstand vor der Änderung bestätigt unveränderte Leiterbahnen, Vias, Kupferpads, Zonen und Kontur. Projektkonfiguration und `.kicad_dru` bytegleich. Bei J5/J6 jeweils genau eine vorhandene F.Silk-Linie entfernt, keine anderen Footprint-Konturen verändert.

Prüfprotokolle und SHA-256 der geänderten Quelldateien: [checks_layout_20261203](checks_layout_20261203/). Die Prüfungen ergänzen die früheren elektrischen Reviews; sie ersetzen keine erneute Strompfadbewertung, da die elektrische Geometrie unverändert blieb.

![Aktueller Layout-Arbeitsstand](assets/pcb_layout_review.png)

## Übergabe an andere KI-Agenten

Die Daten liegen in der regulären Projekt-PCB und sechs Dateien unter `CAN_LED_Dimmer-layout.pretty`. Keine Änderung an Designregeln, Kupfer oder der gewünschten Orientierung der „4“ vornehmen. Neue Fertigungsdaten erst aus diesem endgültig bewerteten Arbeitsstand erzeugen und eindeutig von Rev. 0.4 trennen. Die fünf J5-Schrifthöhenwarnungen nicht stillschweigend ignorieren oder per Regeländerung verbergen. Das Rendering ist eine Sichtprüfung des vorhandenen Modells, keine mechanische Toleranzfreigabe.
