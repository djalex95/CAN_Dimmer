# CAN LED Dimmer

KiCad-10-Projekt fuer einen vierkanaligen CAN-/Bluetooth-LED-Dimmer.

## Projekt oeffnen

`CAN LED Dimmer.kicad_pro` oeffnen. Bibliotheken und 3D-Modelle sind projektlokal ueber `${KIPRJMOD}` eingebunden.

## Dateien

| Datei / Ordner | Inhalt |
|---|---|
| CAN LED Dimmer.kicad_sch | Hauptblatt / Hierarchie |
| MCU - Bluetooth - CAN.kicad_sch | Controller und Kommunikation |
| Power Supply.kicad_sch | Spannungsversorgung |
| LED Outputs.kicad_sch | Ausgangsstufen |
| CAN LED Dimmer.kicad_pcb | Aktueller Layoutstand |
| CAN LED Dimmer.kicad_dru | Benutzerdefinierte Designregeln |
| CAN LED Dimmer-eagle-import.kicad_sym | Bauteilbibliothek, aus Import weiterentwickelt |
| CAN_LED_Dimmer-MCU.kicad_sym | STM32C552RET6_GROUPED |
| CAN_LED_Dimmer-layout.pretty | Projekt-Footprints |
| 3dmodels | Modelle fuer Platine und Bibliotheks-Footprints |
| sym-lib-table / fp-lib-table | Bibliothekszuordnungen |

## Weiterbearbeitung

Zielcontroller: STM32C552RET6 im LQFP64. Bibliotheksaenderungen werden nicht automatisch in bereits platzierte Symbole und Footprints uebernommen. Aktualisierungen gezielt aus den Bibliotheken uebernehmen, danach Verbindungen sowie ERC/DRC pruefen.

Das Projekt ist ein Arbeitsstand, keine Fertigungsfreigabe. Fruehere ERC-/DRC-Ergebnisse gelten nicht automatisch fuer aktuelle Aenderungen. Die Bereinigung hat weder Schaltung noch Layout geaendert.

Vier LED-Kanaele, vorgesehen ca. 5 A je Kanal und 1 kHz PWM; Versorgung 12 V, optional 24 V. Transientenfestigkeit, thermische Belastung und Signalqualitaet am fertigen Entwurf verifizieren.

Der gemeinsame ACT45B/SRF0504-Footprint hat Kupferpads fuer beide Gehaeuse, aber Pastenfenster fuer TDK. Fuer automatische Bourns-Bestueckung ist die Pastenschablone anzupassen. Die Bauteile sind elektrisch nicht identisch.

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

## Sicherungen

Git-Historie bleibt in `.git` erhalten. Alte lokale Dateihistorie, manuelle Sicherungen und veraltete Berichte liegen ausserhalb des Projekts unter `../KiCadProject-Archiv/`. Neue KiCad-Sicherungen weiterhin verwenden; sie wurden nicht deaktiviert.

Lokale Benutzereinstellungen (`*.kicad_prl`) bleiben erhalten und werden von Git ignoriert.
