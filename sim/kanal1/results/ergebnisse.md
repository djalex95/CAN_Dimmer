# Simulation von Kanal 1, Rev. 0.6

Automatisch mit run_sim.py berechnet. Die Last ist ein Widerstand mit 1 µH Zuleitung. Für die Einordnung der Modellwerte gelten die [Modellgrenzen](../README.md#modellgrenzen).

## 12 V, 2 A Last beim Ein- und Ausschalten

- Q403 hat U_GS = -9.62 V im ersten Puls und -0.59 V davor.
- Der Spitzenstrom durch R408 beträgt 111 mA.
- Der Laststrom beträgt 2.01 A.
- Einschaltverzögerung 0.28 µs, Anstieg von 10 auf 90 % in 0.18 µs.
- Ausschaltverzögerung 1.35 µs, Abfall von 90 auf 10 % in 0.31 µs.
- [Diagramm](s1_12V_2A.svg)

## 24 V, 2 A Last beim Ein- und Ausschalten

- Q403 hat U_GS = -14.28 V im ersten Puls und -0.61 V davor.
- Der Spitzenstrom durch R408 beträgt 159 mA.
- Der Laststrom beträgt 2.01 A.
- Einschaltverzögerung 0.24 µs, Anstieg von 10 auf 90 % in 0.10 µs.
- Ausschaltverzögerung 1.61 µs, Abfall von 90 auf 10 % in 0.35 µs.
- [Diagramm](s2_24V_2A.svg)

## 24 V, Kurzschluss am Ausgang, Grenze 5 A, Latch und Quittieren

- Q403 hat U_GS = -14.28 V im ersten Puls und -0.61 V davor.
- Der Spitzenstrom durch R408 beträgt 159 mA.
- Kurzschluss bei 30 µs, Spitzenstrom im gesamten Lauf 50.2 A.
- Extremwerte an Q403 über den gesamten Lauf sind U_DS = -44.5 V (Minimum), U_GS = +1.7 V (Maximum) und U_S = 33.8 V (Maximum).
- OC_ALERT_1 fällt nach 1.01 µs unter 1 V. Am Gate von Q401 liegen 3 µs später 0.29 V an.
- Der Strom fällt nach 4.52 µs unter 0,5 A.
- PB0 wird bei 70 µs für 2 µs auf Low gesetzt. Der zweite PWM-Puls beginnt bei 90 µs mit weiter bestehendem Kurzschluss. Der Spitzenstrom erreicht 49.8 A. Nach 10 µs liegt OC_ALERT_1 bei 0.03 V, nach 20 µs der Laststrom bei -0.03 A.
- [Diagramm](s3_24V_kurzschluss.svg)

## wie 3, BSS138 mit Vth min. 0,8 V (Sperrreserve der Diode)

- Q403 hat U_GS = -14.28 V im ersten Puls und -0.61 V davor.
- Der Spitzenstrom durch R408 beträgt 160 mA.
- Kurzschluss bei 30 µs, Spitzenstrom im gesamten Lauf 50.2 A.
- Extremwerte an Q403 über den gesamten Lauf sind U_DS = -44.5 V (Minimum), U_GS = +1.7 V (Maximum) und U_S = 33.8 V (Maximum).
- OC_ALERT_1 fällt nach 1.01 µs unter 1 V. Am Gate von Q401 liegen 3 µs später 0.29 V an.
- Der Strom fällt nach 4.53 µs unter 0,5 A.
- PB0 wird bei 70 µs für 2 µs auf Low gesetzt. Der zweite PWM-Puls beginnt bei 90 µs mit weiter bestehendem Kurzschluss. Der Spitzenstrom erreicht 49.8 A. Nach 10 µs liegt OC_ALERT_1 bei 0.03 V, nach 20 µs der Laststrom bei 0.08 A.
- [Diagramm](s4_24V_kurzschluss_vth_min.svg)
