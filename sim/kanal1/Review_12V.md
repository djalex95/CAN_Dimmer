# Rev. 0.6 · Vergleich vor Auswahl von D404

Stand 15.12.2026 · [Rechenfälle](check12.csv) · [Prüfskript](check12.py)

Die Bezeichnungen folgen der aktuellen Netzliste. Der Eingang für Kanal 1/2 heißt jetzt `V_IN_A` und hieß im Vergleichsstand `V_IN_B`. Die elektrische Zuordnung zu Q202 bleibt gleich.

Dieser Bericht erhält die 49 Vergleichsfälle des Zwischenstands `a11014d`. Die Modell-Diode in diesen Fällen ist generisch. Die [aktuellen Rechnungen mit D404](results/ergebnisse.md) verwenden eine eigene Näherung für die STPS5L60U.

**Befund für den Stand ohne Freilaufdiode.** Beim Abschalten einer Last von knapp 5 A erreicht Q403 in den untersuchten Fällen mit 2 und 5 µH Ausgangsinduktivität bereits im regulären PWM-Betrieb den modellierten Durchbruch. Der [IPD50P04P4-13, S. 1](https://www.infineon.com/assets/row/public/documents/10/49/infineon-ipd50p04p4-13-datasheet-en.pdf#page=1) ist mit −40 V spezifiziert. Die Avalanche-Angaben für Einzelpulse belegen keine wiederholte Beanspruchung bei 1 kHz. Die Werte um −44 V hängen direkt von der Modellannahme `BV=44` ab. Ob und ab welcher Leitungslänge dieser Betriebszustand am Muster auftritt, ist offen.

## Vergleich der Schaltvorgänge

Angegeben ist das Minimum der Drain-Source-Spannung an Q403. Als Vergleich dient eine lokale Modell-Diode mit Anode an GND und Kathode am Ausgang vor der Lastleitung. Alle Tabellenwerte gelten für 0,2 µH am Eingang, ohne externen 47-µF-Puffer und mit maximal 5 ns Rechenschritt. Die Angabe „mit Diode“ schließt 5 nH für den lokalen Freilaufpfad ein.

| Vorgang | Ausgangsleitung | 12 V ohne Diode | 12 V mit Diode | 14,4 V ohne Diode | 14,4 V mit Diode |
|---|---:|---:|---:|---:|---:|
| PWM aus, 5 A Nennlast | 1 µH | −31,17 V | −13,35 V | −32,84 V | −15,73 V |
| PWM aus, 5 A Nennlast | 2 µH | −44,15 V | −13,42 V | −44,16 V | −15,80 V |
| PWM aus, 5 A Nennlast | 5 µH | −44,22 V | −13,49 V | −44,22 V | −15,87 V |
| Kurzschluss nach 5 A Nennlast | 1 µH | −44,32 V | −17,06 V | −44,35 V | −20,30 V |
| Kurzschluss nach 2 A Nennlast | 0,2 µH | −41,68 V | −19,52 V | −44,15 V | −23,92 V |
| Kurzschluss nach 2 A Nennlast | 1 µH | −44,33 V | −17,44 V | −44,35 V | −20,68 V |
| Kurzschluss nach 2 A Nennlast | 5 µH | −44,29 V | −14,93 V | −44,30 V | −17,59 V |

Beim Kurzschluss nach 5 A Nennlast an 14,4 V mit 1 µH fließen mit und ohne Diode rund 27,4 A in der Spitze. Die Hardware reagiert auf die Überschreitung der 6-A-Schwelle mit Verzögerung. Mit der Modell-Diode fällt ALERT nach 0,94 µs unter 1 V. Der Drainstrom bleibt nach 2,33 µs unter 0,5 A. Der Laststrom fließt über die Diode weiter und bleibt erst nach 25,14 µs unter 0,5 A. Die Diode übernimmt bis zu 26,7 A. Alle Zeiten gelten ab dem Fehlerbeginn.

**Die höchste Stromspitze entsteht bei der kurzen Leitung.** Mit 14,4 V, 2 A Vorlast und 0,2 µH ergeben sich im Vergleich mit Diode 51,3 A Laststrom und 43,8 A Diodenstrom. Bei dieser extremen Annahme sackt die Versorgung am Messverstärker-Eingang rechnerisch bis auf 0,33 V ab. Das Modell bildet die reale Reaktion der Versorgung und der Logik darauf nur eingeschränkt ab. Die Spitzenwerte sind keine garantierten Obergrenzen.

## Was die beiden Leitungsinduktivitäten bewirken

- **Ausgang** · `Lcable_uH` liegt zwischen LED_OUT_1 und dem entfernten Lastwiderstand. Der Kurzschlussschalter mit 20 mΩ liegt parallel zur Last. Beim Abschalten treibt der Leitungsstrom den Ausgang unter Masse. Im Fall 14,4 V / 5 A / 2 µH fällt OUT bis auf −29,24 V, während die Eingangsschiene höchstens 15,22 V erreicht. Die Eingangs-TVS erfasst diesen negativen Ausgangsimpuls nicht.
- **Eingang** · `Lin_uH` liegt vor V_IN_A. Im 14,4-V-Kurzschlussfall mit 2 A Vorlast, 1 µH am Ausgang und Diode steigt V_IN_A bei Erhöhung von 0,2 auf 1 µH am Eingang von maximal 19,28 auf 22,57 V. Die lokale Diode ersetzt daher den Eingangsschutz nicht.
- **Lokale Schleife** · Im selben Fall mit 0,2 µH am Eingang verschiebt sich die negative OUT-Spitze bei 20 statt 5 nH Schleifeninduktivität von −1,76 auf −4,24 V. Bei einer Bestückungsoption sind kurze und breite Anschlüsse direkt zwischen LED_OUT und dem zugehörigen Leistungsrückleiter wichtig.

## Rechenmodell und Prüfung

Die ursprünglichen vier Szenarien in `run_sim.py` wurden vor der Umstellung auf D404 mit bytegleichen Ergebnissen reproduziert. Die zusätzlichen 49 Vergleichsrechnungen sind in `check12.py` erhalten. Das Skript nutzt über `channel.py` die vereinfachten Transistormodelle aus `models.lib` und ersetzt in der eingelesenen Netzliste den Freilaufzweig durch die damalige Vergleichsvariante. Die Kanalwerte und Anschlüsse wurden mit der aus KiCad exportierten Netzliste abgeglichen. In den 49 Zusatzläufen gelten folgende Annahmen.

- Die Firmware-Vorgabe für Rev. 0.6 ergibt nominal 6 A Hardwaregrenze bei 5 A Kanalgrenze. Ein idealer DAC mit 1,64326 V, R302, R303, C301 und [vier LIMIT-Stromquellen mit je 80 µA](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=16) liefert 1,20 V im eingeschwungenen Zustand. R402 mit 2 mΩ und Verstärkung 100 ergeben 0,2 V/A. Die übrigen Kanäle belasten nur die Schwellenvorgabe.
- D403 und R410 belasten den PWM-Ausgang. D206 mit C201, C202 und 470 Ω Ersatzlast bildet den Logikzweig näherungsweise ab. Die TVS D204 wird für positive Spannung ab 31,5 V mit 0,69 Ω angenähert ([ST SM6T30CA, S. 3](https://www.st.com/resource/en/datasheet/sm6t12ca.pdf#page=3)). Diese Schwelle wird in den Zusatzläufen nicht erreicht. Die Quelle hat 10 mΩ Serienwiderstand. Nur `ext47u=1` ergänzt 47 µF mit 30 mΩ ESR direkt an V_IN_A.
- Der Lastwiderstand beträgt Versorgungsspannung geteilt durch Nennstrom. Ein zusätzlicher Vergleich mit fest 2,4 Ω an 14,4 V ergibt 5,94 A vor dem Ausschalten. Die Diodenvariante ist eine Rechenannahme mit 30 mΩ, 200 pF, Is = 4 nA und n = 1,1. `freewheel_nH=0` bezeichnet den unveränderten Aufbau ohne Diode.
- Start aus dem DC-Arbeitspunkt, RESET bei 2–4 µs, PWM bei 10–50 µs, optionaler Kurzschluss ab 30 µs. Quittierung bei abgeschalteter PWM nach 60 µs bzw. im Fehlerfall mit Freilauf nach 125 µs. Kein Wiedereinschalten. Die CSV unterscheidet den Strom im Drain, im Freilaufzweig und in der Last. Die 0,5-A-Zeiten berücksichtigen Nachschwingen. Acht Kontrollläufe mit 2 statt 5 ns ändern das ermittelte U_DS-Minimum um höchstens 0,002 V.
- Leitungsinduktivitäten sind angenommene Schleifenwerte. Es fehlen insbesondere eine reale LED-Last, Kabelwiderstände und verteilte Kapazitäten, die vollständige Eingangs- und Messschaltung, Bauteilstreuungen, Erwärmung und gleichzeitige Lastwechsel mehrerer Kanäle. Der Einzelpuls belegt weder die thermische Eignung noch eine Kurzschlussfestigkeit.

**Prüfung der gewählten Freilaufoption.** Den erlaubten Last- und Leitungsbereich durch Messung bestimmen und die Diode auf zulässigen Pulsstrom, repetitive Belastung, Sperrspannung und Temperatur prüfen. Am strombegrenzten Muster U_DS und U_GS direkt an Q403 sowie V_IN_A, ALERT und Strom bei realer Leitungslänge prüfen. Den Test bei maximal vorgesehener Betriebsspannung, simultanen Kanälen und betriebswarmer Platine wiederholen.

## Reproduktion unter Windows

`check12.py` und `channel.py` neben `kanal1.cir` und `models.lib` ablegen oder das Verzeichnis der beiden Modelldateien als erstes Argument angeben. Im Simulationsordner mit KiCad 10 und ngspice 46 ausführen. Die Ausgabe kann zum Vergleich in einer separaten Datei abgelegt werden.

```powershell
& 'C:\Program Files\KiCad\10.0\bin\python.exe' -B .\check12.py | Set-Content -Encoding ascii .\check12_neu.csv
```
