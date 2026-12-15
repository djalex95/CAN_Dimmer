# Simulation von Kanal 1, Rev. 0.6

Die vier Transientenrechnungen zeigen das Schaltverhalten von Q403 und die Überstromabschaltung über U401 und D401. [Messwerte und Diagramme](results/ergebnisse.md) stehen im Ordner `results`.

## Start unter Windows mit KiCad 10

In PowerShell aus dem Projektordner `CAN_LEDDIMMER` ausführen.

```powershell
& 'C:\Program Files\KiCad\10.0\bin\python.exe' '.\sim\kanal1\run_sim.py'
```

Bei einer anderen KiCad-Installation den Pfad zu deren `python.exe` anpassen. Das Skript lädt `ngspice.dll` aus demselben Verzeichnis. Es benötigt nur die Python-Standardbibliothek. Getestet mit Python 3.11.5 und ngspice 46 aus KiCad 10 unter Windows.

Jeder Lauf ersetzt `results/ergebnisse.md` und die vier SVG-Dateien neben dem Skript. Für eigene Versuche die drei Dateien [run_sim.py](run_sim.py), [kanal1.cir](kanal1.cir) und [models.lib](models.lib) zusammen in einen separaten Ordner kopieren. Die README enthält die Modellgrenzen, auf die der Bericht verweist.

## Testfälle

Die Parameter stehen in `SCENARIOS` in `run_sim.py`. Das Skript ergänzt die Netzliste um die Transientenanalyse mit maximal 5 ns Schrittweite, Gear-Verfahren und `uic` ohne vorherige Arbeitspunktrechnung. Der erste PWM-Puls beginnt bei 10 µs.

| Fall | Versorgung | Last | Ablauf | Simulationsende |
| --- | --- | --- | --- | --- |
| 1 | 12 V | 6 Ω | PWM für 40 µs aktiv | 80 µs |
| 2 | 24 V | 12 Ω | PWM für 40 µs aktiv | 80 µs |
| 3 | 24 V | 12 Ω | Kurzschluss ab 30 µs, Quittierung und erneutes Einschalten | 120 µs |
| 4 | 24 V | 12 Ω | Wie Fall 3 mit 0,8 V Schwellspannung für Q401 anstelle von 1,3 V | 120 µs |

In Fall 3 und 4 schaltet das Modell 20 mΩ parallel zur Last. Bei 60 µs endet der erste PWM-Puls. PB0 zieht `INA_LATCH_1` ab 70 µs für 2 µs auf Low. Der zweite Puls beginnt bei 90 µs bei weiterhin bestehendem Kurzschluss.

## Zuordnung zum Schaltplan

Die Netzliste ist manuell gepflegt. Die Referenzen folgen [LED Outputs.kicad_sch](../../LED%20Outputs.kicad_sch). SPICE benötigt je nach Bauteil ein zusätzliches Präfix, etwa `MQ403`, `QQ402A` und `XU401`.

| Funktion | Frühere Simulation | Schaltplan und aktuelles Modell |
| --- | --- | --- |
| Strompfad | C27, R62, C30, Q3 | C401, R402, C404, Q403 |
| Treiber | Q13A/B, R1, R5, D7, R72, R76 | Q402A/B, R407, R406, D402, R408, R409 |
| PWM und Abschaltung | Q9, R2, R3, D25, R82 | Q401, R405, R404, D401, R401 |
| Strommessung | U5, R68, C38 | U401, R403, C403 |

Der Pulldown R404 an `PWM_0` (PB3) beträgt jetzt 4,7 kΩ. R301 zieht `INA_LATCH_1` (PB0) mit 100 kΩ auf 3,3 V. Für den früheren Parametersatz in einer Kopie von `kanal1.cir` die Zeile `R404 pwm 0 4.7k` durch `R404 pwm 0 100k` ersetzen und die Zeile `R301 v33 ina_latch_1 100k` entfernen.

## Modellgrenzen

- Die Halbleitermodelle in `models.lib` sind Näherungen. U401 bildet Verstärkung, Verzögerung, Hysterese, Latch und Open-Drain-Ausgang nach. Das Modell hat keine Versorgungspins. Die Wirkung von C402 und der 3,3-V-Versorgung auf U401 bleibt damit offen.
- `INA_LIMIT` liegt ideal auf 1,0 V. Die DAC-Ansteuerung über R302, R303 und C301 entfällt. R402 mit 2 mΩ und die Verstärkung 100 ergeben nominal 0,2 V/A und damit eine Auslöseschwelle von 5 A. Während der Abschaltverzögerung kann der Strom weit darüber steigen.
- Das Modell treibt `PWM_0` mit 3,3 V über 40 Ω und PB0 mit einer idealen Spannungsquelle. Damit beeinflusst R301 nur den Strom der Quelle. Hochohmige GPIO-Zustände beim Start, D403 mit R410 und die MCU-Eingangslasten an `OC_ALERT_1` (PB8) und `I_SENSE_1` (PC2) fehlen. Das Messfilter R403/C403 ist enthalten.
- Die Ersatzquelle für `V_IN_B` verwendet 10 mΩ und 200 nH in Reihe sowie einen angenommenen externen Puffer von 47 µF mit 30 mΩ ESR. Dieser Puffer ist eine Testannahme. Die Last besteht aus einem Widerstand mit 1 µH Zuleitung. Eingangsschutz, weitere Kanäle, Leiterplattenparasitika und Erwärmung fehlen.
- Die 24-V-Kurzschlussfälle erreichen im Modell rund 50 A und −44,5 V an Q403. Der angesetzte Durchbruchparameter `BV=44` prägt den Spannungsverlauf. Aus diesen Näherungen lässt sich keine Freigabe für den Kurzschlussbetrieb ableiten.
