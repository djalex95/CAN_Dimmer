# Kanal 1 mit D404 · Rev. 0.6

Ein einzelner PWM-Puls an ohmscher Last. Alle Werte sind Modellrechnungen. Die [Modellannahmen](../README.md) und der [Vergleich vor Auswahl von D404](../Review_12V.md) erklären die Grenzen.

| Einsatz | Spannung | Last | Leitung | I bei 29 µs | Spitzenstrom Last | Spitzenstrom D404 | U_DS min. Q403 | OUT min. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [PWM](d404_12V_pwm.svg) | 12,0 V | 2,40 Ω | 2 µH | 4,95 A | 4,95 A | 3,77 A | -13,18 V | -0,81 V |
| [PWM](d404_14V4_pwm.svg) | 14,4 V | 2,88 Ω | 2 µH | 4,96 A | 4,96 A | 3,60 A | -15,56 V | -0,82 V |
| [Kurzschluss](d404_12V_kurzschluss.svg) | 12,0 V | 2,40 Ω | 1 µH | 4,95 A | 23,30 A | 22,81 A | -16,62 V | -1,47 V |
| [Kurzschluss](d404_14V4_kurzschluss.svg) | 14,4 V | 2,88 Ω | 1 µH | 4,96 A | 27,45 A | 26,85 A | -19,82 V | -1,64 V |

## Abschaltung bei Kurzschluss

Bei 30 µs schließt ein Widerstand von 20 mΩ das ferne Leitungsende kurz. Alle Verzögerungen beziehen sich auf diesen Zeitpunkt. Als abgeschaltet gilt ein Strom, dessen Betrag nach dem letzten Überschreiten dauerhaft unter 0,5 A bleibt.

| Spannung | ALERT unter 1 V | Q403 unter 0,5 A | Last unter 0,5 A | ALERT bei 48 µs | ALERT nach Quittierung |
|---|---:|---:|---:|---:|---:|
| 12,0 V | 0,98 µs | 2,27 µs | 32,20 µs | 0,03 V | 3,30 V |
| 14,4 V | 0,94 µs | 2,33 µs | 35,14 µs | 0,03 V | 3,30 V |

D404 übernimmt den Leitungsstrom nach dem Abschalten von Q403. Die 6-A-Schwelle löst den Abschaltvorgang aus. Die Verzögerung bis zum Abschalten erlaubt deutlich höhere Spitzenströme. PWM endet bei 50 µs und bleibt aus. RESET wird ab 125 µs für 2 µs auf Low gezogen. Der letzte Tabellenwert wird bei 132 µs abgelesen.

Die angenommene Diodenkennlinie ist bei hohen Pulsströmen unsicher. Den tatsächlichen Strom, die Spannungsspitzen und die Erwärmung am Muster prüfen.
