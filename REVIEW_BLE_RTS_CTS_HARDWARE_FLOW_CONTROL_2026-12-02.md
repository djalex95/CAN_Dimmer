# Review / Änderungsauftrag: BLE-UART mit Hardware-Flusssteuerung

Stand: 02.12.2026. Projekt: CAN LED Dimmer. Entscheidung des Nutzers: Die Hardware kann noch geändert werden; USART1 soll automatische RTS/CTS-Flusssteuerung verwenden.

**Status: Umgesetzt am 02.12.2026 in Schaltplan und PCB (Nachweis siehe Abschnitt „Umsetzung“ am Ende). Offen: Prüfung mit CubeMX und am Prototyp.** Ursprünglicher Status: Änderung erforderlich. Diese Datei ist die Übergabe an den umsetzenden KI-Agenten. Die bisher dokumentierte GPIO-Lösung ist nur eine Möglichkeit für den bisherigen Hardwarestand und nicht das gewünschte Ziel.

## Befund

U3 = STM32C552RET6, LQFP64 mit normalem Pinout. IC1 = Würth Proteus-IV, 2621011024000.

Die aktuelle Netzliste verbindet U3 Pin 44 / PA11 mit IC1 Pad 16 /CTS und U3 Pin 45 / PA12 mit IC1 Pad 17 /RTS. Bei Aktivierung der USART1-AF7-Funktionen trifft damit ein Eingang auf einen Eingang und ein Ausgang auf einen Ausgang. Insbesondere PA12 als USART1_RTS darf im bisherigen Hardwarestand nicht aktiviert werden: Ein Ausgangskonflikt mit dem Modul ist möglich.

| Funktion | Richtung am STM32 bzw. BLE-Modul |
|---|---|
| PA11 / USART1_CTS, AF7 | STM32-Eingang: Gegenstelle meldet Empfangsbereitschaft |
| PA12 / USART1_RTS, AF7 | STM32-Ausgang: STM32 meldet Empfangsbereitschaft |
| IC1 Pad 16 /CTS | BLE-Eingang: Host erlaubt dem Modul das Senden |
| IC1 Pad 17 /RTS | BLE-Ausgang: Modul meldet Empfangsbereitschaft |

RTS/CTS sind hier aktiv LOW. Die notwendige Verbindung ist jeweils Ausgang → Eingang; die Bezeichnungen an beiden Enden sind deshalb gekreuzt.

## Verbindlicher Sollzustand

| STM32 U3 | Bisheriges Gegenende | Neues Gegenende | CubeMX |
|---|---|---|---|
| Pin 44 / PA11 | IC1 Pad 16 /CTS | **IC1 Pad 17 /RTS** | USART1_CTS, AF7 |
| Pin 45 / PA12 | IC1 Pad 17 /RTS | **IC1 Pad 16 /CTS** | USART1_RTS, AF7 |

Die bestehenden Netznamen sind aus Modulsicht benannt. Werden sie beibehalten, muss das Ergebnis lauten:

```text
/MCU - Bluetooth - CAN/BLE_RTS: U3.44 (PA11 / USART1_CTS) <-> IC1.17 (/RTS)
/MCU - Bluetooth - CAN/BLE_CTS: U3.45 (PA12 / USART1_RTS) <-> IC1.16 (/CTS)
```

Die tatsächlichen elektrischen Verbindungen müssen geändert werden. Ein bloßes Umbenennen beider Netze oder Ändern der Symbol-Pinnamen behebt den Fehler nicht. Physische Pin- und Padnummern der Bauteile bleiben unverändert.

Die UART-Datenleitungen passen bereits:

```text
U3.42 (PA9 / USART1_TX, AF7) -> IC1.D6 (URXD, Eingang)
U3.43 (PA10 / USART1_RX, AF7) <- IC1.C6 (UTXD, Ausgang)
```

## Umsetzung im KiCad-Projekt

1. Im Blatt `MCU - Bluetooth - CAN.kicad_sch` die beiden Handshake-Verbindungen gemäß Solltabelle kreuzen. Modulbezogene Netznamen am Modul belassen und die passenden MCU-Pins zuordnen.
2. PCB aus dem Schaltplan aktualisieren. Die bisherigen Handshake-Leiterbahnen gezielt anpassen und die beiden neuen Netze vollständig routen. Keine alten leitenden Verbindungen zu den bisherigen Gegenenden stehen lassen.
3. Bestehende Layout-Richtlinien wie im CAN_relay_card-Projekt beachten. Designregeln, Leiterbahnbreiten und Abstandsregeln nicht ändern. Falls die Umsetzung damit Probleme aufzeigt, diese im Review berichten.
4. Nach Umsetzung die CubeMX-Pinliste und CSV in `outputs/can_bom_pinout_20261202/` aktualisieren: PA11 = USART1_CTS AF7, PA12 = USART1_RTS AF7; bisherige GPIO-Handshaking-Empfehlung als historischen Stand kennzeichnen oder ersetzen. Die BOM wird durch diese reine Netzänderung nicht verändert.

## Firmware / STM32CubeMX nach der Hardwareänderung

- USART1: Asynchronous, TX PA9 / RX PA10, beide AF7.
- **Hardware Flow Control = RTS and CTS**; PA11 = CTS, PA12 = RTS, beide AF7.
- PA11/PA12 nicht zusätzlich als normale GPIOs konfigurieren oder durch einen Software-Handshake-Treiber treiben.
- UART-Empfang mit geeigneter Pufferung vor dem Datenaustausch starten. Hardware-RTS schützt die UART-Empfangsstufe; die Firmware muss zusätzlich verhindern, dass ihre eigenen Empfangspuffer überlaufen.
- Baudrate, Datenformat und Modulbetrieb gemäß Proteus-IV-Konfiguration einstellen. BLE-Reset/Modussteuerung bleibt getrennt davon.
- PC6 und PC7 bleiben Eingänge zum Lesen der vom Modul getriebenen LED_0/LED_1-Signale.

## Abnahmekriterien für den umsetzenden Agenten

1. Frische Netzliste und PCB-Padnetze bestätigen exakt `U3.44 ↔ IC1.17` und `U3.45 ↔ IC1.16`; beide Handshake-Netze sind voneinander getrennt. TX/RX bleiben wie oben verbunden.
2. ERC, DRC und Schaltplan/PCB-Abgleich ausführen. Keine neuen Fehler oder offenen Verbindungen; vorhandene Warnungen separat benennen. Regeln nicht lockern, um einen Check bestehen zu lassen.
3. Diff prüfen: Nur beabsichtigte Schaltplanverbindungen, zugehörige PCB-Leiterbahnen/Netzzuordnungen und Dokumentation geändert. Keine Bauteil-Pinnummern oder Bibliotheksdefinitionen zum Kaschieren der Kreuzung verändert.
4. CubeMX-generierte Konfiguration prüfen: USART1 CTS PA11 und RTS PA12 auf AF7, Hardware-Flusssteuerung RTS_CTS. CubeMX-Prüfung nur als bestanden melden, wenn sie tatsächlich durchgeführt wurde.
5. Am Prototyp beide Richtungen prüfen: Bei deassertiertem BLE-/RTS stoppt der STM32 nach eventuell bereits laufender Übertragung; bei deassertiertem STM32-RTS stoppt das Modul entsprechend. Keine verlorenen Daten oder dauerhaft gegeneinander treibenden Ausgänge. Dieser Hardwaretest ist vor Fertigung noch offen.

## Quellen und Nachweis

- Aktueller Projekt-Netzlistenexport: `outputs/can_bom_pinout_20261202/dimmer.xml`. U3.44 liegt darin auf BLE_CTS zusammen mit IC1.16; U3.45 auf BLE_RTS zusammen mit IC1.17. U3-Padnetze des aktuellen PCB wurden gegen die Netzliste geprüft.
- [ST DS14928 Rev. 3 – Alternate Functions, Tabelle 13](https://www.st.com/content/st_com/en/technical-documents/stm32c551cc_asset/chunk-009-topic-stm32c5xx-db-ds-alternate-functions.html): PA11 AF7 USART1_CTS, PA12 AF7 USART1_RTS.
- [Würth 2621011024000 – Datenblatt, Seite 3](https://www.we-online.com/components/products/datasheet/2621011024000.pdf): Pad 16 /CTS Input, Pad 17 /RTS Output; D6 URXD Input und C6 UTXD Output.
- [Proteus-IV-Handbuch](https://www.we-online.com/components/products/manual/UM_Proteus-IV_2621011024000%20%28rev1.0%29.pdf) für Handshake-Timing, UART- und Modulkonfiguration.

Die Review-Erstellung hat Schaltplan und PCB nicht geändert. Erst nach elektrischer Umsetzung und Prüfung darf der Status auf erledigt gesetzt werden.

## Umsetzung (02.12.2026)

- **Prüfung des Befunds:** Bestätigt. Vor der Änderung führte im Schaltplan IC1 Pad 17 (/RTS, Ausgang) über x 142,24 auf U3 Pin 45 (PA12) und Pad 16 (/CTS, Eingang) über x 144,78 auf Pin 44 (PA11). Die Pinrichtungen im Würth-Datenblatt (Pad 16 /CTS Input, Pad 17 /RTS Output) stimmen mit der Tabelle oben überein.
- **Schaltplan** (`MCU - Bluetooth - CAN.kicad_sch`): Nur die vier Drahtsegmente der beiden Handshake-Leitungen sind geändert; es gibt keine neuen Labels und keine Pin- oder Symboländerung.
  - Pad 17 läuft jetzt über x 142,24 nach oben auf y 130,81 → U3 Pin 44.
  - Pad 16 läuft über x 144,78 auf y 133,35 → U3 Pin 45.
  - Die vorherige Drahtkreuzung entfällt. Die Netznamen BLE_RTS/BLE_CTS bleiben modulbezogen.
- **PCB:**
  - U3-Pads 44/45 haben ihre Netze getauscht.
  - Die beiden F.Cu-Bahnen (0,1 mm, nur im Bereich IC1_Fanout) sind ohne Via neu geführt. BLE_RTS verlässt Pad 17 nach Osten und läuft um die Padspalte 16/15/14 herum (x 162,45). Sie mündet unterhalb von Pad 14 in die rechte Spur, die zu Pin 44 führt. BLE_CTS geht von Pad 16 in die linke Spur zu Pin 45.
  - Alte Bahnabschnitte zu den bisherigen Gegenenden sind entfernt. Designregeln und Bahnbreiten sind unverändert.
- **Nachweis:**
  - Frische Netzliste `Claude outputs/netlist_rtscts.net`: BLE_RTS = U3.44 + IC1.17, BLE_CTS = U3.45 + IC1.16; TX/RX unverändert (U3.42 ↔ IC1.D6, U3.43 ↔ IC1.C6).
  - PCB-Padnetze gegen die Netzliste: 481 Pads, 0 Abweichungen.
  - ERC 0.
  - DRC `_backup_vor_ki_aenderung/drc_r40.txt`: 0 Fehler, 0 offene Verbindungen. 16 Warnungen wie zuvor: 14× silk_overlap (Bibliotheksgrafik) und 2× silk_over_copper (Q1, Y1).
- **CubeMX-Pinliste** und CSV in `outputs/can_bom_pinout_20261202/` aktualisiert: PA11 = USART1_CTS AF7, PA12 = USART1_RTS AF7, Hardware Flow Control = RTS and CTS. Die GPIO-Handshake-Lösung ist als historischer Stand gekennzeichnet.
- **Nicht durchgeführt:** Eine Prüfung in CubeMX (Abnahmekriterium 4) und der Hardwaretest (Kriterium 5) stehen noch aus.
