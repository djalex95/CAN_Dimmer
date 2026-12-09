# Arbeitsstand CAN LED Dimmer

Stand: 09.12.2026. Laufender Arbeitsstand; Spezifikation und Revisionshistorie stehen in der `README.md`.

## Git

- `main` = `c2d9d3f` (Rev 0.6, Layout R52–R59), gepusht.
- `bibliothek` (nicht gepusht, 2 Commits vor main):
  - `e3cb876` Umstellung auf gemeinsame Bibliothek AH_Bauteile (Projektbibliotheken entfernt)
  - `6bde892` D18–D21 auf `AH_Bauteile:LED_KA`, R1/R4/R9/R13 auf `R_1206_RESC3216X70`
- Nach Freigabe: `bibliothek` per Fast-Forward nach `main`, Branch löschen, Alex pusht.

## Letzte Prüfung (09.12.2026, Branch bibliothek)

- ERC 0.
- DRC: 0 Fehler, 0 offene Verbindungen, 0 Footprint-Fehler; 32 Warnungen, alle bewusst:
  - 26 × `lib_footprint_mismatch`: gekürzte Bestückungsdruck-Linien bei dicht platzierten Teilen (u. a. R2/R3/R41, R15/R16/R19/R20/R48, R24–R26, D3/D4/D6, C9–C13, Q5/Q12, U4/C7, Y1), damit sich keine Umrisse überlappen.
  - 5 × Schrifthöhe 0,6 mm vor J5, 1 × ungespiegelter Lagenmarker „4“.
- Netzliste: 147 Bauteile, 163 Netze; gegenüber main identisch bis auf die NC-Pins 2/4 von Y1.
- Aus KiCad-Standardbibliotheken nur noch: J11 (Conn_01x03 / PinHeader_1x03), Footprints U3 (LQFP-64), D23/D24 (SOT-23), H1–H4.

## Offene Punkte

1. Schaltplan (Branch bibliothek) optisch nacharbeiten: Referenz-/Wertfelder der getauschten Symbole, Label-Anordnung an U2/U3/U4; L1, Y1, U2 wurden verschoben.
2. R18/R20 (R_SENSE 1,8 kΩ): MPN im Schaltplan fehlt; vorgesehen ERJ-PA3F1801V (0603, 0,25 W Anti-Surge). Erst nach Freigabe durch Alex eintragen.
3. Bestellen: BAT54S,215 (D23/D24) und ERJ-PA3F1801V (R18/R20), Bestand in Part-DB 0.
4. Part-DB-Projekt: J11 als nicht bestückt markieren.
5. Fertigungsdaten Rev 0.6 noch nicht erzeugt (Gerber von Rev 0.5 enthalten die neue Strommessung nicht).
6. Sicherungsangaben vereinheitlichen (10 A im Schaltplan, 15 A in der README).
7. Prototyp: Last-, Temperatur- und Transientenprüfung; 3V3 im IS-Fehlerfall messen.

## Hinweise

- Betrieb nur im 12-V-Bordnetz.
- Part-DB-Projekt „CAN LED Dimmer Rev. 0.6“ (ID 1); Import-CSV unter `HW_Projects/_lib/dimmer_bom_partdb.csv`.
