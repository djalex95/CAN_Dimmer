"""Kanal-Simulation CAN LED Dimmer Rev 0.6 mit dem ngspice aus KiCad.

PowerShell im Simulationsordner mit KiCad-Python
    & "C:/Program Files/KiCad/10.0/bin/python.exe" ./run_sim.py

Ergebnis: results/<szenario>.svg und results/ergebnisse.md
"""
import ctypes
import math
import os
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
KICAD_BIN = Path(sys.executable).resolve().parent
DLL = KICAD_BIN / 'ngspice.dll'
if os.name != 'nt' or not DLL.is_file():
    raise SystemExit(f'Bitte mit python.exe aus dem KiCad-10-bin-Ordner unter Windows starten. Gesucht wurde {DLL}.')

# Die relative .include- und wrdata-Syntax funktioniert auch bei Leerzeichen im Projektpfad.
os.chdir(HERE)
RES = Path('results')
RES.mkdir(exist_ok=True)
_dll_directory = os.add_dll_directory(str(KICAD_BIN))
ng = ctypes.CDLL(str(DLL))
LOG = []
_P = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
_E = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
_cb = _P(lambda s, i, u: LOG.append(s.decode(errors='replace')) or 0)
_ex = _E(lambda *a: 0)
ng.ngSpice_Init(_cb, _cb, _ex, None, None, None, None)


def cmd(c):
    if ng.ngSpice_Command(c.encode()):
        raise RuntimeError(f'ngspice konnte {c!r} nicht ausführen.\n' + '\n'.join(LOG[-12:]))


SCENARIOS = [
    # name, Titel, Parameter, Simulationsende, BSS138-Modell
    ('s1_12V_2A', '12 V, 2 A Last beim Ein- und Ausschalten',
     dict(VSUP=12, RLOAD=6, TON='40u'), '80u', 'BSS138'),
    ('s2_24V_2A', '24 V, 2 A Last beim Ein- und Ausschalten',
     dict(VSUP=24, RLOAD=12, TON='40u'), '80u', 'BSS138'),
    ('s3_24V_kurzschluss', '24 V, Kurzschluss am Ausgang, Grenze 5 A, Latch und Quittieren',
     dict(VSUP=24, RLOAD=12, TON='50u', TSH='30u', VLIM=1.0, TRST='70u', TPWM2='90u'), '120u', 'BSS138'),
    ('s4_24V_kurzschluss_vth_min', 'wie 3, BSS138 mit Vth min. 0,8 V (Sperrreserve der Diode)',
     dict(VSUP=24, RLOAD=12, TON='50u', TSH='30u', VLIM=1.0, TRST='70u', TPWM2='90u'), '120u', 'BSS138_LO'),
]


def run(params, tstop, bss):
    LOG.clear()
    net = (HERE / 'kanal1.cir').read_text(encoding='utf8')
    m = re.search(r'^\.param (.*)$', net, re.M)
    p = dict(kv.split('=') for kv in m.group(1).split())
    p.update({k: str(v) for k, v in params.items()})
    net = net.replace(m.group(0), '.param ' + ' '.join(f'{k}={v}' for k, v in p.items()))
    net, count = re.subn(r'^(MQ401 d401 g401 0) BSS138$', r'\1 ' + bss, net, flags=re.M)
    if count != 1:
        raise ValueError('Das BSS138-Modell für Q401 ist nicht eindeutig zugeordnet.')
    gate_resistance = float(re.search(r'^R408 g e (\S+)$', net, re.M).group(1))
    net = net.replace('.end', f'.options method=gear reltol=1e-4\n.tran 5n {tstop} 0 5n uic\n.end')
    cmd('destroy all')
    for line in net.splitlines():
        if line.strip():
            cmd('circbyline ' + line)
    cmd('run')
    vecs = ['v(pwm)', 'v(g401)', 'v(g)', 'v(src)', 'v(e)', 'v(alert)', 'v(ina_out)', 'lcab#branch', 'v(b)', 'v(lim)', 'v(out)']
    f = RES / f'_tmp_{os.getpid()}.txt'
    cmd('set wr_singlescale')
    cmd('set wr_vecnames')
    try:
        cmd(f'wrdata {f.as_posix()} ' + ' '.join(vecs))
        if not f.is_file():
            raise RuntimeError('ngspice lieferte keine Daten.\n' + '\n'.join(LOG[-12:]))
        rows = f.read_text().splitlines()
    finally:
        f.unlink(missing_ok=True)
    hdr = rows[0].split()
    data = [list(map(float, r.split())) for r in rows[1:] if r.strip()]
    if hdr != ['time', *vecs] or not data or any(len(row) != len(hdr) or not all(map(math.isfinite, row)) for row in data):
        raise RuntimeError('Ungültige ngspice-Ausgabe.\n' + '\n'.join(LOG[-12:]))
    if data[-1][0] < float(tstop.removesuffix('u')) * 1e-6 - 1e-12:
        raise RuntimeError('Die Transientenrechnung endete vorzeitig.\n' + '\n'.join(LOG[-12:]))
    cols = {h: [d[i] for d in data] for i, h in enumerate(hdr)}
    t = cols['time']
    out = dict(t=t, pwm=cols['v(pwm)'], g401=cols['v(g401)'], alert=cols['v(alert)'], ina=cols['v(ina_out)'],
               ugs=[g - s for g, s in zip(cols['v(g)'], cols['v(src)'])],
               iload=cols['lcab#branch'],
               idrv=[(g - e) / gate_resistance for g, e in zip(cols['v(g)'], cols['v(e)'])],
               b=cols['v(b)'], src=cols['v(src)'], lim=cols['v(lim)'],
               uds=[o - s for o, s in zip(cols['v(out)'], cols['v(src)'])], vsrc=cols['v(src)'])
    return out


def at(d, key, time):
    t = d['t']
    i = min(range(len(t)), key=lambda k: abs(t[k] - time))
    return d[key][i]


def cross(d, key, level, t0, rising=True):
    t, y = d['t'], d[key]
    for k in range(1, len(t)):
        if t[k] < t0:
            continue
        if rising and y[k - 1] < level <= y[k]:
            return t[k]
        if not rising and y[k - 1] > level >= y[k]:
            return t[k]
    return None


def svg_plot(d, title, fname, marks=()):
    panels = [('pwm', 'PWM_0 (V)', 1), ('g401', 'Gate Q401 (V)', 1), ('ugs', 'U_GS Q403 (V)', 1),
              ('idrv', 'Strom R408 (A)', 1), ('iload', 'Laststrom (A)', 1), ('alert', 'OC_ALERT_1 (V)', 1)]
    W, H, L, R, T, PH, GAP = 900, 0, 120, 20, 40, 95, 18
    H = T + len(panels) * (PH + GAP) + 30
    t = d['t']
    t0, t1 = t[0], t[-1]
    X = lambda x: L + (x - t0) / (t1 - t0) * (W - L - R)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Segoe UI, Arial" font-size="12">',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="{L}" y="22" font-size="15" font-weight="600">{title}</text>']
    for n, (key, lab, _) in enumerate(panels):
        y0 = T + n * (PH + GAP)
        ys = d[key]
        lo, hi = min(ys), max(ys)
        if hi - lo < 1e-9:
            hi, lo = hi + 1, lo - 1
        pad = (hi - lo) * 0.08
        lo, hi = lo - pad, hi + pad
        Y = lambda v: y0 + PH - (v - lo) / (hi - lo) * PH
        s.append(f'<rect x="{L}" y="{y0}" width="{W-L-R}" height="{PH}" fill="none" stroke="#bbb"/>')
        s.append(f'<text x="{L-8}" y="{y0+PH/2+4}" text-anchor="end">{lab}</text>')
        for v in (lo + pad, hi - pad):
            s.append(f'<text x="{L+4}" y="{Y(v)+ (12 if v==hi-pad else -3)}" fill="#666" font-size="10">{v:.3g}</text>')
        if lo < 0 < hi:
            s.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#ddd"/>')
        step = max(1, len(t) // 1500)
        pts = ' '.join(f'{X(t[k]):.1f},{Y(ys[k]):.1f}' for k in range(0, len(t), step))
        s.append(f'<polyline points="{pts}" fill="none" stroke="#1f5fbf" stroke-width="1.4"/>')
    for k in range(0, 11):
        tx = t0 + (t1 - t0) * k / 10
        s.append(f'<text x="{X(tx):.1f}" y="{H-10}" text-anchor="middle" fill="#444">{tx*1e6:.0f} µs</text>')
    for tm, txt in marks:
        s.append(f'<line x1="{X(tm):.1f}" x2="{X(tm):.1f}" y1="{T}" y2="{H-28}" stroke="#d33" stroke-dasharray="4 3"/>')
        s.append(f'<text x="{X(tm)+3:.1f}" y="{T-4}" fill="#d33" font-size="11">{txt}</text>')
    s.append('</svg>')
    (RES / fname).write_text('\n'.join(s), encoding='utf8')


lines = ['# Simulation von Kanal 1, Rev. 0.6', '',
         'Automatisch mit run_sim.py berechnet. Die Last ist ein Widerstand mit 1 µH Zuleitung. '
         'Für die Einordnung der Modellwerte gelten die [Modellgrenzen](../README.md#modellgrenzen).', '']
for name, title, params, tstop, bss in SCENARIOS:
    d = run(params, tstop, bss)
    td = 10e-6
    ton = float(params.get('TON', '40u').rstrip('u')) * 1e-6
    imax = max(d['iload'])
    marks = [(td, 'PWM ein')]
    lines.append(f'## {title}')
    lines.append('')
    lines.append(f'- Q403 hat U_GS = {at(d, "ugs", td + 19e-6):.2f} V im ersten Puls und {at(d, "ugs", 9e-6):.2f} V davor.')
    lines.append(f'- Der Spitzenstrom durch R408 beträgt {max(abs(x) for x in d["idrv"])*1000:.0f} mA.')
    if 'TSH' not in params:
        i_ss = at(d, 'iload', td + ton - 1e-6)
        t10 = cross(d, 'iload', 0.1 * i_ss, td); t90 = cross(d, 'iload', 0.9 * i_ss, td)
        f90 = cross(d, 'iload', 0.9 * i_ss, td + ton, False); f10 = cross(d, 'iload', 0.1 * i_ss, td + ton, False)
        lines.append(f'- Der Laststrom beträgt {i_ss:.2f} A.')
        if t10 and t90:
            lines.append(f'- Einschaltverzögerung {((t10-td)*1e6):.2f} µs, Anstieg von 10 auf 90 % in {((t90-t10)*1e6):.2f} µs.')
        if f90 and f10:
            lines.append(f'- Ausschaltverzögerung {((f90-td-ton)*1e6):.2f} µs, Abfall von 90 auf 10 % in {((f10-f90)*1e6):.2f} µs.')
        marks.append((td + ton, 'PWM aus'))
    else:
        tsh = float(params['TSH'].rstrip('u')) * 1e-6
        ta = cross(d, 'alert', 1.0, tsh, False)
        toff = cross(d, 'iload', 0.5, ta or tsh, False)
        lines.append(f'- Kurzschluss bei {tsh*1e6:.0f} µs, Spitzenstrom im gesamten Lauf {imax:.1f} A.')
        lines.append(f'- Extremwerte an Q403 über den gesamten Lauf sind U_DS = {min(d["uds"]):.1f} V (Minimum), U_GS = {max(d["ugs"]):+.1f} V (Maximum) und U_S = {max(d["vsrc"]):.1f} V (Maximum).')
        if ta:
            lines.append(f'- OC_ALERT_1 fällt nach {(ta-tsh)*1e6:.2f} µs unter 1 V. Am Gate von Q401 liegen 3 µs später {at(d,"g401",ta+3e-6):.2f} V an.')
        else:
            lines.append('- OC_ALERT_1 unterschreitet 1 V im Messfenster nicht.')
        if toff:
            lines.append(f'- Der Strom fällt nach {(toff-tsh)*1e6:.2f} µs unter 0,5 A.')
        reset = float(params['TRST'].removesuffix('u')) * 1e-6
        retry = float(params['TPWM2'].removesuffix('u')) * 1e-6
        i2 = max(x for x, tt in zip(d['iload'], d['t']) if tt > retry)
        lines.append(f'- PB0 wird bei {reset*1e6:.0f} µs für 2 µs auf Low gesetzt. Der zweite PWM-Puls beginnt bei {retry*1e6:.0f} µs mit weiter bestehendem Kurzschluss. '
                     f'Der Spitzenstrom erreicht {i2:.1f} A. Nach 10 µs liegt OC_ALERT_1 bei {at(d,"alert",retry+10e-6):.2f} V, nach 20 µs der Laststrom bei {at(d,"iload",retry+20e-6):.2f} A.')
        marks += [(tsh, 'Kurzschluss'), (td + ton, 'PWM aus'), (reset, 'PB0 low'), (retry, 'PWM ein')]
    lines.append(f'- [Diagramm]({name}.svg)')
    lines.append('')
    svg_plot(d, title, name + '.svg', marks)
    print('ok', name)
(RES / 'ergebnisse.md').write_text('\n'.join(lines), encoding='utf8')
print('\n'.join(lines))
