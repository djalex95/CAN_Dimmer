# Kanal 1 mit D404 · Rev. 0.6

[Ergebnisse mit D404](results/ergebnisse.md) · [Früherer Vergleich mit und ohne generische Freilaufdiode](Review_12V.md) · [49 Vergleichsfälle als CSV](check12.csv)

Die vier aktuellen Fälle untersuchen ein **12-V-Bordnetz** bei 12 V und 14,4 V. Die Schaltung ist für diese Simulation mit einer STPS5L60U je Kanal angesetzt. D404 liegt an Kanal 1 mit ihrer Kathode an LED_OUT_1 und der Anode an GND. Den anderen Kanälen entsprechen D504, D604 und D704. Die Transientenrechnung bildet einen Kanal ab.

## Reproduktion mit KiCad 10 unter Windows

In PowerShell aus `sim/kanal1` ausführen. Die Skripte laden `ngspice.dll` aus dem Verzeichnis der KiCad-Python-Installation. Getestet mit KiCad 10 und ngspice 46. Es sind keine weiteren Pakete erforderlich.

```powershell
$python = 'C:\Program Files\KiCad\10.0\bin\python.exe'
& $python -B .\run_sim.py
& $python -B .\check12.py | Set-Content -Encoding ascii .\check12_neu.csv
```

- [run_sim.py](run_sim.py) schreibt `results/ergebnisse.md` und vier SVG-Diagramme mit dem Präfix `d404_`. Die Diagramme erhalten beim Reduzieren der Datenpunkte die Minima und Maxima jedes Zeitabschnitts.
- [check12.py](check12.py) reproduziert die 49 Fälle des Zwischenstands `a11014d` für den Vergleich der früheren Ausführung ohne Diode und mit einer generischen Schottky-Diode. Die Ausgabe ging beim Test mit derselben KiCad-Installation bytegleich aus der Rechnung hervor. In der CSV steht `freewheel_nH=0` für den Vergleich ohne Diode.
- [channel.py](channel.py) verwendet für beide Skripte [kanal1.cir](kanal1.cir) und [models.lib](models.lib). Es variiert die Netzliste im Speicher. Die Skripte prüfen unter anderem Simulationsende, eingeschwungene Schwelle, ALERT vor dem Einschalten, Auslösung, Reststrom vor dem Reset und Quittierung.

## Aktuelle Fälle

| Versorgung | Last | Ausgangsleitung | Schaltvorgang |
|---|---:|---:|---|
| 12 V | 2,40 Ω | 2 µH | PWM-Puls |
| 14,4 V | 2,88 Ω | 2 µH | PWM-Puls |
| 12 V | 2,40 Ω | 1 µH | Kurzschluss ab 30 µs |
| 14,4 V | 2,88 Ω | 1 µH | Kurzschluss ab 30 µs |

Der Lastwiderstand entspricht jeweils 5 A Nennstrom bei der angegebenen Versorgung. Die Rechnungen starten im DC-Arbeitspunkt. Ein erster RESET-Puls bei 2–4 µs löscht bei ausgeschalteter PWM den Latch. Der PWM-Puls dauert von 10 bis 50 µs. Im Fehlerfall schließt ein 20-mΩ-Schalter die Last am fernen Leitungsende kurz. PWM bleibt nach dem Puls aus. Die Logik quittiert den Fehler in der Simulation erst bei 125 µs. Eine zweite Einschaltung findet nicht statt. Die Rechnung verwendet das Gear-Verfahren mit maximal 5 ns Schrittweite.

## Annahmen

- Der Schaltung liegt [LED Outputs.kicad_sch](../../LED%20Outputs.kicad_sch) zugrunde. Die Leistungsstrecke führt über R402 mit 2 mΩ und Q403 zum Ausgang. Das Abschaltsignal von U401 sperrt Q401 über D401. R404 und R405 haben je 4,7 kΩ. Die PWM-Quelle treibt über 40 Ω auch den Zweig R410/D403. R301 hält RESET im Ruhezustand auf High, PB0 wird als ideale Quelle modelliert.
- Vier interne [INA301-LIMIT-Stromquellen](https://www.ti.com/lit/ds/symlink/ina301.pdf#page=16) mit nominell je 80 µA, R302, R303, C301 und ein idealer DAC mit etwa 1,6433 V ergeben im eingeschwungenen Zustand 1,20 V. Bei 0,2 V/A entspricht das **6 A Auslöseschwelle**. Der Strom kann während der Abschaltverzögerung deutlich höher steigen.
- D404 wird über 5 nH lokale Schleifeninduktivität direkt vor der Ausgangsleitung angeschlossen. In SPICE steht die Anode zuerst. Im KiCad-Projekt ist Pin 1 die Kathode, Pin 2 die Anode. Das selbst erstellte Ersatzmodell mit Is = 10 µA, n = 1,1 und Rs = 20 mΩ liefert bei 5 A und Raumtemperatur rund 0,47 V Durchlassspannung. Dies entspricht näherungsweise dem typischen Wert in [ST, Tabelle 3](https://www.st.com/resource/en/datasheet/stps5l60.pdf#page=2). Die angenommene Sperrschichtkapazität Cjo = 1 nF und das Verhalten bei hohen Pulsströmen sind unbestätigt. Der Diodenstrom wird als Differenz aus Leitungs- und Drainstrom ermittelt.
- Die Einspeisung vor V_IN_B hat 10 mΩ und 200 nH. Der Logikzweig enthält D206, C201, C202 und 470 Ω Ersatzlast. Für D204 wird die positive Klemmkennlinie angenähert. Der bei älteren Rechnungen angesetzte externe 47-µF-Puffer fehlt in den vier aktuellen Fällen. Nur der Vergleich in `check12.py` enthält Einzelversuche mit diesem zusätzlichen Puffer.

## Leitungslänge und Freilaufpfad

[sweep.py](sweep.py) berechnet [32 Kombinationen](sweep.csv) aus 12 und 14,4 V, 5 A Nennlast, 0,2 / 1 / 2 / 5 µH in der Leitung und 5 / 20 nH im Freilaufpfad, jeweils mit PWM oder Kurzschluss. Die Induktivitäten sind Annahmen. In PowerShell nach der Definition von `$python` oben ausführen.

```powershell
& $python -B .\sweep.py | Set-Content -Encoding ascii .\sweep_neu.csv
```

Die Spalten für die Abklingzeiten beginnen mit dem Kurzschluss bei 30 µs. Bei 5 µH fließt im Modell bis zu 100,81 µs nach dem Fehler noch Laststrom über 0,5 A. Das Zeitfenster der Hauptfälle war dafür zu kurz. In dieser Messreihe wird daher erst bei 250 µs quittiert. Dieser Zeitpunkt dient nur der Auswertung. Der INA-Shunt erfasst den lokalen Freilaufstrom nach dem Abschalten des FET nicht. PWM bleibt aus.

Bei 14,4 V und 0,2 µH ergeben sich im Modell bis zu 53,74 A in der Leitung und 47,09 A durch D404. Die größte errechnete Drain-Source-Spannung im Betrag liegt bei 23,81 V. Die vier Kurzschlussfälle mit 14,4 V und 0,2 oder 5 µH wurden zusätzlich mit 2 ns statt 5 ns maximaler Schrittweite geprüft. Die Abweichungen der beiden Spitzenströme, der minimalen Drain-Source-Spannung und der Abklingzeit der Last blieben unter 1 %. Die Modellunsicherheit bei hohem Strom bleibt bestehen.

## Grenzen

Die vier historischen SVG-Dateien mit dem Präfix `s1_` bis `s4_` zu 12 V und 24 V im Stand `a11014d` bezogen sich auf eine Schaltung ohne D404, mit idealer 5-A-Grenze und zusätzlichem Puffer. Die dort berechneten rund 50 A und −44,5 V gehörten zum 24-V-Kurzschlussmodell mit angenommenem Durchbruch von Q403 bei 44 V. **Eine Freigabe für 24 V besteht nicht.**

Die Rechnung erfasst einen PWM-Puls. Zeitverlauf, Funktion im Fehlerfall und thermische Eignung am Muster bleiben zu prüfen. Das Verhalten bei gleichzeitig schaltenden Kanälen, ein realer LED-Streifen, Kabelwiderstände und verteilte Kapazitäten sowie die vollständige Eingangs- und Messschaltung fehlen. Das vereinfachte INA301-Modell besitzt weder Versorgungspins noch die Wirkung von C402. Der nicht wiederholbare Stoßstromwert der STPS5L60U genügt allein nicht als Nachweis für wiederholte Fehlerpulse. Maßgeblich sind Messungen der Pulsströme, der Spannungen an Q403 und der Erwärmung mit den vorgesehenen Leitungen und Lasten.
