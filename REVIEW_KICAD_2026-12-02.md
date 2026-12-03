# KiCad-Review CAN LED Dimmer – Übergabe an KI-Agenten

Stand: 02.12.2026. Gegenstand sind die gespeicherten Dateien, nicht ungespeicherte Editoränderungen. **Nur Review: Original-Schaltplan, PCB, Bibliotheken und Designregeln wurden nicht verändert.** Änderungen fanden ausschließlich in ausdrücklich benannten Diagnosekopien statt. Dieser Bericht erteilt keine pauschale Änderungsfreigabe.

## Ergebnis und Prioritäten

Die funktionalen Last- und Versorgungsnetze sind plausibel aufgebaut; der unabhängige Vergleich der verbundenen Pin-Gruppen zwischen exportierter Schaltplannetzliste und PCB ergab keine Abweichung. Es gibt keine aktuellen DRC-Kurzschluss-, Abstands- oder Bahnbreitenmeldungen. Die einzige offene Verbindung wird durch **zwei isolierte IS_A-Restsegmente** verursacht, nicht durch eine unterbrochene Strommessung zwischen Q1 und R18/R17.

| ID | Priorität | Befund | Weiterbearbeitung |
|---|---|---|---|
| R02-01 | P2, Bereinigung | Zwei isolierte IS_A-Segmente erzeugen zwei dangling-Warnungen und eine offene Verbindung | Gezielt entfernen; Test in Kopie bestätigt |
| R02-02 | P2, vor Bestückungsdaten | C7/C8: PCB 1 µF, Schaltplan 4,7 µF/25 V; C5 ohne vollständige Spannungsspezifikation im PCB | Sollwerte klären und gezielt synchronisieren |
| R02-03 | P2, Richtlinienabweichung | Fremdsignale im Quarzbereich auf In2/B.Cu; Relaiskarte schließt rückseitiges Routing unter Y1 aus | Ausnahme dokumentieren oder bei autorisierter Überarbeitung entflechten |
| R02-04 | P3, Layoutstil | Einzelner echter Breitenwechsel außerhalb eines Pads im RGND-Zweig Q1 | Nur erwähnen; keine Breiten-/Regeländerung im Rahmen dieses Auftrags |
| R02-05 | P3, Dokumentation/Fertigung | Drei Courtyard-Überlappungen, Bestückungsdruck, U1-Bibliotheksabweichung | Details unten; nicht durch Regelabschwächung verstecken |
| R02-06 | P3, optional | Viele kleine Pad-intern liegende Segmente und von Flächen überdeckte Bahnen | Kandidaten, keine automatische Löschliste |

P2 bedeutet hier einen konkreten Bereinigungs-/Konsistenzpunkt oder eine Abweichung vom gewünschten Layoutstandard. Ein nachgewiesener Ausfall der Leistungsfunktion wurde nicht gefunden. Stromtragfähigkeit und thermische Dauerlast sind mit diesem geometrischen Review nicht freigegeben.

## 1. Prüfbasis und Reproduzierbarkeit

- KiCad CLI/pcbnew **10.0.6**; Original-DRC mit `--refill-zones --schematic-parity --all-track-errors --format json`, ohne `--save-board`.
- ERC und XML-Netzliste frisch aus `CAN LED Dimmer.kicad_sch` exportiert.
- 135 Footprints, 940 gerade Leiterbahnsegmente, 436 Vias. Keine geometrisch exakt doppelten Segmente gleicher Lage und gleichen Netzes gefunden.
- Git-Basis: `9506e6ea93b829ac721cd3c744b334d5f74ad788`; PCB war bereits vor Review lokal geändert. Die Arbeitskopie ist maßgebend, nicht nur der Commit.
- PCB SHA-256: `28AFAF862A502EE94E30145932929E07547458FA51E0AEAAF46577A18D071DC1`.
- Alle sieben geprüften Originaldateien mit Hashes: [source_hashes.json](review_2026-12-02/source_hashes.json). Vor Übernahme von Befunden prüfen, ob diese Hashes noch gelten.
- Evidenz: [DRC](review_2026-12-02/drc.json), [ERC](review_2026-12-02/erc.json), [Netzliste](review_2026-12-02/netlist.xml), [Geometrie mit UUIDs](review_2026-12-02/geometry.json).

### Frisches Prüfergebnis

| Rubrik | Ergebnis |
|---|---:|
| ERC | 0 Meldungen |
| DRC-Verstöße ohne Konnektivität/Parität | 24: 3 Fehler, 21 Warnungen |
| Offene Verbindungen | 1 Fehler, isolierter IS_A-Rest |
| Schaltplanparität | 14 Warnungen: 3 Werte, 11 Felder |
| Summe aller DRC-Rubriken | 39 Meldungen, davon 4 Fehler |
| Clearance / track_width / shorting_items | jeweils 0 |
| Segmentwinkel außerhalb 0/45/90°, 2 µm Toleranz | 0 |

Die 24 Verstöße bestehen aus 3 `courtyards_overlap`, 2 `track_dangling`, 15 `silk_overlap`, 3 `silk_over_copper`, 1 `lib_footprint_mismatch`. Frühere README-Angaben „0 offene Verbindungen“ sind für den aktuellen gespeicherten Stand nicht zutreffend.

## 2. Unnötige Leiterbahnen

### R02-01 – sicher isolierter Rest, nicht neu verbinden

Netz `/LED Outputs/IS_A`, F.Cu, Breite jeweils 0,15 mm:

| UUID | Start → Ende in mm | Länge |
|---|---|---:|
| `2884e152-7be7-424c-8850-227bce7995b2` | (142,9475; 71,0000) → (142,9163; 71,0000) | 0,0312 mm |
| `e7ad8e73-1374-4fc0-8704-4f618a2df54d` | (143,0511; 71,1036) → (142,9475; 71,0000) | 0,1465 mm |

Diese zusammen nur ca. 0,178 mm langen Stücke haben keinen Bauteilanschluss. Der tatsächlich benötigte Weg lautet:

`Q1.4 (141,6155; 76,5000) → F.Cu → Via (143,1511; 76,5036) → B.Cu → Via (146,8511; 79,7536) → F.Cu → R18.2 → R17.2`.

**Isolierter Nachweis:** Ausschließlich die zwei UUIDs in `without_orphan.kicad_pcb` gelöscht. Nach Neufüllen: **22 Verstöße und 0 offene Verbindungen**; die beiden dangling-Warnungen verschwinden, die übrigen 22 Verstöße bleiben. Siehe [Testbericht](review_2026-12-02/drc_without_orphan.json). Original unverändert. Späterer Agent: keine neue Leitung zum Rest legen, keine Messleitung Q1→R18 entfernen.

### Notwendige 3,3-V-Brücken ausdrücklich erhalten

Zwei B.Cu-Verbindungen wirken bei alleiniger Betrachtung der In2-Versorgungsfläche redundant:

1. C8-/LDO-Seite: Via (155,0511; 91,2410) → (155,0511; 90,9036) → (160,5511; 85,4036) → Via (161,6011; 85,4036), ca. **9,17 mm**, 0,15 mm.
2. J2-/BLE-Seite: Via (147,9000; 62,0000) → (148,1000; 62,2000) → (149,9475; 62,2000) → Via (153,3511; 65,6036), ca. **6,94 mm**, 0,30 mm.

**Nicht löschen.** Gemeinsamer Entfernungstest der sechs Segmente zusätzlich zum IS_A-Rest erzeugt nach Neufüllen **zwei offene +3V3-Verbindungen und ein dangling-Via** bei (161,6011; 85,4036). Die DRC-Verweise liegen einerseits bei J2 (147,9; 62,0), andererseits am MCU-/Versorgungszweig um (161,6; 82,1). Geometrische Überdeckung von Via-Mittelpunkten durch gespeicherte Flächen bedeutet weder eine gemeinsame zusammenhängende Fläche noch einen gesicherten Anschluss nach Neufüllen.

Evidenz: [Entfernte UUIDs im Negativtest](review_2026-12-02/test_removed_uuids.json), [DRC des Negativtests](review_2026-12-02/drc_without_redundant.json). `without_redundant.kicad_pcb` ist absichtlich elektrisch unvollständig und **keine Vorlage für die Übernahme**.

### R02-06 – weitere Bereinigung nur optional und lokal

164 Segmente haben beide Mittellinien-Endpunkte innerhalb desselben gleichnamigen Kupferpads; Beispiele sind acht kurze VS-Verbindungen innerhalb Q1.15 sowie viele Mikrostücke an R12, R27 und U3.54/59. Vollständige Liste: [pad_contained_segments.json](review_2026-12-02/pad_contained_segments.json). Die Prüfung betrachtet Endpunkte, nicht die komplette Bahnkontur. Sie beweist daher nicht, dass jedes Segment ohne geometrische Wirkung löschbar ist.

Weitere 84 Mittellinien liegen bei einer Abtastung mit 21 Punkten in gleichnamiger gespeicherter Zonenfüllung: [zone_candidates.json](review_2026-12-02/zone_candidates.json). Viele sind kurze GND-Anschlüsse oder Leistungs-/Via-Anbindungen. **Keine pauschale Entfernung:** kurze Abblock-Massewege und definierte Pad-/Via-Anbindungen sind zweckmäßig. Eine gleichnamige Fläche ersetzt nicht automatisch deren Funktion. Ebenso sind die F/B-Leistungsflächen und thermischen Vias keine unnötigen Duplikate.

## 3. Strompfade passen zur Funktion

### Leistungseingänge und Kanäle

Die Pfeile beschreiben die Netz-/Kupferfolge. Bei Kondensatoren ist damit der Versorgungsknoten gemeint, keine Reihenschaltung durch das Dielektrikum.

| Funktion | Tatsächlicher Pfad / Zuordnung |
|---|---|
| Eingang A | J6.1/2 → F1 → `Net-(Q8-D)` → Q8 → `V_IN_A` → Q2.15 |
| Eingang B | J6.7/8 → F2 → `Net-(Q7-D)` → Q7 → `V_IN_B` → Q1.15 |
| LED 1 | Q1 OUT1, Pins 8/9/10 → `OUT_A1` → Q3 → `LED_OUT_1` → J7.1/2 |
| LED 2 | Q1 OUT0, Pins 12/13/14 → `OUT_A0` → Q4 → `LED_OUT_2` → J8.1/2 |
| LED 3 | Q2 OUT1 → `OUT_B1` → Q6 → `LED_OUT_3` → J9.1/2 |
| LED 4 | Q2 OUT0 → `OUT_B0` → Q11 → `LED_OUT_4` → J10.1/2 |
| Rückstrom | Je J7–J10.3/4 → GND-Flächen → J6.3/4/5/6 |
| Versorgung Logik | V_IN_A über D1 bzw. V_IN_B über D2 → V_MCU → C5/C26/U4 → I1/+5V/C6 → C7/B1 → C8/+3V3 |

Damit werden Kanal 1/2 aus B und Kanal 3/4 aus A gespeist. OUT1 ist jeweils der erste externe Kanal, OUT0 der zweite. Diese Zuordnung in Firmware und Diagnose beibehalten; Buchstaben A/B der Treiber sind nicht identisch mit dem Namen ihres Versorgungseingangs. Die OR-Dioden D1/D2 erlauben Logikversorgung aus beiden Eingängen.

**Import-Pinbelegung beachten:** Die Projekt-MOSFETs verwenden Pad 2 = Source und Pad 3 = große Drain-Lasche. Die Herstellerzählung des IPD50P04P4-13 lautet dagegen Pin 2/Tab = Drain, Pin 3 = Source. Symbol und Projekt-Footprint sind hier gemeinsam umnummeriert; die Geometrie der großen Pad-3-Lasche entspricht dem Drain. **Nicht allein nach Padnummern „korrigieren“ oder einen Standard-Footprint ungeprüft einsetzen.** Herstellerreferenz: [Infineon-Datenblatt, Seite 1](https://www.infineon.com/assets/row/public/documents/10/49/infineon-ipd50p04p4-13-datasheet-en.pdf).

Die Hauptlasten laufen über Kupferflächen und Leistungspads, nicht über die 0,15-mm-Steuerleitungen. LED_OUT_1–4 sind auf F.Cu und B.Cu vorhanden; OUT_A0/A1/B0/B1 nur auf F.Cu. V_IN_A/B verbinden die Eingangs-MOSFETs über rückseitige Flächen mit den Treibern. Der GND-Referenzlage In1 sind **keine Signal-Leiterbahnsegmente** zugewiesen. Der DRC meldet nach frischem Füllen keine offene GND- oder Leistungsnetzverbindung.

Das bestätigt die topologische Funktion, **nicht** die thermische Eignung für 4 × 5 A. Gemeinsame GND-Abschnitte können bei gleichzeitiger Volllast insgesamt 20 A führen; jeder Versorgungszweig bis 10 A. Flaschenhälse, Pad-Anbindungen und Viafelder müssen unter dieser Last betrachtet werden. Die README-Abschätzung zur Erwärmung einer 5-mm-Bahn wurde hier nicht unabhängig thermisch bestätigt. Stackup laut PCB: außen 35 µm, innen 17,5 µm Kupfer. Keine Breitenänderung vorgeschlagen oder durchgeführt.

### Abblockung, Messung und Regler

- B1.1 → C8.2 ist auf F.Cu direkt verbunden, Mittellinienlänge ca. **2,03 mm**. Der Versorgungsabgang beginnt am C8-Knoten; kein vergleichbarer Lagenumweg wie im historischen Relaiskartenbefund am LDO-Ausgang.
- Die fünf +3V3-Versorgungspins U3.64/13/19/32/48 sind lokal den Kondensatoren C22/C23/C16/C17/C21 zugeordnet. Die Leiterbahnen führen über deren positive Padbereiche zur Einspeisung. Zugehörige Masseanbindung ist Teil des GND-Netzes; eine umfassende HF-Impedanzberechnung wurde nicht durchgeführt.
- C27/C28 liegen an V_IN_B/V_IN_A für Q1/Q2; C29–C32 an den vier OUT-Netzen. R47/R48 trennen die jeweiligen Treiber-GND-Pins vom Haupt-GND. Diese Verbindungen sind funktional und dürfen nicht als unnötige Umwege oder Masse-Reste entfernt werden.
- IS_A führt zu R18 als Bürde und über R17 zum ADC-Filter; die isolierten Restsegmente sind davon unabhängig. Die übrigen Messnetze haben keine DRC-Unterbrechung.
- Die +3V3-Verteilung ist eine Kombination aus Fläche und notwendigen Brücken, kein globaler Leiterbahnbaum. Die historische Baumforderung der zweilagigen Relaiskarte darf nicht zum unkontrollierten Auftrennen dieser vierlagigen Versorgung führen. Ziel bleibt: lokaler Ausgangskondensator, kurze lokale Entkopplung, nachvollziehbare Verbraucherzweige und durchgehende Rückwege.

## 4. Gleiche Layout-Richtlinien wie CAN_relay_card

Verwendete Originalquellen: [Relaiskarten-README](../CAN_RELAY/can_relay_card/README.md), [Review Rev. 0.14](../CAN_RELAY/can_relay_card/docs/reviews/LAYOUT_REVIEW_REV14_2026-11-30.md), [Review Rev. 0.11](../CAN_RELAY/can_relay_card/docs/reviews/LAYOUT_REVIEW_REV11_2026-11-30.md). Die dort genannten zwei Lagen sind keine Vorgabe, diesen vierlagigen Dimmer umzubauen.

| Richtlinie | Bewertung hier |
|---|---|
| Nur 0/45/90°-Segmente | Alle 940 geraden Segmente innerhalb 2 µm Toleranz |
| Keine Breitensprünge außer an Abzweig/Via | 16 automatische Kandidaten, überwiegend in Pads/Abzweigen; konkreter freier Übergang unten |
| Keine spitzen Winkel | Segmentrichtungen allein beweisen das nicht; keine vollständige Kontur-/Winkelprüfung aller Zonen, T-Abzweige und Pads durchgeführt |
| Bahnenden mittig im Pad | Viele zusätzliche Pad-interne Mikrostücke; kein vollständiger Nachweis für jedes Pad. Keine automatische Massenkorrektur |
| Lokale Abblockung, Versorgung ab Ausgangskondensator | B1/C8 und U3-Anbindungen grundsätzlich nachvollziehbar; Flächen-/Brückenstruktur erhalten |
| Unter Quarz keine fremden rückseitigen Signale | Nicht gleich umgesetzt; R02-03 |
| DRC/ERC einschließlich Füllung und Parität | Frisch geprüft; noch nicht fehlerfrei |

### R02-03 – Quarzbereich

Im Bereich von Y1 liegen auf In2 unter anderem `PWM_2`, `IN0_B`, `IN1_B`, auf B.Cu unter anderem `PWM_3` und ADC-Leitungen. Konkrete Kandidaten: `PWM_2` UUID `2abd6b65-f873-4607-b7d6-02c1316c4f5e`, `PWM_3` UUID `67118bc6-e670-4b52-85e9-01cd52156e17`. Die automatisierte räumliche Vorauswahl verwendete die Footprint-Bounding-Box x = 143,3103…152,2250 / y = 84,5717…91,2250 mm; das ist größer als der reine Gehäusekörper und muss bei einer späteren Umlegung mit der tatsächlichen Schutzfläche abgeglichen werden.

F.Cu führt im untersuchten Quarzbereich nur PH0/PH1. In1 bietet eine dazwischenliegende GND-Referenz und reduziert die direkte Kopplung, erfüllt aber nicht die strengere Regel der Relaiskarte „B.Cu unter Y1 frei“. Dies ist eine dokumentierte Richtlinienabweichung, kein nachgewiesener Oszillatorfehler. Insbesondere PWM nicht allein wegen 1 kHz als langsam behandeln; die Flanken bestimmen die hochfrequente Störanregung. Im aktuellen Auftrag keine Sperrflächen oder Routingregeln verändern.

### R02-04 – konkreter freier Breitenübergang

`Net-(Q1-GND)`, F.Cu bei **(141,6155; 79,0000)**: 0,20 → 0,18 mm, UUIDs `580cfa59-76ab-401c-acef-99800277cb75` und `fd48684e-844e-4c23-9dbb-3a402a08139c`. Dort treffen zwei Segmente ohne Via zusammen; der Punkt liegt außerhalb des eigentlichen Q1.1-Pads. Das ist eine kleine stilistische Abweichung, kein gemeldeter Breitenfehler und kein 5-A-Pfad. Übrige Kandidaten in [routing_checks.json](review_2026-12-02/routing_checks.json) nicht ungeprüft als Fehler übernehmen: Übergänge am Kondensator-/MOSFET-Pad erfüllen unterschiedliche Anschlussfunktionen.

## 5. Designregeln, Abstände und Breiten – nur Befund

Bestehende Regeln wurden vollständig belassen. Aktuell meldet KiCad **keine Kupferabstands- oder Bahnbreitenverletzung**. Das ist eine Prüfung gegen die konfigurierten Regeln, kein unabhängiger Fertigerfreigabenachweis.

- Globale Mindestbreite und Mindestabstand im Projekt: 0,10 mm; benutzerdefinierte Regel fordert außerhalb `IC1_Fanout` 0,15 mm Bahnbreite. Im BLE-Fanout gelten 0,10 mm; SW↔GND hat 0,20 mm Sonderabstand. Netclass-/Objektregeln können größere Abstände festlegen.
- Min. Via-Durchmesser 0,45 mm, min. Restring 0,10 mm, min. durchgehende Bohrung 0,20 mm, Kupfer–Platinenkante 0,30 mm.
- `track_not_centered_on_via`, `missing_courtyard` und weitere in `drc.json` aufgelistete Prüfungen sind deaktiviert. Aus deren fehlenden Meldungen keine Freigabe ableiten.
- Ein Umbau der Regeln zur Unterdrückung dieser Reviewbefunde ist ausdrücklich nicht empfohlen.

### R02-05 – verbleibende DRC-Punkte

Courtyard-Überlappungen: Q12/R14 bei (136;112)/(132;112), Q11/R14 bei (124;109,5)/(132;112), R6/Q4 bei (132;82)/(124;79,5). Das sind Platzierungs-/Bestückungsabstandsfehler, keine Kupferkurzschlüsse. Die frühere README-Einstufung „für Bestückung unkritisch“ wird hier nicht unabhängig bestätigt.

15 Silk-Überlappungen und 3 Silk-über-Kupfer-Meldungen. Letztere betreffen R8-Referenz bzw. Q1-Kreis gegen R47.1 sowie Y1-Kreis gegen C4.2. U1 besitzt weiterhin eine `lib_footprint_mismatch`-Warnung; nicht ohne Vergleich pauschal als Formatdifferenz verwerfen. Exakte Positionen/UUIDs stehen im DRC-JSON.

## 6. R02-02 – Schaltplan-/PCB-Werte und Metadaten

Die DRC-Beschreibung der Wertabweichungen ist teilweise missverständlich; daher direkt XML-Netzliste und PCB-Felder verglichen:

| Bauteil | Schaltplan-Netzliste | PCB | Bedeutung |
|---|---|---|---|
| C5 | `4.7u/50V` | `4.7µF` | gleiche Nennkapazität, Spannung/Spezifikation fehlt im PCB-Wert |
| C7 | `4.7u/25V` | `1µF` | echte Kapazitätsabweichung am LDO-Eingang |
| C8 | `4.7u/25V` | `1µF` | echte Kapazitätsabweichung am LDO-Ausgang |

Zusätzlich drei Description-Abweichungen an C5/C7/C8 und acht fehlende CATEGORY-Felder an C6/C26/C27–C32. Keine abweichenden verbundenen Pin-Gruppen gefunden. Ein Abgleich der Werte erfordert keine Layoutregeländerung.

Nicht aus der Wertabweichung allein auf einen instabilen LDO schließen: Das [NCP730-Datenblatt](https://www.onsemi.com/pdf/datasheet/ncp730-d.pdf) zeigt 1-µF-Anwendungen; die tatsächlich wirksame Kapazität und die gewählte Bestückung sind entscheidend. Hier ist der sichere Befund die widersprüchliche Fertigungsinformation. Der Schaltplan beschreibt C7/C8 ausdrücklich als 4,7 µF/25 V.

## 7. Arbeitsanweisung für einen späteren Änderungsauftrag

1. Quellhashes gegen den dann aktuellen Stand prüfen. Bei Änderungen Befunde erneut verifizieren; keine alten Diagnose-PCBs über das aktive Projekt kopieren.
2. Nur die beiden in R02-01 genannten IS_A-Reste entfernen. Den funktionalen Messpfad erhalten.
3. C5/C7/C8 gezielt mit den bestätigten Sollwerten synchronisieren; nicht unbesehen alle Footprints aktualisieren, insbesondere nicht die importierte MOSFET-Pinzuordnung.
4. Die sechs untersuchten +3V3-Brückensegmente erhalten. Flächenüberdeckung allein ist kein Löschkriterium.
5. Quarz-Richtlinienabweichung bei einem gesonderten Layoutauftrag behandeln. Designregeln, Abstände und Breiten bis dahin unverändert lassen.
6. Anschließend Zonen neu füllen und DRC/ERC/Parität erneut ausführen. Für die reine IS_A-Bereinigung lautet das erwartete Ergebnis: 0 offene Verbindungen, 22 übrige Verstöße; Feld-/Wertwarnungen bleiben ohne Synchronisierung bestehen.
7. Optionale Mikrostück-Bereinigung nur lokal mit Vergleich der Kupferkontur und erneuter Füllung/Prüfung. Masse-, thermische und Leistungsanbindungen nicht nach Stückzahl optimieren.

### Grenzen und Diagnoseartefakte

Die PNGs im Evidenzordner sind vereinfachte, selbst erzeugte Lageübersichten auf Basis der **gespeicherten** Füllpolygone; Pads sind nur als Marker dargestellt. Sie sind keine Gerberprüfung und kein Nachweis der Kupferabstände. Maßgeblich für Konnektivitätsaussagen sind die frisch gefüllten DRC-Läufe und die Netzliste. Keine EMV-Simulation, keine vollständige Impedanz-/Thermikanalyse, keine erneute Prüfung aller Hersteller-Pinmultiplexfunktionen.

Die CLI meldete eingeschränkten Registry-Zugriff, lieferte aber vollständige Berichte. Bei den isolierten Testkopien wurde die lokale Bibliothekstabelle auf den Original-Bibliothekspfad gesetzt, damit fehlende Bibliotheken den Vergleich nicht verfälschen. Die finalen Testberichte enthalten diese vorübergehenden Pfadfehler nicht mehr. Die Originaldateien wurden per SHA-256 vor und nach dem Review auf Unverändertheit geprüft.
