# Via-Review CAN LED Dimmer Rev. 0.3 – 03.12.2026

## Ergebnis und Umfang

**Keine neuen blockierenden Befunde für den Prototyp-PCB-Export.** Geprüft wurde Commit `c2b3133` gegen den vorherigen Fertigungsstand `669b799` (Rev. 0.2), einschließlich der zusätzlich enthaltenen BLE-Neuführung. Rev. 0.3 kennzeichnet den neuen Fertigungssatz. Keine elektrischen Designregeln wurden durch dieses Review verändert.

## Via-Geometrie und Strompfade

- 438 Vias insgesamt: 137 Vias von Ø 0,45/0,2 mm auf Ø 0,45/0,3 mm geändert; nomineller radialer Restring jetzt 0,075 mm statt 0,125 mm.
- Alle 301 Vias mit Ø 0,6/0,3 mm sind vollständig unverändert, einschließlich Netzen, Positionen und Lagen. Die vorhandenen Leistungs-/GND-Via-Felder bleiben damit erhalten.
- Keine Vias hinzugefügt oder entfernt; keine Via-Netze oder Lagen geändert.
- **Acht** Vias wurden versetzt, nicht sieben wie im Änderungs-Commit angegeben. Die Zuordnung steht unten. Alle angeschlossenen Verbindungen bestehen weiterhin.
- Padnetze, Padpositionen, Pad-/Bohrgrößen, Platinenkontur sowie Zonenpolygone und Zoneneinstellungen sind unverändert. Die Füllung wurde erneuert.
- Die geänderten Signalbahnen besitzen weiterhin ihre bisherigen Breiten; ihre neuen Segmente folgen 0/45/90° mit höchstens 2 nm Rundungstoleranz. Keine neuen Engstellen in Leistungsbahnen.
- Die Mindest-Restringregel war im geprüften Commit von 0,1 auf 0,075 mm reduziert worden; Netzklassen verwenden nun 0,45/0,3 mm. Der Bohrungsabstand zu fremdem Kupfer und Bohrung–Bohrung bleibt jeweils 0,25 mm. Diese Einstellungen wurden geprüft und nicht geändert.

## BLE-Routing

Zusätzlich wurden BLE_RTS, BLE_CTS und die benachbarte PA9-Leitung am Modul neu geführt. Die Padnetze sind unverändert; die Kreuzung für Hardware-Flow-Control bleibt erhalten: Modul-/RTS an STM32 PA11/USART1_CTS, Modul-/CTS an PA12/USART1_RTS. Die 0,1-mm-Leitungen bleiben im vorhandenen Fanout-Regelbereich. DRC mit Paritätsprüfung findet keine Kurzschlüsse, unverbundenen Elemente oder neuen Breiten-/Abstandsverletzungen. Die Neuführung entfernt mehrere Zwischenknicke; keine zusätzlichen Vias nötig.

## Fertigungsbewertung

0,45 mm Kupferdurchmesser minus 0,3 mm Bohrung ergibt 0,15 mm Durchmesserdifferenz bzw. 0,075 mm Restring. Dies entspricht der bevorzugten Differenz in den [JLCPCB-Fertigungsgrenzen](https://jlcpcb.com/capabilities/pcb-capabilities), geprüft am 03.12.2026. Fertigungsfreigabe gilt hier für diese Geometrie im vorgesehenen Prototyp-Prozess; keine pauschale Übertragung auf andere Hersteller.

**Dokumentationskorrektur zur Kostenbegründung:** JLCPCB nennt einen Zuschlag für 0,2-/0,25-mm-Bohrungen bei Via-Durchmessern unter 0,45 mm. Daher ist für den vorherigen Stand 0,45/0,2 mm aus dieser Tabelle allein keine Kostenersparnis durch den Wechsel nachgewiesen. Die größere Bohrung vermindert den Restring und ist keine pauschale Robustheitssteigerung. Maßgeblich bleibt die konkrete Herstellerkalkulation.

## Prüfungen

- KiCad 10.0.6 DRC mit Zonenfüllung: **0 Fehler, 0 offene Verbindungen**.
- Unverändert 17 Layoutwarnungen: 14× silk_overlap, 2× silk_over_copper, 1× bewusst ungespiegelter B.Cu-Lagenmarker „4“.
- Unverändert eine Paritätswarnung: C6-Datasheet-Feld im PCB vorhanden, im Schaltplan leer. Kein elektrischer Netzunterschied.
- Warnungen nach Typ, Schwere und betroffenen Objekt-UUIDs gegen Rev. 0.2 abgeglichen: identisch.
- ERC aller vier Schaltplanblätter: **0 Verstöße**.
- Geometrievergleich und Via-Änderungen in [verified.json](checks_rev03_20261203/verified.json), Rohberichte im selben Ordner.
- Renderings, Schaltplan-SVGs, Gerber und getrennte PTH-/NPTH-Bohrdateien neu erzeugt. Gerberstruktur, ZIP-Integrität und Quellhashes kontrolliert.

## Versetzte Vias

| Netz | Vorher (mm) | Nachher (mm) |
|---|---|---|
| /MCU - Bluetooth - CAN/CAN_RX | [174.8511, 68.6536] | [174.8511, 68.6036] |
| /MCU - Bluetooth - CAN/CAN_RX | [174.0511, 69.4536] | [174.0511, 69.4036] |
| PWM_3 | [137.2011, 110.3536] | [137.2011, 110.3136] |
| IS_B_ADC | [162.8511, 80.6036] | [162.8511, 80.5536] |
| IS_B_ADC | [156.4011, 88.4536] | [156.4511, 88.4536] |
| IN0_B | [142.8511, 105.0036] | [142.8911, 105.0436] |
| IN1_B | [142.7011, 100.5536] | [142.7511, 100.5536] |
| /MCU - Bluetooth - CAN/DIAG_LED | [149.5511, 66.7536] | [149.6011, 66.7536] |

## Für nachfolgende KI-Agenten und offene Grenzen

Aktueller Fertigungsstand: [Rev. 0.3](../../manufacturing/2026-12-03_rev03/README.md). Alte Gerber nicht mit diesem Stand mischen. Die Via-Optimierung selbst liegt bereits im vorhergehenden Commit; der Freigabe-Commit ergänzt Review, Revision, Vorschauen und Export.

Weiterhin Prototyp, keine thermische oder Lastfreigabe. Die bisherigen Punkte bleiben: Betrieb nur im 12-V-Bordnetz (historische „24 V optional“-Notiz ist keine Freigabe), widersprüchliche 10-A-/15-A-Sicherungsangaben vor Inbetriebnahme klären, D22/R49 in der bisherigen Einkaufs-BOM berücksichtigen. Keine Änderung an BOM oder Firmware. Hardware-Flow-Control, Ripple, Last-/Temperaturverhalten und Transienten sind am Muster zu prüfen. Dieses Review ist keine unabhängige CAM-Neuberechnung oder vollständige elektrische Neuentwicklung.
