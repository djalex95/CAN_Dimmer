# CAN LED Dimmer

KiCad-10-Projekt fuer einen vierkanaligen CAN-/Bluetooth-LED-Dimmer.

![CAN LED Dimmer – 3D-Ansicht der Oberseite, Rev 0.6.1](docs/design/assets/pcb_render.png)

## Hardware Rev. 0.6.1 vom 16.12.2026

**[Release hw-v0.6.1](https://github.com/djalex95/CAN_Dimmer/releases/tag/hw-v0.6.1)** · [Gerber und Bohrdaten](manufacturing/2026-12-16_rev061/CAN_LED_Dimmer_Rev061_Gerber.zip) · [Fertigungshinweise](manufacturing/2026-12-16_rev061/README.md) · [Prüfsummen](manufacturing/2026-12-16_rev061/manifest.json)

Eingang A versorgt die Logik über D206 und F204, Eingang B über D205 und F203. Beide Zweige treffen sich erst hinter den Polyfuses auf V_MCU. Der ältere Stand Rev. 0.6 enthält die beiden Sicherungen noch nicht.

**12-V-Prototyp mit vorläufiger Bauteilauswahl.** Den Typ Littelfuse 1206L035/30WR vor der Fertigung anhand der lokalen Temperatur, der Spannungsspitzen und des möglichen Kurzschlussstroms prüfen. Bei einem anderen Typ kann sich der Footprint ändern.

[Schaltung](docs/design/checks_rev061_20261216/PPTC_Schaltung.png) · [Positionen](docs/design/checks_rev061_20261216/PPTC_Positionen.png) · [Stückliste](docs/design/checks_rev061_20261216/BOM.csv) · [DRC](docs/design/checks_rev061_20261216/DRC.rpt) · [ERC](docs/design/checks_rev061_20261216/ERC.rpt) · [Prüfergebnisse und Auswahlkriterien](STATUS.md)

### Versorgung, Anschlüsse und Ausgangsstufen

- **Eingang A** an J201.7/8 versorgt Kanal 1/2 über F202 und Q202 (`V_IN_A`, Messung `VIN2_ADC` an PC1). **Eingang B** an J201.1/2 versorgt Kanal 3/4 über F201 und Q201 (`V_IN_B`, Messung `VIN1_ADC` an PC0). J201.3–6 sind GND. Ältere Revisionen und die frühere CubeMX-Tabelle verwenden die umgekehrten Buchstaben.
- **VE.Can an J102 und J103** führt CAN-H (7), CAN-L (8) und die Busmasse (3) durch. Die auftrennbare Kupferbrücke JP101 auf der Unterseite verbindet beide Pins 3 ab Werk mit Platinenmasse. Bei offener Brücke bleiben die beiden Pins 3 miteinander verbunden. Die Busversorgung wird an den Buchsen unterbrochen. Pins 1, 2 und 6 sind jeweils offen. [Pinbelegung und Prüfergebnis](STATUS.md) · [Victron, Q19](https://www.victronenergy.com/upload/documents/Technical-Information-Data-communication-with-Victron-Energy-products_EN.pdf#page=6)
- Alle 24 Lötpins der Ein- und Ausgangsklemmen haben vier Wärmestege je angeschlossener Lage mit 0,35 mm Freistellung. Stegbreite 1,00 mm am Eingangsplus und 0,80 mm an allen übrigen Klemmenpads. [Prüfung der Stege](docs/design/checks_rev06_20261215/terminal_review.py) · [Prüfung des Kupferstegs an JP101](docs/design/checks_rev06_20261215/bridge_review.py)
- Je Kanal Shunt 2 mΩ, INA301A3 (Gain 100) mit Abschaltschwelle per DAC (PA4), P-FET IPD50P04P4-13 mit Gegentakttreiber BC846BPN, Z-Diode BZT52C15.
- D404, D504, D604 und D704 sind als STPS5L60U direkt an den Ausgängen platziert. Kathode an LED+, Anode an Masse. Die [Simulation mit Freilaufdiode](sim/kanal1/results/ergebnisse.md) zeigt bei 14,4 V, 5 A Nennlast und 2 µH im Modell −15,56 V am FET. In den [Kurzschlussvarianten](sim/kanal1/sweep.csv) treten bis zu 53,74 A auf. Die Abschaltung sowie die thermische Belastung am Muster prüfen.
- Die INA301 schalten jeden Kanal über eine eigene Schottky-Diode am BSS138 ab. Die Signale OC_ALERT_1 bis OC_ALERT_4 melden Fehler an PB8, PB9, PC13 und PD2. Die vier Resetleitungen führen in Kanalreihenfolge zu PB0, PC5, PA1 und PA0. Jeder RESET hat einen eigenen 100-kΩ-Pull-up.
- Quarz 16 MHz (ABM10AIG, 2520), PWM-Pull-downs 4,7 kΩ (PB4-JTAG-Pull-up beim Reset), BTN1 auf PB7.
- Eine Symbol- und eine Footprint-Bibliothek. Bauteile seit 14.12.2026 nach Block nummeriert (Zuordnung `docs/Umnummerierung_Rev06.csv`).
- [Simulation für Kanal 1](sim/kanal1/README.md) mit ngspice aus KiCad. Die aktive Firmware für den Prototyp Rev. 0.5 ist mit Rev. 0.6.1 inkompatibel.
- [Früherer Stand hw-v0.6](https://github.com/djalex95/CAN_Dimmer/releases/tag/hw-v0.6) vom 15.12.2026 ohne F203 und F204.

Vorgesehen sind unbestückte Prototyp-Platinen mit **100 × 80 mm, 4 Lagen und 1,6 mm Dicke** für das **12-V-Bordnetz**. F201 und F202 sind die Halter für separat zu beschaffende MINI-Sicherungen. Vorgesehen sind 15 A pro Sicherung bei 2 × 5 A Nennlast je Eingang. D108 und R115 sind in der aktuellen Stückliste enthalten. Die [Prüfung der Ausgänge](docs/design/checks_rev06_20261215/output_review.py) und die [Maskenprüfung](docs/design/checks_rev06_20261215/mask_review.py) lassen sich mit KiCad-Python wiederholen.

<details>
<summary>Rendering der Unterseite</summary>

![CAN LED Dimmer – Unterseite, Rev 0.6.1](docs/design/assets/pcb_bottom.png)

</details>

> Bauteilnummern seit 14.12.2026 nach Block (1xx MCU, 2xx Versorgung, 3xx gemeinsam Ausgänge, 4xx–7xx Kanal 1–4). Ältere Abschnitte nennen die alten Nummern, Zuordnung: `docs/Umnummerierung_Rev06.csv`.

## Schaltplan

[![Controller, Bluetooth und CAN einschließlich neuer Fehler-LED](docs/design/assets/schematic/CAN%20LED%20Dimmer-MCU%20-%20Bluetooth%20-%20CAN.svg)](docs/design/assets/schematic/CAN%20LED%20Dimmer-MCU%20-%20Bluetooth%20-%20CAN.svg)

[Hierarchieübersicht](docs/design/assets/schematic/CAN%20LED%20Dimmer.svg) · [Controller / Bluetooth / CAN](docs/design/assets/schematic/CAN%20LED%20Dimmer-MCU%20-%20Bluetooth%20-%20CAN.svg) · [Versorgung](docs/design/assets/schematic/CAN%20LED%20Dimmer-Power%20Supply.svg) · [LED-Ausgänge](docs/design/assets/schematic/CAN%20LED%20Dimmer-LED%20Outputs.svg)

<details>
<summary>Versorgung und Ausgangsstufen anzeigen</summary>

![Versorgung](docs/design/assets/schematic/CAN%20LED%20Dimmer-Power%20Supply.svg)

![LED-Ausgangsstufen](docs/design/assets/schematic/CAN%20LED%20Dimmer-LED%20Outputs.svg)

</details>

Die SVGs sind zoombare Exporte des aktuellen Schaltplans. Vorhandene Textüberlagerungen und historische Beschriftungen sind darin unverändert sichtbar.

## Projekt öffnen

Mit KiCad 10 die Datei `CAN LED Dimmer.kicad_pro` öffnen. `sym-lib-table` und `fp-lib-table` verweisen über `${KIPRJMOD}` auf die Projektbibliotheken. Das STEP-Modell des Tasters liegt in `3dmodels/`. Für die vollständige 3D-Ansicht zusätzlich die KiCad-10-Standardmodelle installieren. Acht verwendete Modelle werden über `${KICAD10_3DMODEL_DIR}` aufgelöst.

## Dateien

| Datei / Ordner | Inhalt |
|---|---|
| CAN LED Dimmer.kicad_sch | Hauptblatt / Hierarchie |
| MCU - Bluetooth - CAN.kicad_sch | Controller und Kommunikation |
| Power Supply.kicad_sch | Spannungsversorgung |
| LED Outputs.kicad_sch | Ausgangsstufen |
| CAN LED Dimmer.kicad_pcb | Aktueller Layoutstand |
| CAN LED Dimmer.kicad_dru | Benutzerdefinierte Designregeln |
| CAN_LED_Dimmer.kicad_sym | Gemeinsame Symbolbibliothek einschließlich STM32, Quarz und INA301 |
| CAN_LED_Dimmer-layout.pretty | Projekt-Footprints |
| 3dmodels | Modelle fuer Platine und Bibliotheks-Footprints |
| sym-lib-table / fp-lib-table | Bibliothekszuordnungen |

## Weiterbearbeitung

Zielcontroller: STM32C552RET6 im LQFP64. Bibliotheksaenderungen werden nicht automatisch in bereits platzierte Symbole und Footprints uebernommen. Aktualisierungen gezielt aus den Bibliotheken uebernehmen, danach Verbindungen sowie ERC/DRC pruefen.

Der [Fertigungsexport für Rev. 0.6.1](manufacturing/2026-12-16_rev061/README.md) wurde mit dem PCB abgeglichen. Die Messungen unter Last und die thermische Prüfung am bestückten Prototyp stehen noch aus.

Vier LED-Kanäle sind für ca. 5 A je Kanal und 1 kHz PWM vorgesehen. Versorgung **nur im 12-V-Bordnetz**. Transientenfestigkeit, thermische Belastung und Signalqualitaet am fertigen Entwurf verifizieren.

Der gemeinsame ACT45B/SRF0504-Footprint hat Kupferpads fuer beide Gehaeuse, aber Pastenfenster fuer TDK. Fuer automatische Bourns-Bestueckung ist die Pastenschablone anzupassen. Die Bauteile sind elektrisch nicht identisch.

## Historisches Änderungsprotokoll

Die folgenden Abschnitte dokumentieren Zwischenstände. Dort als offen bezeichnete Routingprobleme sind nicht automatisch aktuelle Befunde; maßgebend ist das oben verlinkte Review.

## Rev 0.6 – Bestückungsdruck und Wärmefallen nach Inbetriebnahme Rev 0.5 (11.12.2026)

Befunde beim Handlöten von Prototyp 1 (Rev 0.5):

- **Wärmefallen:** Die GND-Flächen verbinden Pads massiv (`connect_pads yes`), 0603-Teile an der großen Massefläche ließen sich kaum löten. Die GND-Pads aller 0603-Widerstände/-Kondensatoren/-LEDs und der SOT-23-Teile (Q5, Q9, Q10, Q12, D3–D6, D23, D24) haben jetzt eine Pad-Einstellung Wärmefalle (`zone_connect 1`, Spalt 0,5 mm, Steg 0,5 mm aus der Zone). 56 Pads.
- Bewusst massiv gelassen: C26 (Eingangskondensator im Schaltknoten-Loop von U4, Induktivität klein halten), C5/C6 (1206/1210), sowie R3, R12, R16, R38, C10, C28 – dort passte nur ein Steg (DRC „starved thermal“).
- **Bestückungsdruck:** R39 hatte keinen sichtbaren Bezeichner (nur F.Fab) und war vom benachbarten R40/D13 nicht zu unterscheiden. R39 sitzt jetzt über R39, C2 direkt unter C2, D13 unter D13 (vorher zwischen R37 und Q8), Q8 links zwischen seinen beiden Anschlusspins.
- Nicht geändert: R24–R31, C11–C14, D3–D6 (Taster-Block) bleiben nur auf F.Fab, weil der freie Streifen die J5-Pinbeschriftung BTN1–4/GND trägt. Position siehe Bestückungsplan.
- DRC: 0 Fehler, 0 offene Pads, 0 Footprint-Fehler; 6 Warnungen wie bisher (BTN-Texte 0,6 mm, Lagenmarker „4“ auf B.Cu).

## Rev 0.6 – Layout R52–R59, Bereinigung (08.12.2026)

- **Bauteilangaben:** MPN/Hersteller auf die Lagerteile (LCSC, Mouser, DigiKey) umgestellt; Alternativen als MPN2. D11/D12 SM6T30CA statt SM6T27CA, LEDs LTST-C190/C193 (MPN2 KT-0603), BAV99,215, C20 GRT188R61H225KE13D (50 V). Netzliste unverändert.
- **Layout (Alex):** R52–R59 platziert, IN/DEN/DSEL von Q1/Q2 über die Vorwiderstände geführt; DEN_B/DSEL_B, VIN1/2_ADC, IS_A_ADC, Taster und DIAG_LED neu geroutet.
- **Bereinigung:** IS_A-Via auf das Bahnende zentriert; VIN2_ADC auf In2.Cu bis Via-Mitte geführt (Überstand 0,18 mm entfernt); F.Cu-Stummel hinter den Vias von Q2-DEN/Q2-DSEL entfernt; 57 Koordinaten mit Fließkommaresten (z. B. 102,350001) eingerastet; J1 um 0,02 mm zurück auf die ursprüngliche Lage (Bahnende +3V3 wieder mittig).
- **Bestückungsdruck:** Referenzen um Q1/Q2 und R52–R59 neu gesetzt (Q1, R11, R12, R21, R47, R55–R59, D14, Y1), „J1 SWD MCU“ senkrecht rechts neben J1, alte Hinweislinie von Q1 entfernt; R1/R4/R9 (180°) und R13/C32 (270°) lesbar gedreht. Keine Silkscreen-Warnungen mehr.
- **Nacharbeit (Alex):** J1 um 0,7 mm nach oben, PWM_0 auf F.Cu um J1 herum, NRST/SWDIO/SWCLK neu angebunden; DEN_B/DSEL_B auf 0,15 mm neu geführt; BLE_LED0/1-Abstand auf In2.Cu korrigiert; GND-Teilflächen über zusätzliche Vias angebunden, Restfläche In2.Cu (ca. 144/76,5) per Sperrfläche (nur Kupferfüllung gesperrt, Vias erlaubt) entfernt.
- **Bestückungsdruck D13:** nach Drehung um 180° Referenz links oben an D13 gesetzt (überlappte Q8).
- Prüfung: ERC 0; DRC siehe „Aktueller Stand“; Netzliste Schaltplan ↔ PCB 0 Abweichungen; Zonen neu gefüllt. Prüfkopie und Berichte in `rev06_validation/`.

## Rev 0.6 – Schaltplan optisch bereinigt (08.12.2026)

Nur Darstellung, keine elektrische Änderung. Prüfung: KiCad-Netzliste vor/nach verglichen (Bauteile, Netznamen und Knoten identisch), ERC 0. PCB nicht angefasst.

- LED Outputs: BTS7020-Ausgänge Q1/Q2 (OUT0/OUT1) als Leitungen zu den P-FETs Q3/Q4/Q6/Q11 gezogen statt nur per Label; je IC eine bewusste Kreuzung ohne Junction (OUT0 → unterer, OUT1 → oberer Kanal). C29–C32 direkt an den Leitungen. Netznamen OUT_A0/OUT_A1/OUT_B0/OUT_B1 bleiben.
- LED Outputs: sichtbare Description von R41–R44 ausgeblendet (überlagerte sich), Beschriftung D7–D10 waagerecht links der Diode (lief über Leitung/Blattrand), Q12 vom Schriftfeld weg, Referenzen R10/R13/R14 und Kondensatortexte C27–C32 freigestellt.
- Power Supply: doppelte Labels V_IN_A (lag auf Q8) und V_MCU (auf Knoten D1/D2) entfernt – Netz ist über Power-Symbole benannt. Werte D13/D14 und C5–C8/C26 von Leitungen/Texten weg.
- MCU: doppelte +3V3-Labels an D5 und C9 entfernt, Debug-UART J11 → PA2/PA3 gezogen, DEN_A-Label versetzt (berührte ERR_LED), R34-Referenz von der Leitung, Wert D17 wie bei D22 ausgeblendet.
- Bewusst gelassen: Labels an Blockgrenzen (BLE-Steuersignale, NRST → J1, I2C1_SCL von PA8, PWM → Anzeige-LEDs), überlappende Pinbeschriftung der Eagle-Symbole J3/J4/J6–J10 (Bibliotheksgrafik), Referenzen B1/I1, IS_x_ADC-Label am Bus-Eintrag.

## Rev 0.6 – Strommessung BTS7020 mit Schottky-Klemmung (06.12.2026)

**Ziel:** Mehr Messsignal für die Laststrommessung. Mit 1,2 kΩ und Teiler 4,7 k/1 k lagen bei 5 A nur ca. 0,24 V am ADC.

| Bauteil | Rev 0.5 (PCB) | Rev 0.6 |
|---|---|---|
| R18, R20 (R_SENSE) | 180 Ω, 0603 | 1,8 kΩ 1 %, 0603, ≥ 0,2 W Anti-Surge (z. B. Panasonic ERJ-P03) |
| R17, R19 | 4,7 kΩ | 4,7 kΩ (Vorwiderstand zum ADC, unverändert) |
| R50, R51 | (nur Schaltplan, 1 kΩ) | entfallen |
| D23, D24 | – | BAT54S (Nexperia BAT54S,215), SOT-23: Pin 1 GND, Pin 2 +3V3, Pin 3 ADC-Knoten |
| C1, C2 | 1 nF | 1 nF (unverändert, τ mit 4,7 kΩ ≈ 4,7 µs) |

Auslegung (Infineon BTS7020-2EPA Rev 1.11, Kap. 9; k_ILIS typ. 3700):

- Normalbetrieb: U_ADC = I_L / 3700 × 1,8 kΩ → 5 A: **2,43 V**, 1 A: 0,49 V, 0,5 A: 0,24 V. k_ILIS-Toleranz ±4,1 % bei 4 A, ±12 % bei 1 A → Kalibrierung pro Kanal.
- Fehler: I_IS(FAULT) min. 4,4 mA → U_IS ≥ 7,9 V, begrenzt auf V_S − ca. 1 V → ADC geklemmt (≈ 3,6 V). **Firmware wertet ADC ≥ ca. 3,0 V als Fehler/Überstrom** (entspricht typ. ca. 6,2 A).
- R_SENSE > 820 Ω erfüllt (Datenblatt nennt keine Obergrenze); V_S − V_IS ≥ 1 V bis ca. 6 A bei 12 V erfüllt.
- Klemmstrom je Knoten durch die IS-Stromquelle begrenzt: 2,2 mA bei I_IS(FAULT) max., 3,6 mA bei I_IS(SAT) max. Nur zwei Knoten (A/B) → max. ca. 7 mA in +3V3. Der NCP730 kann nicht senken; der Grundverbrauch von MCU (144 MHz), Proteus und LEDs liegt im Betrieb darüber. IS ist nur bei DEN = HIGH aktiv, also nur bei laufender MCU. Ableitwiderstand nicht vorgesehen; 3V3 im Fehlerfall am Prototyp messen.
- STM32C5: PC2/PC3 erlauben keine positive Injektion, Pin max. 4,0 V im Analogmodus → Schottky nötig (BAV99/Silizium wäre zu hoch).
- Verlustleistung R_SENSE: ca. 110 mW im Dauerfehler bei 14,4 V, max. ca. 230 mW bei I_IS(SAT) (nur hohe V_S). Daher 0603 mit 0,2 W Anti-Surge statt Standard-0603.
- Leckstrom der BAT54S steigt mit der Temperatur und erzeugt einen Offset über 4,7 k + 1,8 k; bei Kalibrierung berücksichtigen.

Layout:

- R18/R20 bleiben im 0603-Footprint an der bisherigen Position. Der zwischenzeitlich im Schaltplan gewählte 1206-Footprint passt nicht: an R18 kollidiert er mit PWM_1 und dem Courtyard von R45, an R20 mit der Q2-GND-Führung und R19/C28.
- D23 bei (154,5 / 83,75) neben R17/C1, D24 bei (158,75 / 88,75) an der IS_B_ADC-Durchkontaktierung, jeweils nahe am MCU-Eingang. Anbindung: IS_x_ADC 0,15 mm, +3V3/GND 0,25 mm; D23 +3V3 an bestehende Via (153,6 / 82,25), D24 +3V3 über neue Via in die In2-+3V3-Fläche, GND je über eigene Via.
- Bestückungsdruck: D23 senkrecht rechts neben dem Bauteil, D24 rechts unterhalb.
- Prüfung: ERC 0; DRC 0 Fehler, 0 offene Verbindungen, keine neuen Warnungen; Zonen neu gefüllt, keine GND-/3V3-Inseln ohne Anbindung; Netzliste Schaltplan ↔ PCB verglichen.

## Rev 0.5 – Fertigungsstand 03.12.2026

**Fertigungsdaten Rev 0.5:** [Gerber- und Bohrdaten als ZIP](manufacturing/2026-12-03_rev05/CAN_LED_Dimmer_Rev05_Gerber.zip) · [Fertigungshinweise](manufacturing/2026-12-03_rev05/README.md). Ersetzt Rev 0.4.

- Ausgangs-FET-Beschaltung neu platziert: Z-Dioden D7–D10 direkt am FET, Gateführung nur auf F.Cu, COUT C29/C31/C32 versetzt.
- Klemmen vorne beschriftet, Lötstoppstege an Q1/Q2/U4 verbreitert, Bestückungsdruck geordnet ([Layout-Review](docs/design/REVIEW_LAYOUT_2026-12-03.md)).
- Vias: 125 × 0,45/0,3 mm, 300 × 0,6/0,3 mm. Fehler-LED D22/R49 an PB10, RTS/CTS für Hardware-Flusssteuerung gekreuzt.
- ERC 0. DRC: 0 Fehler, 0 offene Verbindungen; 6 Warnungen (5 × Schrifthöhe 0,6 mm der Zusatztexte vor J5, bewusst ungespiegelte Lagenmarker-„4“).

## Rev – VE.Can-RJ45 statt Klemmen J3/J4 (30.11.2026)

**Aktueller Stand:** Platine 100 × 80 mm (vorher 100 × 75 mm, nach unten verlängert). CAN-Anschluss wie bei der CAN-Relaiskarte über zwei RJ45-Buchsen (VE.Can, Victron).

### Änderungen
- **Schaltplan (MCU - Bluetooth - CAN):** J3/J4 (TBP02R2-381-02BE) ersetzt durch RJ45 `RJ45_8P8C` (Amphenol RJHSE-5380, ohne Magnetics), Symbol aus der Relaiskarte in `CAN LED Dimmer-eagle-import.kicad_sym` übernommen (SHIELD-Pin seitlich versetzt, damit kein Pinname überlappt). Belegung VE.Can: Pin 7 = CAN-H, Pin 8 = CAN-L, Pin 3 = GND, Pins 1/2/4/5/6 offen (NC). J3/J4 parallel zum Durchschleifen. Symbol-UUIDs von J3/J4 beibehalten.
- **Schirm:** neues Netz `CAN_SHIELD`, R46 1 MΩ ∥ C25 4,7 nF/100 V (0603) auf GND – wie Relaiskarte (R8/C19).
- **Layout:** Footprint `RJ45_Amphenol_RJHSE5380` und 3D-Modell `RJHSE5380_kicad.step` aus der Relaiskarte übernommen. J3 (187,0/66,25) und J4 (187,0/86,05), Rotation −90°, Öffnung nach Osten bündig zur Platinenkante.
- **CAN-Routing:** L1 → J3 als Paar auf F.Cu (0,25 mm), Zuführung zu Pin 7/8 von unten. CAN-H weiter auf F.Cu zu J4, CAN-L über die Durchkontaktierung von J3 auf B.Cu zu J4 – die topologisch unvermeidbare Kreuzung liegt im Lagenwechsel (wie Relaiskarte). Schirmpads beider Buchsen auf B.Cu verbunden (Bahn vor den Kontaktreihen, Geometrie wie Relaiskarte), Anbindung an R46/C25 links unter J4.
- **Platine +5 mm:** Unterkante 127,5 → 132,5 mm, untere Befestigungs-Sperrflächen und alle GND-Flächen mitgezogen, J6 (Versorgung) samt Stitching-Vias um 5 mm nach unten, Zonen J6-1.1/J6-4.1 angepasst. Neue GND-Stitching-Vias im unteren Streifen.
- **J5 (Taster BTN1–4) an die Südkante** (123,7/128,6, Öffnung nach Süden) – an der Ostkante ist neben zwei RJ45 und J6 kein Platz mehr. Der komplette Eingangsblock (Serien-R R28–R31, Pull-ups R24–R27, C11–C14, ESD D5/D6/D4/D3) sitzt direkt darüber, je Kanal eine Spalte, lokal fertig geroutet; +3V3 als Schiene oberhalb.
- Bestückungsdruck: „VE.Can“ zwischen den Buchsen, Rückseite „H7 L8 G3“ und Pinbezeichnungen BTN1…GND unter J5, Legende links neben J5. U2-Referenz verschoben.

### Nicht umgesetzt / offen
- **GPIO_BTN1–4 und +3V3 zum Eingangsblock sind noch nicht geroutet** (Luftlinien zum MCU, Pins 20–23). Vorher waren die GPIO-Leitungen ebenfalls offen, die +3V3-Zuführung ist neu offen.
- Referenzen der 0603-Teile und der BAV99 im Eingangsblock nur auf F.Fab (zu dicht für Bestückungsdruck), stattdessen Legende auf F.Silkscreen. Footprint-Grafiken von BAV99 und C berühren sich (5 silk_overlap-Warnungen).
- **Schaltplanfehler (vorbestehend):** Das Label `<NO NET>` verbindet GPIO_BTN3 (R26/R30/C13/D4, U3 Pin 22) mit U3 Pin 39 und U1 Pin 7. Bitte prüfen und eigenes Netz `GPIO_BTN3` vergeben.
- DRC: in den geänderten Bereichen keine Freiraum-/Kurzschlussfehler; die übrigen Meldungen (u. a. DSEL_B/IS_B_ADC-Kurzschluss, Courtyard-Überlappungen, C1 fehlt im Layout) bestanden schon vorher. ERC unverändert gegenüber Vorstand.

## Rev – VIN A/B an den High-Side-Treibern getauscht (30.11.2026)

- **Schaltplan (Alex):** VS (Pin 15) von Q1 jetzt an V_IN_B, von Q2 an V_IN_A. Kanal 1/2 werden damit aus Eingang B (J6 Pin 7/8, F2, Q7) versorgt, Kanal 3/4 aus Eingang A (J6 Pin 1/2, F1, Q8). Achtung Firmware: VIN1_ADC (R37) misst jetzt die Versorgung von Kanal 3/4, VIN2_ADC (R39) die von Kanal 1/2.
- **Layout:** Pad 15 und Thermal-Vias von Q1/Q2 auf die neuen Netze gesetzt. Die Versorgung läuft wieder über B.Cu-Flächen, jetzt kreuzungsfrei: „Power V_IN_B“ von den Vias an Q7 als ca. 5 mm breiter Streifen (x 141,5–146,6) hoch zu Q1, „Power V_IN_A“ von Q8 nach oben zu Q2. Drei GND-Stitching-Vias bei x 142 entfernt. Keine offenen V_IN-Verbindungen, keine Inseln.
- **Offen (vorbestehend):** Die DEN_B-Bahn auf In2.Cu (y 103,65) läuft durch die V_IN_B-Vias an Q7 (Kurzschluss im DRC) und ist zu Via (149,3/106,35) nicht fertig; DSEL_B-Bahn zu nah an R39. Beides muss beim Fertigrouten der Q2-Steuerleitungen gelöst werden.

## Rev – Routing SWD/Bluetooth, Polygone 45°, Fehlerbehebungen (01.12.2026)

- **Polygone:** „Power V_IN_A“ und „Power V_IN_B“ (B.Cu) haben nur noch 45°-Fasen statt 90°-Ecken; ein schiefes Segment in der J6-Fläche begradigt.
- **Schaltplan:** Die drei leeren Labels (`<NO NET>`) entfernt. Netze jetzt `EE_WC` (U1 Pin 7, U3 Pin 39) und `GPIO_BTN3` (U3 Pin 22, R26, R30, C13, D4). Layout entsprechend umbenannt. ERC: nur noch vorbestehende Meldungen.
- **Designregeln:** Rule Area „IC1_Fanout“ (153,6/55,8 bis 164,0/69,6). Darin gelten für Bahnen und Vias 0,1 mm Bahnbreite und 0,1 mm Abstand (nicht gegenüber Flächen, damit keine Lötstoppbrücken entstehen). Ausserhalb gilt weiter 0,15/0,15. Grund: Die inneren Pads des WIRL-BTLE (1,2-mm-Raster) lassen sich nur mit 0,1-mm-Bahnen zwischen den Pads entflechten. Kein VIPPO/Via-in-Pad nötig; die Fertigung muss 0,1/0,1 mm können.
- **Routing (F.Cu/In2/B.Cu):**
  - J2 (SWD zum BLE-Modul IC1): SWDIO, SWCLK, RST und +3V3 (B.Cu zum C9-Via).
  - Alle benötigten IC1-Pads zum STM32 U3: RX, TX/UART, PA9, RTS, CTS, MODE_0, MODE_1, RST und LED0/LED1 (über In2 weiter zu D15/D16).
  - J1 (SWD des STM32): SWDIO, SWCLK, NRST, +3V3.
  - Die U3-Pins 49–51 (links) werden über versetzte Vias angefahren.
- **C21** (Abblockung U3 Pin 48) gedreht/verschoben auf (157,43/68,40); Topologie +3V3-Via → C21-Pad 2 → Pin 48, GND über eigenes Via. Referenz vom eigenen Umriss weg.
- **IS_A:** Das vorbestehende Via (147,3/71,0) lag im Pad-Feld von J1 und wurde ersetzt (F.Cu von R18 Pad 2 → Via 143,9/71 → B.Cu nach 147,3/75,35).
- **Entfernt:** isolierte +3V3/GND-Vias bei x 148/142 im neuen Routing-Kanal. Zwei GND-Vias bei x 163,6 wurden nach x 164,1 versetzt.
- **Q2-Steuerleitungen:**
  - Die DEN_B-Bahn auf In2, die durch die V_IN_B-Vias lief (Kurzschluss), ist entfernt.
  - Ebenso das tote DSEL_B-Stück an R39.
  - DEN_B, DSEL_B, IN0_B und IN1_B sind dort jetzt als Luftlinien offen und werden beim Routen der Q2-Steuerleitungen neu gezogen.
- **Tasterblock:** C11–C14 um 0,15 mm und R24–R26 um 0,2 mm nach rechts, gegen sich berührende Bestückungsdruck-Umrisse. R27 bleibt wegen des Courtyards von Q8.
- **DRC:**
  - 189 Meldungen (vorher 208), davon 22 Fehler.
  - Im BLE/SWD-Bereich gibt es keine Freiraum-, Kurzschluss- oder Lötstoppfehler.
  - Die verbleibenden Fehler bestanden schon vorher:
    - R19/C2 überlappen (IS_B-Kurzschluss mit GND).
    - V_MCU-Via an C6 und bei 173,3/89,6.
    - Courtyards R9/R10, Q12/R14, R5/R1, C4/Y1/C3, Q11/R14, R6/Q4.
    - Doppel-Via 166/126.
  - 78 offene Verbindungen (noch nicht geroutet: Tasterblock, I2C, CAN, Q1/Q2-Steuerleitungen u. a.).

## Rev – Entflechtung U3 links/unten: Treiber-Steuerleitungen, PWM, ADC, Quarz (01.12.2026)

- **Geroutet (F.Cu, In2.Cu, B.Cu; 0,15 mm, 45°):**
  - Q1 ↔ U3: IN0_A, IN1_A, DEN_A, DSEL_A, dazu IS_A (Q1 → R18 und R17).
  - Q2 ↔ U3: IN0_B, IN1_B, DEN_B, DSEL_B. An Q2 sitzen die Vias in einer Reihe bei x 143,0 (kein Via-in-Pad), an U3 stehen sie versetzt im Bauteilkörper. IS_B ist neu geführt (Q2 → R19, Abzweig zu R20).
  - PWM_0–PWM_3: U3 → Gate-Widerstand / Pull-down / LED-Vorwiderstand.
  - Messleitungen IS_A_ADC, IS_B_ADC, VIN1_ADC und VIN2_ADC (U3 → R17, C2/R19, R37/R38, R39/R40).
  - Quarz: PH0/PH1 kurz auf F.Cu zu Y1/C3/C4; C3 und C4 haben eigene GND-Vias.
  - BOOT0 → R45.
- **Entfernt:** die alten, fragmentierten Stücke dieser Netze aus dem Eagle-Import (u. a. Bahn auf In1/GND, Mikrosegmente).
- **NRST:** Die B.Cu-Bahn endet jetzt an einem Via im U3-Körper (160,70/78,10); von dort geht es auf F.Cu zu Pin 7 und C24. Damit bleibt der Bereich unter den unteren U3-Pins frei.
- **Platzierung:** C2 von y 106,55 nach 108,85 verschoben. Vorher überlappte C2 Pad 1 (GND) mit R19 Pad 2 (IS_B) – das war der Kurzschluss IS_B/GND im DRC. GND von C2 jetzt über ein eigenes Via.
- **Abweichungen zur Regel „unter dem Quarz nur OSC“:** F.Cu unter Y1 ist frei. Auf In2/B.Cu laufen einige Signale unter dem Quarz, abgeschirmt durch die durchgehende GND-Lage In1. In2 wird im Bereich der +3V3-Fläche für Signale genutzt (Lage heißt „inner signals“); die +3V3-Fläche bleibt zusammenhängend.
- **DRC:**
  - 133 Meldungen (vorher 189), 12 Fehler, alle vorbestehend: V_MCU an C6/U4, Courtyards R9/R10, Q12/R14, R5/R1, C4/Y1/C3, Q11/R14, R6/Q4.
  - Offene Verbindungen 78 → 33: Taster, I2C, CAN, +3V3-Anbindungen an U3, VCAP, DIAG_LED, LED_IND, +5V/V_MCU-Rest.

## Rev – UART-Debug J11, Routing Rest um U3, +3V3-Einspeisung (01.12.2026)

- **UART-Debug wie auf der Relaiskarte:**
  - J11, Stiftleiste 1×3, 2,54 mm. Belegung: 1 = GND, 2 = TX (PA2 = USART2_TX), 3 = RX (PA3 = USART2_RX), 3,3-V-Pegel.
  - Schaltplan: Blatt „MCU – Bluetooth – CAN“, links neben U3, mit Labels `UART_TX`/`UART_RX`.
  - Layout: rechts neben U3 bei (173/76), Beschriftung „GND TX RX“ und „UART“ im Bestückungsdruck.
- **Geroutet:**
  - Taster GPIO_BTN1–4: U3 → B.Cu/In2 → Pull-ups R24–R27.
  - I2C (SDA/SCL mit R32/R33) und EE_WC zum EEPROM U1.
  - CAN_TX, CAN_RX, CAN_STBY zum Transceiver U2.
  - VCAP → C20, DIAG_LED → D17 → R36.
  - LED_IND_1–4.
  - UART → J11.
- **Abblockung an U3:**
  - Pins 64, 13, 19 und 32 gehen jeweils nur über ihren Kondensator (C22, C23, C16, C17).
  - Jeder Kondensator hat ein eigenes +3V3-Via zur In2-Fläche.
  - Die alten I2C/CAN-Stücke (u. a. Vias in Pads) wurden ersetzt.
- **+3V3-Einspeisung:** B1 (LDO) → C8 → Via → B.Cu → Via in die +3V3-Fläche (In2). Die Fläche war vorher nicht mit dem Regler verbunden. Die Fläche hat zusätzlich eine 45°-Ausbuchtung über dem Via an C8. Die Pull-ups im Tasterblock werden aus diesem Knoten versorgt.
- **GND-Vias ergänzt:** R40 (Spannungsteiler VIN2) hatte keine Masseverbindung mehr.
- **DRC:**
  - 126 Meldungen, 12 Fehler, alle vorbestehend (V_MCU/+5V-Bereich an U4/C6, Courtyards).
  - Offen sind noch 5 Verbindungen, alle im Bereich +5V/V_MCU am Schaltregler U4 (Eagle-Reste); werden als Nächstes bereinigt.
  - ERC: 19 Meldungen, alle vorbestehend (vorher 21, PA2/PA3 jetzt beschaltet).

## Rev – Schaltregler nach Relaiskarte, Bündelung Taster/ADC, 45°-Pad-Abgänge (02.12.2026)

- **Kondensatoren LM5166 (U4) und NCP730 (B1), Abgleich mit der Relaiskarte:**
  - C5: 4,7 µF, jetzt mit 50 V X7R 1206 spezifiziert (Eingang bis 24 V plus Transienten; wie Relaiskarte C1).
  - **Neu C26: 100 nF 50 V X7R 0603** direkt an VIN (Pin 2), HF-Schleife Pin 2 → C26 → Pin 5/EP kurz auf F.Cu (wie Relaiskarte C2). C5 sitzt dahinter.
  - C6: 47 µF/1206 → **100 µF/10 V X5R 1210** (TDK C3225X5R1A107M250AC, Footprint aus der Relaiskarte).
    - Auslegung nach dem Energiepaket-Kriterium der Relaiskarte: Die 300-mA-PFM-Stufe (R23 = 56,2 kΩ bleibt, Lastbedarf hier < 300 mA) hat einen Spitzenstrom von max. 0,825 A.
    - Daraus folgen rechnerisch ca. 18 µF wirksame Kapazität für ≤ 125 mV Schritt bei 30 V Eingang.
    - Ein 100-µF-1210 liefert ca. 23 µF wirksam, also ca. 95 mV; das bisherige 47-µF-1206 hätte bei 5 V DC-Bias deutlich weniger gehabt.
  - C7/C8 (LDO-Ein-/Ausgang): 1 µF → **4,7 µF/25 V X5R 0603** (wie Relaiskarte C4/C5, NCP730-Stabilität).
  - Neue Footprints in `CAN_LED_Dimmer-layout.pretty`: `C_1210_TDK_C3225`, `C_0603_CAPC1608X85`; 3D-Modell `C_1210_3225Metric.step`.
- **Layout Schaltregler neu (alle Eagle-Reste der Netze V_MCU, +5V, ILIM entfernt):**
  - Eingang: Topologie Quelle → C5 → C26 → Pin 2. V_MCU kommt von D1/D2 über einen B.Cu-Stamm (x 173,6, 0,4 mm). EN (Pin 7) wird über die Oberkante von U4 und ein Via auf B.Cu versorgt.
  - ILIM: Pin 3 → R23 kurz, zwischen den Pads von C26 und C5 hindurch. R23 ist jetzt rechts von C5 senkrecht angeordnet.
  - Ausgang: I1 → +5V-Fläche → C6 (1210). VOUT-Abgriff (Pin 8) direkt am C6-Pad.
  - Stamm C6 → C7 → B1. Zweig zum CAN-Transceiver per Via unter C6, B.Cu → C19 → U2 Pin 3.
  - GND-Vias an C26, C5, C6, R23. Alte GND-Stitching-Vias am alten C5-Platz entfernt.
  - Sperrfläche: keine fremden Signale mehr unter U4/I1/SW-Knoten.
- **Tasterleitungen GPIO_BTN1–4 als Bus:**
  - Vier parallele Bahnen auf In2 (Raster 0,5 mm, 45°) von U3 (Vias neben den Pins 20–23) über einen Kanal westlich des Reglers zum Tasterblock. Je Spalte ein Via unter dem Pull-up R24–R27.
  - Die +3V3-Versorgung des Tasterblocks läuft parallel zum Bus.
- **ADC-Leitungen** (IS_A/IS_B/VIN1/VIN2_ADC) neu, über Vias im U3-Körper auf B.Cu zusammengefasst. Lokale Verbindungen R39–R40, R38–R37, R19–C2 auf F.Cu.
- **+3V3-Einspeisung** (C8-Via → Fläche In2) und +5V-Zweig zum CAN neu und kurz.
- **45°-Regel an Pads:**
  - CANL an L1 Pin 3: Der 90°-Knick ist ersetzt; die Bahn läuft senkrecht neben L1 hoch und verlässt Pad 3 unter 45° genau an der Padecke. CANH geht gerade in Pad 4.
  - Alex hatte CANL in KiCad bereits angepasst; diese Variante ist durch die Eckenvariante ersetzt.
  - +3V3 an U2/C18 bereinigt.
  - 53 Null-/Doppelsegmente aus dem Eagle-Import gelöscht, verbliebene 90°-Ecken angefast.
  - Totes CANL-Via (172/57) entfernt.
- **Nicht umgesetzt / offen:**
  - Die Bestückungsdruck-Umrisse von U4 und C26 berühren sich (Bibliotheksgrafik).
  - Die übrigen Bestückungsdruck-Meldungen (vorbestehend) folgen im nächsten Schritt.
  - Ecken an Vias (BLE_LED0/1, V_IN_A) sind belassen.
- **DRC:**
  - 92 Meldungen, 7 Fehler, alle vorbestehend: Courtyards R9/R10, Q12/R14, R5/R1, C4/Y1/C3, Q11/R14, R6/Q4. Keine Freiraum- oder Kurzschlussfehler.
  - **0 offene Verbindungen.**
  - ERC 19 (unverändert, vorbestehend).

## Rev – Eingangs-Leistungspolygone, Bestückungsdruck (02.12.2026)

- **Eingang J6 → Sicherung → Verpolschutz (beide Zweige):**
  - Die J6-Flächen (Net-(J6-1.1), Net-(J6-4.1)) gibt es jetzt auf F.Cu **und** B.Cu, deckungsgleich. Die Sicherungen F1/F2 (THT) werden damit über beide Lagen gespeist (10 A).
  - Den Hals der J6-1.1-Fläche zwischen F1 und J6 von ca. 3,8 mm auf ca. 4,9 mm verbreitert. Die Kanten bleiben 45°.
- **TVS (D11/D12) und Entkopplungsdioden (D1/D2) an V_IN_A/V_IN_B:**
  - Bisher hingen sie an langen 0,15–0,18-mm-Bahnen, sodass die TVS praktisch unwirksam waren. Diese Bahnen sind entfernt.
  - **Neue Flächen** (Priorität 11/12, Kanten 45°):
    - „Power V_IN_A TVS/D1“ (B.Cu): an „Power V_IN_A“ angeschlossen.
    - „Power V_IN_B TVS/D2“ (B.Cu) und „Power V_IN_B TVS/D2 top“ (F.Cu): Die F.Cu-Fläche verbindet die Q7-Source-Fläche über den freien Streifen unter Q7 mit D12/D2.
  - Jedes Anodenpad (D11.2, D12.2, D1.A, D2.A) hat einen 1-mm-Stummel und zwei Vias 0,6/0,3 auf die B.Cu-Fläche.
  - Die GND-Pads der TVS haben je einen 1-mm-Stummel und zwei GND-Vias.
  - D13.C ist per Via auf die V_IN_A-Fläche angebunden.
- **Abtastung VIN2_ADC (R39):** Der Abgriff von V_IN_B an R39.2 geht jetzt kurz nach oben in die Q7-Source-Fläche (vorher über die entfernte TVS-Bahn).
- **V_MCU-Stamm** (D1/D2 → U4) ab y 91 von B.Cu auf In2 verlegt, damit die B.Cu-Flächen unter J6/F1/F2 frei sind. Das VIN1_ADC-Bündel bleibt unverändert.
- Doppeltes GND-Via (166/126 auf 166,1/125,75, Bohrung auf Bohrung) entfernt.
- **Bestückungsdruck:**
  - 29 Referenzen ohne Überlappung neu platziert, jeweils direkt am eigenen Bauteil: B1, C4, C6, C7, C9, C10, C15, C16, C18–C20, D14, D19, D21, L1, Q5, Q12, R7, R11, R15–R19, R21, R36, R41, R43, R45.
  - Elf auf dem Kopf stehende Referenzen gedreht (D1, D2, D11, D12, D17, U1, U4, C17, C24, R32, R33), sodass alle waagerecht oder von unten lesbar sind.
  - Neu: J6-Beschriftung „IN B / GND / IN A“ neben dem Stecker (F.Silkscreen) und je Pinreihe auf der Rückseite (B.Silkscreen, gespiegelt).
  - Neu: Revisionstext „CAN LED Dimmer Rev 0.1 (12/2026)“ an der Unterkante.
- **Nicht umgesetzt / offen:**
  - 14 Hinweise „silk_overlap“ betreffen nur Bauteilumrisse aus der Bibliothek, die sich wegen dichter Platzierung berühren (R24–R26/D3/D4/D6/C12, R2/R3/R41, R7/R42, R15/R16/R44, Q5/D19, Q12/D21, C9/C10, U4/C26/I1). Die Footprint-Grafik wurde bewusst nicht geändert.
  - 1 Hinweis „silk_over_copper“: Y1-Umriss an C3.2, wird nur von der Maske beschnitten.
- **DRC:**
  - 45 Meldungen, 7 Fehler, alle vorbestehend (Courtyards wie zuvor). 23 „lib_footprint_mismatch“ (vorbestehend).
  - **0 offene Verbindungen**, keine Freiraumfehler.
  - Keine Inseln in V_IN_A, V_IN_B, GND, J6-1.1 und J6-4.1 (Skriptprüfung der gefüllten Flächen).

## Rev – J6-Flächen neu, Quarz-Lastkondensatoren, Eckenbereinigung (02.12.2026)

- **J6-Flächen neu gezeichnet** (Net-(J6-4.1) „blau“ und Net-(J6-1.1) „orange“, jeweils F.Cu und B.Cu deckungsgleich):
  - Statt des schmalen Hakens läuft jetzt ein breites Band von der J6-Pinreihe zum Sicherungspin. Blau ist ca. 8,8 mm breit, Orange ca. 6,8 mm; alle Kanten 45°.
  - Abstände zu den GND-Pins von J6 sowie zu den Vias an R46/C25, D1/D2 (V_MCU) und den GND-Vias jeweils ≥ 0,4 mm. Die Sicherungsbohrungen (NPTH) werden über den Zonenabstand ausgespart.
  - Die bisher namenlosen Zonen heißen jetzt „Power Net-(J6-4.1)“ und „… bottom“.
- **Quarz Y1:** C4 lag mitten unter dem 7×5-mm-Quarzgehäuse und war damit nicht bestückbar (Courtyard-Fehler).
  - C4 sitzt jetzt links neben Pin 1 (Y1 → C4 auf einer Linie). C3 steht senkrecht neben Pin 3 (U3 → C3 → Y1 auf einer Linie).
  - Beide GND-Pads haben ein eigenes Via.
  - Die zwei GND-Vias unter dem Quarz sind entfernt (Regel: keine Vias unter dem Quarz).
  - PH1 läuft jetzt unterhalb des Quarzgehäuses und geht senkrecht in Pin 1.
  - Damit entfallen die Courtyard-Fehler C4/Y1 und Y1/C3.
- **Ecken und Kleinstsegmente:**
  - Gate-Leitungen Q4/Q11 neu gezogen: Q-Gate → R6/R14 → R4/R13 und D10 ohne µm-Segmente. Die Gate-Vias sind um 0,1 mm versetzt, damit B.Cu sauber unter 45° ankommt.
  - R37-Abgriff (V_IN_A) mit 45°-Fase.
  - BLE_LED0-Ecke am Via angefast.
  - Doppelte F/B-Verbinder im V_IN_A-Viafeld (138–140/102–104) gelöscht; die B.Cu-Fläche verbindet die Vias.
  - Überflüssiger V_IN_B-Stummel an R39 entfernt.
- **Nicht umgesetzt / offen:**
  - BLE_LED1: Die 90°-Ecke am Via bleibt, weil neben IC1 Pin 17/18 kein Platz für die Fase ist.
  - 5 Courtyard-Überlappungen von 0,14–0,19 mm (R9/R10, R5/R1, R6/Q4, R14/Q11, R14/Q12) bleiben. Sie stammen aus der Kanalplatzierung. Ein Verschieben würde die 5-A-Leistungsführung der Kanäle verändern; für die Bestückung ist das unkritisch.
- **DRC:**
  - 43 Meldungen, 5 Fehler (die genannten Courtyards).
  - 0 offene Verbindungen, keine Freiraumfehler.
  - Keine Inseln in GND, V_IN_A/B, J6-1.1/4.1, PH0/PH1.

## Rev – Leistungsteil, EMV/Masse, DRC/ERC-Bereinigung (02.12.2026)

- **Alex' Änderung übernommen:** Die J6-Flächen auf F.Cu (blau/orange) hast du in KiCad neu gezogen. Die B.Cu-Kopien sind auf deine Umrisse angeglichen.
- **Leistungsteil:**
  - **Neu C27/C28: 100 nF 50 V X7R 0603 an VS (Pin 15) von Q1/Q2** (CVS laut Datenblatt BTS7020-2EPA, Kap. 10; fehlte bisher).
    - Schaltplan: LED Outputs, je eigener Zweig mit Notiz.
    - Layout: C27 direkt über Q1, mit 0,5-mm-Bahn auf ein VS-Via in Pin 15. C28 unter Q2, per Via auf die V_IN_A-Fläche. GND jeweils mit eigenem Via.
  - **LED_OUT_1–4 und Net-(Q8-D)** zusätzlich auf B.Cu als Flächenkopie. Unter den Drain-Laschen von Q3, Q4, Q6, Q11 und Q8 je 9 thermische Vias (0,6/0,3 mm, Raster 1,5 mm).
    - Ergebnis: doppelter Kupferquerschnitt für 5 A je Kanal und Wärmeabfuhr der TO252 auf die Rückseite.
    - Q7 hat keine Vias: Unter der Lasche liegt auf In2 der Tasterbus.
  - Geprüft und belassen:
    - VS-Viafelder von Q1/Q2: je 12 Vias.
    - Engstelle der V_IN_B-Fläche auf B.Cu: ca. 5 mm bei 10 A, nach IPC-2221 etwa 20 K Erwärmung.
    - OUT_A0/A1/B0/B1: nur F.Cu, 2,4–3 mm breit, kurz; auf B.Cu liegen dort Signale.
- **EMV/Masse:**
  - 85 zusätzliche GND-Stitching-Vias: überall dort, wo die GND-Flächen auf F.Cu, B.Cu und In2 mehr als 5 mm von einem GND-Via entfernt waren. Das betrifft vor allem den Rand hinter den RJ45-Buchsen, den Kanalbereich und die Längsseite der CAN-Leitungen. Mindestabstand der Vias 4 mm; Quarz und Regler sind ausgenommen.
  - R45.1 (BOOT0-Pulldown) hatte eine F.Cu-GND-Insel; jetzt mit eigenem GND-Via.
  - CAN: L1 → J3 läuft als Paar auf F.Cu (0,5 mm Raster). J3 → J4 ist CANH auf F.Cu und CANL auf B.Cu (je über die THT-Pins, ohne Vias). Das ist wegen der Pinreihenfolge der RJ45 so gelöst und für CAN bis 1 Mbit/s unkritisch.
  - B.Cu-Leitungen über Aussparungen in In2 (ADC-Bündel, PWM_3, CAN_SHIELD) sind langsam beziehungsweise statisch. Sie bleiben, weil In1 als durchgehende Massefläche darunter liegt.
- **DRC/ERC-Bereinigung:**
  - **C1 (1 nF, IS_A_ADC-Filter) fehlte auf der Platine.** Er war beim Commit „moved STM32 to board“ verloren gegangen. Jetzt sitzt er neben R17 mit eigenem GND-Via; Netzliste Schaltplan ↔ Platine ist identisch.
  - J3, J4 und C26 hatten keine Schaltplan-Verknüpfung (path); ergänzt.
  - Courtyards: R10 und R5 um 0,2 mm nach unten verschoben; Überlappung mit R9/R1 ist behoben. Zuleitungen sind neu unter 45° geführt.
  - Footprints aus der Bibliothek aktualisiert:
    - 21 R/C (CAPC1608/RESC1608/CAPC3216): nur Courtyard und Grafik, Pads unverändert.
    - U1 (EEPROM): Pad-Maskenrand 0,1 → 0,025 mm wie in der Bibliothek, EP mit 4 Pastenfenstern.
    - IC1: Die Bibliothekskopie hatte die Antennen-Sperrfläche mit falschem Ursprung; dort korrigiert.
  - ERC:
    - 8 freie MCU-Pins (PA0, PA1, PB0, PB1, PB2, PB10, PC4, PC5) mit No-Connect markiert.
    - PWR_FLAG an V_IN_A, V_IN_B, GND, V_MCU, +5V und +3V3 (Symbol in der Projektbibliothek).
    - Pin-Matrix: Bidirectional ↔ Power output erlaubt (Eagle-Import typisiert Leistungspins als bidirectional).
    - Zwei lose Drahtenden gekürzt.
    - Die Symbole WIRL-BTLE, EEPROM und IND_SMMS0630 in der Projektbibliothek sind an die Schaltplankopien angeglichen.
- **Offen / Hinweise:**
  - **BTS7020-2EPA ist ein 12-V-Baustein:** VS max. 28 V, Betrieb 6–18 V (bis 28 V erweitert). Für 24-V-Bordnetze (Ladespannung bis 28,8 V) ist er nicht geeignet; bei 24 V den 24-V-Typ der PROFET-Familie vorsehen.
  - **TVS SM6T27CA:** Standoff 23,1 V, Klemmspannung ca. 37,5 V. Das passt zu 12 V; bei 24 V würde die TVS im Ladebetrieb leiten.
  - **Sicherung:** Jeder Eingang speist zwei Kanäle (bis 2 × 5 A). Nennstrom der Sicherung F1/F2 prüfen.
  - Laut Datenblatt empfohlen, im Schaltplan nicht vorhanden: RGND 47 Ω in der GND-Leitung von Q1/Q2 und COUT 10 nF an den Ausgängen. Bei Bedarf nachrüsten.
  - 3 Courtyard-Überlappungen von 0,19 mm (R6/Q4, R14/Q11, R14/Q12) bleiben: Ein Verschieben würde auf Q5/Q12 und deren Nachbarn durchschlagen. Für die Bestückung unkritisch.
  - 14 Hinweise „silk_overlap“ (Bibliotheksumrisse bei dichter Platzierung), 1 „silk_over_copper“ (Y1 an C3).
  - 1 „lib_footprint_mismatch“ (U1): geometrisch identisch, vermutlich nur Formatunterschied.
  - BLE_LED1: 90°-Ecke am Via (kein Platz).
- **Prüfstand:**
  - DRC: 19 Meldungen, 3 Fehler (die genannten Courtyards), 0 offene Verbindungen, keine Freiraumfehler.
  - ERC: 0.
  - Netzliste: Schaltplan = Platine (129 Bauteile).
  - Keine Inseln in GND, V_IN_A/B, +3V3, LED_OUT, J6-Netzen.

## Rev – RGND/COUT an den High-Side-Schaltern, 12 V, Sicherungen (02.12.2026)

- **Festlegung (Alex):**
  - Einsatz nur im 12-V-Bordnetz; 24 V entfällt.
  - Sicherungen 10 A oder 15 A. Gewählt sind 15 A je Eingang, weil jeder Eingang zwei Kanäle à 5 A speist; eine 10-A-Sicherung liefe bei Volllast an der Nenngrenze.
  - Der Halter 01530008Z ist für Mini-Flachsicherungen bis max. 15 A / 32 V. Das steht im Feld „Description“ von F1/F2 (Schaltplan und Platine).
- **Neu laut Datenblatt BTS7020-2EPA (Kap. 10):**
  - **R47/R48: RGND 47 Ω (0603)** zwischen GND-Pin 1 von Q1/Q2 und Masse; neue Netze Net-(Q1-GND)/Net-(Q2-GND).
    - R47 sitzt rechts unter Q1. Pin 1 ist zwischen den Steuerleitungen von Q1 und PWM_1 eingeschlossen, deshalb läuft die Verbindung (0,2 mm) unten um R42/PWM_1 herum. Das ist unkritisch, weil RGND nur den Ruhe-/Logikstrom führt.
    - R48 sitzt unter Q2. Beide haben ein GND-Via am anderen Pad.
  - **C29–C32: COUT 10 nF/50 V X7R (0603)** an OUT_A0, OUT_A1, OUT_B0, OUT_B1, jeweils direkt neben den Ausgangspins in der Ausgangsfläche, mit eigenem GND-Via.
  - Schaltplan (LED Outputs): RGND waagerecht unter Pin 1, COUT als eigene Zweige mit Label und Notizen.
  - Neuer Projekt-Footprint `R_0603_RESC1608X60`.
- Eine überflüssige Verbindung im VS-Viafeld von Q1 (90°-Ecke) ist gelöscht.
- **Prüfstand:**
  - ERC 0.
  - Netzliste Schaltplan = Platine (135 Bauteile).
  - DRC: 20 Meldungen, 3 Fehler (die bekannten Courtyards R6/Q4, R14/Q11, R14/Q12), 0 offene Verbindungen. Neu ist 1 silk_overlap (Umriss R48 an R20, Bibliotheksgrafik).
  - Keine Inseln in GND, OUT_A0/A1/B0/B1, V_IN_A/B.

## Rev – Review 02.12.2026 abgearbeitet (02.12.2026)

Grundlage: `REVIEW_KICAD_2026-12-02.md` mit Nachweisen in `review_2026-12-02/`. Alex' parallele Änderungen (R17/R18/R40/R47 verschoben, IS_A neu geführt, VIN1_ADC/PWM/DSEL_A/IN*_A angepasst) sind übernommen.

### Befunde

- **R02-01 (isolierte IS_A-Segmente):** War durch Alex' Neuführung von IS_A bereits erledigt, die verwaisten Segmente sind weg. Der Messpfad IS_A bleibt unverändert.
- **R02-02 (Werte/Felder):** Die PCB-Werte und -Beschreibungen sind aus der aktuellen Netzliste übernommen: C5 4.7u/50V, C7/C8 4.7u/25V sowie die Beschreibungen von C5–C8 und C26–C28. Bei C5–C8 und C26–C32 sind die fehlenden Felder CATEGORY, PACKAGE_SIZE, PACKAGE_TYPE, SUBCATEGORY und TYPE ergänzt. Der Schaltplan war bereits korrekt.
- **R02-03 (Fremdsignale unter Y1):** PWM_2, PWM_3, IN0_B, IN1_B, VIN2_ADC und IS_B_ADC sind um eine Sperrfläche aus Y1, C3 und C4 herum neu geführt, auf allen Lagen. Unter dem Quarz liegen auf F/In2/B keine Fremdsignale und keine Vias mehr. Die +3V3-Fläche auf In2 reicht weiter unter Y1; als Versorgungsebene ist das gewollt.
  - Die Neuführung von IS_B_ADC hatte zuerst die +3V3-Insel um C8/B1/C23/U3.13 von der In2-Fläche abgeschnitten (DRC: 1 offene Verbindung). Behoben: Der Lagenwechsel liegt jetzt bei (156.40/88.45) und die In2-Bahn bei x = 156.40, sodass die Fläche das Via (155.05/91.24) wieder anbindet.
- **R02-04 (Breitensprung Net-(Q1-GND)):** Die Bahn ist durchgehend 0,18 mm breit, das 0,20-mm-Stück ist entfernt.
- **R02-05 (Courtyard/Silk):**
  - Die drei Courtyard-Überlappungen sind behoben. Dafür sind Q11 um x −0,2 und Q12 um x +0,2 verschoben, samt Tab-Vias und Bahnen. R6 ist um x +0,2 verschoben und Q5 neu ausgerichtet; Q4 bleibt, weil Pad 1 sonst OUT_A0 berührt.
  - Die Referenzen von R8 (lag auf R47) und Q12 (lag auf D21) sind neu platziert.
- **R02-06 (Mikrosegmente in Pads):** 137 Segmente, die vollständig in einem Pad desselben Netzes lagen, sind entfernt; am Kupfer ändert das nichts. Zwei davon (C8.2, +3V3) wurden nach der Netzprüfung zurückgeholt. Der 90°-Knick von PWM_1 im Pad R7.1 ist durch einen 45°-Abgang ersetzt.

### Bewusst nicht geändert

- Die +3V3-Brücken auf B.Cu (155.05/91.24 → 161.60/85.40 und 147.9/62.0 → 153.35/65.60), RGND/COUT und alle Leistungs-/Thermikanbindungen.
- Die MOSFET-Padnummerierung (Pad 3 = Drain-Tab) und die Designregeln.

### Verbleibende DRC-Warnungen (0 Fehler, 0 offene Verbindungen)

- 14× silk_overlap: Konturen aus den Bibliotheksfootprints, die sich bei dichter 0402/0603-Bestückung berühren. Behebbar wären sie nur durch Ändern der Footprint-Grafik, und das ist nach Regel nicht erlaubt.
- 2× silk_over_copper: Der Pin-1-Kreis von Q1 an R47.1 und der Kreis von Y1 an C4.2. KiCad schneidet diese Stellen beim Plot an der Lötstoppmaske ab.
- 1× lib_footprint_mismatch U1: Pads und Grafik sind identisch mit `CAN_LED_Dimmer-layout.pretty`, die Abweichung liegt in Attributen bzw. Texten. Bei Bedarf in KiCad per „Footprint aus Bibliothek aktualisieren“ (nur U1) angleichen.

Prüfung: DRC `_backup_vor_ki_aenderung/drc_r37.txt`, Netzlistenparität (488 Knoten, nur Unterschiede in der Schreibweise von „/“), alle Winkel 45° bis auf den bekannten Via-Abgang BLE_LED1.

## Rev – Montagebohrungen, Bestückungsdruck, Logo, Lagenmarker (02.12.2026)

### Montagebohrungen

- **Befund:** Die vier M3-Bohrungen fehlten auf der Platine. Vorhanden waren nur die Sperrflächen „M3 screw clearance“ (Ø 6,4 mm). Die Bohrungen kamen aus dem Eagle-Import als Platzhalter-Footprints `UNK_HOLE_*` ohne Schaltplansymbol. Sie wurden vermutlich beim Aktualisieren der Platine aus dem Schaltplan entfernt.
- **Neu:** H1–H4 als `MountingHole:MountingHole_3.2mm_M3` (NPTH Ø 3,2 mm, wie bei der Relaiskarte):
  - Position jeweils mittig in den Sperrflächen, 4 mm vom Rand: (99,5/56,5), (191,5/56,5), (99,5/128,5), (191,5/128,5).
  - Die Footprints sind als „nur Platine“ markiert und ohne Stückliste/Bestückdatei. So werden sie beim Aktualisieren aus dem Schaltplan nicht mehr gelöscht.
  - Kein Konflikt mit Courtyards oder Kupfer. Die Klemmen J7–J10 liegen zwischen H1 und H3.

### Bestückungsdruck

- **Ausgänge:**
  - „OUT n“ heißt jetzt „CHn OUT“.
  - Neben jeder Pinreihe steht vorne „LED+“ bzw. „GND“, senkrecht zwischen Klemme und MOSFET.
  - Hinten steht zwischen den Pinspalten „CHn LED+“ bzw. „GND“, gespiegelt.
- **Eingang J6:**
  - Vorne „+12V CH1/2“, „GND“, „+12V CH3/4“.
  - Hinten „+12V B“ mit „CH1/2“ und „+12V A“ mit „CH3/4“.
  - Zuordnung: Eingang B (Pin 7/8, F2) versorgt Kanal 1/2, Eingang A (Pin 1/2, F1) Kanal 3/4.
- **LEDs:** „D18 CH1“ bis „D21 CH4“ (Kanalanzeigen), „D16 BLE0“, „D15 BLE1“, „D17 DIAG“. Die Einzelreferenzen dieser LEDs sind dafür ausgeblendet.
- **Programmierschnittstellen:** „SWD MCU“ an J1 (U3), „SWD BLE“ an J2 (IC1).
- **J5:** Vorne keine Pinbeschriftung, weil der Bereich vor den Pins unter dem Klemmengehäuse liegt. Es bleiben der Hinweis „J5: BTN1-4, GND“ und die Rückseitenbeschriftung.

### Logo, Projektname, Revision

- Das Camper-Logo `Camper_PCB_Logo_9mm` (9 × 6,23 mm) ist aus der Relaiskarte in `CAN_LED_Dimmer-layout.pretty` übernommen. Es sitzt als Footprint LOGO1 oben links bei (103,9/53,25), nur Platine.
- Rechts daneben stehen „CAN LED Dimmer“ (1,2 mm) und „Rev 0.1  12/2026“ (1,0 mm). Der bisherige Schriftzug unten wurde entfernt.
- Unter dem Logo liegen zwei abgedeckte GND-Stitching-Vias; das ist für den Druck unkritisch.

### Lagenmarker

- Die Ziffern „1“ bis „4“ stehen als Kupfertext auf F.Cu, In1.Cu, In2.Cu und B.Cu (alle gleich orientiert, B.Cu bewusst nicht gespiegelt). Sie liegen oben rechts nebeneinander bei x 175,2/177,2/179,2/181,2, y 54,4, Höhe 1,5 mm.
- Darum herum liegt die Sperrfläche „Lagenmarker“ (174,0–182,4 × 52,9–55,9) auf allen Lagen: keine Flächen, Bahnen oder Vias. So bleiben die Ziffern auch auf den Innenlagen frei stehen.
- Die Stelle liegt außerhalb der Antennen-Sperrzone von IC1. Daneben steht der Bestückungsdruck „L1-4“.
- Prüfung: Im Gerber bzw. Durchlicht muss jede Lage genau ihre Ziffer zeigen.

### Prüfung

DRC `_backup_vor_ki_aenderung/drc_r39.txt`: 0 Fehler, 0 offene Verbindungen. Es bleiben dieselben 17 Warnungen wie zuvor (14× Bibliotheks-Silk, 2× silk_over_copper Q1/Y1, U1 lib_footprint_mismatch). Die Zonen nach dem Laden in KiCad neu füllen (B).

## Rev – SMD-Attribute für Bestückungsexport ergänzt (02.12.2026)

- Befund R2-01 aus `REVIEW_KICAD_2026-12-02_R2.md` behoben: 105 PCB-Footprints mit ausschließlich SMD-Kupferpads besitzen jetzt `(attr smd)`.
- In den 89 betroffenen unterschiedlichen lokalen Bibliotheksdateien ist das Attribut ebenfalls ergänzt; mehrere Bauteile verwenden denselben Footprint. U1s Bibliothekskopie war bereits korrekt.
- Ausschließlich Attributzeilen ergänzt. Bestehende Kupfergeometrie, Pads, Netze, Platzierung, Schaltplan und Designregeln unverändert; byteweiser Vergleich mit den gesicherten Ausgangsdateien bestätigt dies.
- Der Positionsexport mit `--smd-only` enthält jetzt 122 statt 17 Bauteile; alle 105 zuvor fehlenden Referenzen sind enthalten.
- Frischer DRC mit neu gefüllten Zonen und Parität: 0 Fehler, 0 offene Verbindungen, 17 DRC-Warnungen sowie 1 Paritätswarnung. Die U1-Bibliothekswarnung ist verschwunden. Offen bleiben Bestückungsdruck, der nicht gespiegelte B.Cu-Lagenmarker „4“ und C6s Datenblattfeld.
- Nachweise, Diagnose-Positionsdatei und Sicherungen: `smd_attribute_fix/`. Der Export ist noch keine vollständige Bestückungsfreigabe.

## Rev – BLE-UART: RTS/CTS gekreuzt für Hardware-Flusssteuerung (02.12.2026)

- Grundlage: `REVIEW_BLE_RTS_CTS_HARDWARE_FLOW_CONTROL_2026-12-02.md`. Befund bestätigt: Vorher lag Modul-/RTS (Ausgang) auf PA12 und Modul-/CTS (Eingang) auf PA11. Mit USART1-AF7 wären das Ausgang an Ausgang und Eingang an Eingang gewesen.
- **Schaltplan:** IC1 Pad 17 /RTS → U3 Pin 44 (PA11, USART1_CTS) und IC1 Pad 16 /CTS → U3 Pin 45 (PA12, USART1_RTS). Dafür sind nur die beiden Drahtzüge umgelegt; die bisherige Drahtkreuzung entfällt. ERC 0.
- **PCB:**
  - U3-Pads 44/45 haben ihre Netze getauscht.
  - BLE_RTS läuft von Pad 17 östlich um die Padspalte 16–14 des Moduls herum (F.Cu, 0,1 mm, innerhalb IC1_Fanout, ohne Via). BLE_CTS geht direkt in die linke Spur.
  - DRC: 0 Fehler, 0 offene Verbindungen; PCB-Padnetze stimmen mit der Netzliste überein.
- **Firmware:** USART1 mit Hardware Flow Control RTS/CTS, PA11 = CTS, PA12 = RTS, beide AF7. Die Pinliste in `outputs/can_bom_pinout_20261202/` ist angepasst.
- **Lagenmarker:** „4“ auf B.Cu bleibt bewusst ungespiegelt (Alex), damit alle vier Ziffern in Durchsicht/Gerber gleich orientiert sind. Der Hinweis aus Review R2 ist damit erledigt.
- **Offen:** Prüfung in CubeMX und Hardwaretest der Flusssteuerung in beide Richtungen am Prototyp.

## Rev – Fehler-LED D22 „ERR“ an PB10 (03.12.2026)

- **Schaltplan** (`MCU - Bluetooth - CAN.kicad_sch`):
  - U3 Pin 29 / PB10 war unbenutzt; dort sitzt jetzt das Label ERR_LED statt des NC-Flags.
  - Neuer Zweig unter der DIAG-LED, aufgebaut wie D17/R36: ERR_LED → D22 (rote Chip-LED 0603, wie D16) → R49 1 kΩ (0603) → GND.
  - ERC 0.
- **Layout:**
  - D22 und R49 stehen senkrecht direkt rechts neben U3 in der bisher freien Lücke zwischen den Pins 24–29 und J11. Die Lücke liegt zwischen der VCAP-Bahn (y 73,25) und der BTN4-Bahn (y 76,75).
  - PB10 führt mit einer 0,2-mm-Bahn auf kurzem Weg mit 45°-Knick zur Anode, die Kathode horizontal zu R49.
  - R49 hat sein eigenes GND-Via (0,6/0,3) rechts oben bei (171,85/74,35), abseits der +5V-Bahn auf B.Cu.
  - Kein bestehendes Bauteil und keine bestehende Bahn wurde verschoben.
- **Bestückungsdruck:**
  - Beschriftung „D22 ERR“ senkrecht zwischen R49/C16 und J11; R49-Referenz unter dem Bauteil.
  - C16- und C17-Referenzen sind versetzt. Die J11-Referenz ist ausgeblendet und steckt jetzt im Text „J11 UART“.
- **Firmware:** PB10 = GPIO_Output, Push-pull, aktiv HIGH, Start LOW. Die Pinliste (MD, CSV und Excel im Projektordner und unter `outputs/`) ist angepasst.
- **Prüfung:** DRC `_backup_vor_ki_aenderung/drc_r44.txt` mit 0 Fehlern und 0 offenen Verbindungen; dieselben Warnungen wie vorher (14× Bibliotheks-Silk, 2× silk_over_copper, bewusst ungespiegelter Lagenmarker „4“). PCB-Padnetze gegen frische Netzliste: 485 Pads, 0 Abweichungen.
- **BOM:** +1 rote Chip-LED 0603 (wie D16) und +1 Widerstand 1 kΩ 0603. Die Excel-BOM unter `outputs/` ist noch nicht nachgezogen.

## Rev – Signal-Vias 0,45/0,3 statt 0,45/0,2 (03.12.2026)

- **Ziel:** Alle Signal-Vias bekommen eine 0,3-mm-Bohrung. Eine Kostenersparnis gegenüber 0,45/0,2 mm ist nicht pauschal belegt; siehe aktuelles Via-Review und JLCPCB-Fertigungsgrenzen. Der Durchmesser bleibt bei 0,45 mm, der Restring wird damit 0,075 mm (JLCPCB: 0,05 mm Minimum, 0,075 mm empfohlen).
- **Projekt:** Mindestrestring in den Designregeln von 0,1 auf 0,075 mm gesenkt. Standard-Via aller Netzklassen jetzt 0,45/0,3. Abstandsregeln unverändert, auch Bohrung–Kupfer 0,25 mm.
- **PCB:** 137 Vias von 0,45/0,2 auf 0,45/0,3 umgestellt; die 301 Leistungs- und GND-Vias (0,6/0,3) bleiben unverändert.
- **Verschoben:** 8 Vias waren mit der größeren Bohrung 0,006–0,022 mm zu nah an fremdem Kupfer. Sie sind um 0,04–0,05 mm verschoben; die angeschlossenen Bahnenden sind so mitgezogen, dass alle Winkel 45° bleiben:
  - IN1_B (→ 142,75/100,55), B.Cu-Knick bei x 139,15 angepasst
  - IS_B_ADC (→ 156,45/88,45 und → 162,85/80,55)
  - DIAG_LED (→ 149,60/66,75)
  - CAN_RX (beide Vias der B.Cu-Brücke 0,05 mm nach oben, F.Cu-Bahn mit)
  - IN0_B (→ 142,89/105,04)
  - PWM_3 (→ 137,20/110,31)
- **Übernommen:** Alex' Neuführung von BLE_RTS/BLE_CTS am BLE-Modul aus KiCad ist übernommen.
- **Prüfung:** DRC `_backup_vor_ki_aenderung/drc_r45.txt` mit 0 Fehlern und 0 offenen Verbindungen; dieselben 17 Warnungen wie vorher. Eigenprüfung: Jede 0,3-mm-Via-Bohrung hält ≥ 0,25 mm zu fremdem Kupfer auf allen Lagen.
- **Testkopie:** Der Vorabtest liegt in `_via_test_0p3/`, nicht versioniert, und kann gelöscht werden.

## Rev – Ausgangs-FET-Beschaltung (Alex) geprüft, Bestückungsdruck nachgezogen (03.12.2026)

- **Prüfung von Alex' Layoutänderung:**
  - Z-Dioden D7–D10 sitzen jetzt direkt über Q3/Q4/Q6/Q11. Polung stimmt: Anode an Gate, Kathode an Source (OUT_x). Die Gate-Source-Klemmschleife ist kurz.
  - R1/R4/R9/R13 (3,3 kΩ) liegen weiterhin zwischen Gate und Source; COUT C29–C32 liegen weiterhin an OUT_x/GND.
  - Alle Netze stimmen, 0 offene Verbindungen.
- **Korrigiert:**
  - Q3-Gatebahn hatte einen 90°-Knick mit 0,15-mm-Kleinstsegment (125,95/60,90 → 126,10/60,90). Neu durchgehend 45° von D7-A bis x 126,10, dann senkrecht zum Gate.
  - Verwaistes Via Net-(Q6-G) bei (123,5/88,5) aus der alten Gateführung entfernt.
- **Hinweis (nicht geändert):** C32 (COUT OUT_B1) sitzt jetzt bei Q6, ca. 7 mm von den Q2-Ausgangspins entfernt. C29–C31 liegen direkt am Treiber. Für die Klemmung am BTS-Ausgang wäre die Position am Pin günstiger; elektrisch sonst unkritisch.
- **Bestückungsdruck:**
  - Q3/Q4/Q6/Q11-Referenzen links neben die Z-Dioden; sie lagen vorher auf den D-Anoden.
  - D7-Referenz rechts neben D7 (senkrecht), D10-Referenz oberhalb von D10.
  - Projektname/Rev-Zeile 0,5 bzw. 1,2 mm nach oben, damit sie nicht in D7 laufen.
  - Referenzen C28, C31, R14, Q12 und Q5 neu gesetzt; die dazugehörigen, nun überflüssigen Zuordnungslinien entfernt.
- **Prüfung:** DRC `_backup_vor_ki_aenderung/drc_r47.txt`: 0 Fehler, 0 offene Verbindungen, keine Silk-Überlappungen mehr. Verbleibend: die 5 bekannten Schrifthöhenwarnungen J5 und die bewusst ungespiegelte „4“.

## Sicherungen

Git-Historie bleibt in `.git` erhalten. Alte lokale Dateihistorie, manuelle Sicherungen und veraltete Berichte liegen ausserhalb des Projekts unter `../KiCadProject-Archiv/`. Neue KiCad-Sicherungen weiterhin verwenden; sie wurden nicht deaktiviert.

Lokale Benutzereinstellungen (`*.kicad_prl`) bleiben erhalten und werden von Git ignoriert.
