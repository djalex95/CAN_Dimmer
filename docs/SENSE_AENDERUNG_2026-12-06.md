> **Überholt durch Rev 0.6 (Variante A, 06.12.2026):** R18/R20 = 1,8 kOhm 0603 >= 0,2 W Anti-Surge, R50/R51 entfallen, BAT54S (D23/D24) klemmt IS_x_ADC gegen 3V3/GND. Details siehe README, Abschnitt Rev 0.6.

# Sense-Widerstände im Schaltplan geändert

Geändert: LED Outputs.kicad_sch, 2026-12-06.

| Referenz | Neuer Schaltplanstand |
|---|---|
| R18, R20 | 1,2 kOhm, 1 %, 0,25 W; Footprint Resistor_SMD:R_1206_3216Metric |
| R17, R19 | Weiterhin 4,7 kOhm; Toleranz 1 % ergänzt |
| R50, R51 | Neu: 1 kOhm, 1 %, 0,1 W, 0603, parallel zu C1/C2 nach GND |
| C1, C2 | Unverändert 1 nF |

ERC: vorher und nachher 0 Verstöße. Netzlistenvergleich bestätigt unveränderte
bisherige Verbindungen und die beiden korrekten neuen Parallelzweige. Beide
Sense-Schaltungen wurden nach SVG-Export visuell geprüft.

Nur Schaltplan und Dokumentation geändert. PCB-Synchronisierung, Platzierung/Routing,
BOM-Export, Revisionsanhebung und neue Gerberdaten stehen aus. Die alten Fertigungsdaten
sind für diese Änderung nicht aktuell. 1206 ist die gewählte Bauform für R18/R20;
konkrete 0,25-W-Bauteile inklusive Derating müssen bei der Beschaffung geprüft werden.

Dimensionierungsgrundlage: ../LED_DIMMER_FW/docs/BESTUECKUNGSAENDERUNGEN_2026-12-04.md
(relativ vom Hardware-Projektordner aus).

## Dimensionierung und I_S-Diagnose

Die Beschreibung der Diagnosezustaende und die Rechnung stehen direkt auf dem Blatt LED Outputs.
Bei 10 mA: U_IS = 9,913 V, U_ADC = 1,739 V, P_R18/R20 = 81,9 mW.
Bei 15 mA: U_IS = 14,870 V, U_ADC = 2,609 V, P_R18/R20 = 184,3 mW.
Das sind Nominalwerte inklusive des Parallelzweigs aus 4,7 kOhm + 1 kOhm.
15 mA erfordern genuegend Versorgungsspannung/Compliance; bei 12 V kann diese
Sense-Spannung nicht entstehen. Temperatur-Derating und Toleranzen vor der
Auswahl des konkreten 1206-Typs pruefen. R50/R51 bleiben erforderlich.

Datenblatt: [BTS7020-2EPA Rev. 1.11, Kap. 9, Tabellen 20/21](https://www.infineon.com/assets/row/public/documents/10/49/infineon-bts7020-2epa-datasheet-en.pdf).
I_IS(FAULT) maximal 10 mA, I_IS(SAT) maximal 15 mA; diese Zustaende sind zu unterscheiden.

Diese Auswahl (1206 / 0,25 W) ersetzt die fruehere Empfehlung 2010 / 0,5 W
in der externen Firmware-Bestueckungsnotiz. Das Layout wird vom Benutzer angepasst.
