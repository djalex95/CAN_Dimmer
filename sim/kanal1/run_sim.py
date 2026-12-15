"""Run the four post-D404 cases with KiCad Python and ngspice."""
from pathlib import Path
from xml.sax.saxutils import escape

from channel import run_directory, simulate


BASE = Path(__file__).resolve().parent
RES = BASE / 'results'


def de(value, places=2):
    return f'{value:.{places}f}'.replace('.', ',')


def envelope(t, y, tmax):
    """Preserve both extrema in every horizontal time bin, including short peaks."""
    start = 0
    while start < len(t):
        stop = start + 1
        limit = (int(t[start] / tmax * 680) + 1) * tmax / 680
        while stop < len(t) and t[stop] < limit:
            stop += 1
        group = range(start, stop)
        yield from sorted({min(group, key=y.__getitem__), max(group, key=y.__getitem__)})
        start = stop


def plot(d, path, title, fault):
    panels = [
        ('Laststrom am Leitungsende', 'A', d.i, '#267a70'),
        ('Q403 · Drainstrom', 'A', d.fet, '#2456ab'),
        ('D404 · Freilaufstrom', 'A', d.diode, '#b25319'),
        ('Q403 · Drain gegen Source', 'V', d.ds, '#7b368f'),
        ('OC_ALERT_1', 'V', d.alert, '#983840'),
    ]
    tmax = d.t[-1]
    lead, width = 186, 775
    events = [(10, 'PWM ein'), (50, 'PWM aus'), (d.trst, 'RESET')]
    if fault:
        events.append((30, 'Kurzschluss'))
    x = lambda tm: lead + tm / tmax * width
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="685" viewBox="0 0 1000 685" font-family="Segoe UI, Arial" fill="#16293a">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="20" y="29" font-size="19" font-weight="bold">{escape(title)}</text>',
        '<text x="20" y="53" font-size="13">Modell mit D404 · 6 A Hardwaregrenze · Zeit ab Simulationsstart</text>',
    ]
    for row, (desc, unit, data, color) in enumerate(panels):
        top = 92 + row * 111
        lo, hi = min(0, min(data)), max(0, max(data))
        svg.append(f'<rect x="{lead}" y="{top}" width="{width}" height="95" fill="#f1f5f8"/>')
        svg.append(f'<text x="16" y="{top+45}" font-size="13" fill="{color}">{desc}</text>')
        svg.append(f'<text x="16" y="{top+65}" font-size="12">{de(lo)} bis {de(hi)} {unit}</text>')
        y = lambda n: top + 5 + 85 * (hi-n) / max(hi-lo, 1e-6)
        svg.append(f'<path d="M {lead},{y(0):.2f} h {width}" stroke="#c3cdd6"/>')
        pts = ' '.join(f'{x(d.t[k]):.2f},{y(data[k]):.2f}' for k in envelope(d.t, data, tmax))
        svg.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="1.6" fill="none"/>')
    for us, label in events:
        pos = x(us*1e-6)
        svg.append(f'<path d="M {pos:.2f} 92 v 539" stroke="#718291" stroke-dasharray="3 4"/>')
        svg.append(f'<text x="{pos:.2f}" y="82" font-size="12" text-anchor="middle">{label}</text>')
    for us in range(0,round(tmax*1e6)+1,10):
        svg.append(f'<text x="{x(us*1e-6):.2f}" y="657" font-size="12" text-anchor="middle">{us} µs</text>')
    svg.append('</svg>')
    path.write_text('\n'.join(svg), encoding='utf8')


def main():
    RES.mkdir(exist_ok=True)
    lines = [
        '# Kanal 1 mit D404 · Rev. 0.6',
        '',
        'Ein einzelner PWM-Puls an ohmscher Last. Alle Werte sind Modellrechnungen. '
        'Die [Modellannahmen](../README.md) und der [Vergleich vor Auswahl von D404](../Review_12V.md) erklären die Grenzen.',
        '',
        '| Einsatz | Spannung | Last | Leitung | I bei 29 µs | Spitzenstrom Last | Spitzenstrom D404 | U_DS min. Q403 | OUT min. |',
        '|---|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    details = []
    with run_directory():
        for fault in (False, True):
            for v, label in [(12, '12V'), (14.4, '14V4')]:
                r, lc = v/5, 1 if fault else 2
                d = simulate(BASE, v, r, lc, fault)
                mode = 'Kurzschluss' if fault else 'PWM'
                title = f'{de(v,1)} V · {mode} · 5 A Nennlast · {lc} µH Ausgangsleitung'
                image = f'd404_{label}_{mode.lower()}.svg'
                plot(d, RES / image, title, fault)
                lines.append(
                    f'| [{mode}]({image}) | {de(v,1)} V | {de(r)} Ω | {lc} µH | {de(d.i29)} A | '
                    f'{de(max(d.i))} A | {de(max(d.diode))} A | {de(min(d.ds))} V | {de(min(d.out))} V |')
                if fault:
                    details.append(
                        f'| {de(v,1)} V | {de(d.ta*1e6-30)} µs | {de(d.tfet*1e6-30)} µs | '
                        f'{de(d.tload*1e6-30)} µs | {de(d.alert48)} V | {de(d.after)} V |')
    lines.extend([
        '', '## Abschaltung bei Kurzschluss',
        '',
        'Bei 30 µs schließt ein Widerstand von 20 mΩ das ferne Leitungsende kurz. '
        'Alle Verzögerungen beziehen sich auf diesen Zeitpunkt. Als abgeschaltet gilt ein Strom, '
        'dessen Betrag nach dem letzten Überschreiten dauerhaft unter 0,5 A bleibt.',
        '',
        '| Spannung | ALERT unter 1 V | Q403 unter 0,5 A | Last unter 0,5 A | ALERT bei 48 µs | ALERT nach Quittierung |',
        '|---|---:|---:|---:|---:|---:|',
        *details,
        '',
        'D404 übernimmt den Leitungsstrom nach dem Abschalten von Q403. Die 6-A-Schwelle löst den Abschaltvorgang aus. '
        'Die Verzögerung bis zum Abschalten erlaubt deutlich höhere Spitzenströme. '
        'PWM endet bei 50 µs und bleibt aus. RESET wird ab 125 µs für 2 µs auf Low gezogen. '
        'Der letzte Tabellenwert wird bei 132 µs abgelesen.',
        '',
        'Die angenommene Diodenkennlinie ist bei hohen Pulsströmen unsicher. '
        'Den tatsächlichen Strom, die Spannungsspitzen und die Erwärmung am Muster prüfen.', '',
    ])
    report = '\n'.join(lines)
    (RES / 'ergebnisse.md').write_text(report, encoding='utf8')
    print(report)


if __name__ == '__main__':
    main()
