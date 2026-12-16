"""Independent geometric checks for the CAN LED Dimmer Rev061 KiCad 10 fabrication ZIP.

Run with Python 3.9+ (standard library only). Uses the repository PCB and ZIP
when installed in docs/design/checks_rev061_20261216.
Optional positional arguments supply a different ZIP and corresponding PCB.

All internal coordinates and diameters use nanometres. Gerber Y is negated
to match KiCad. This regression test uses the KiCad 10 RS-274X subset for this board. It does not evaluate solderability or thermal ratings.
"""
import argparse
from pathlib import Path
from collections import Counter
import math, json, re, zipfile, hashlib


if not __debug__:
    raise RuntimeError('Run without -O so validation assertions stay enabled.')
pcb_name = 'CAN LED Dimmer.kicad_pcb'
root = next((base for base in Path(__file__).resolve().parents if (base / pcb_name).is_file()), Path.cwd())


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('archive', nargs='?', type=Path, default=root / 'manufacturing/2026-12-16_rev061/CAN_LED_Dimmer_Rev061_Gerber.zip')
parser.add_argument('pcb', nargs='?', type=Path, default=root / pcb_name)
args = parser.parse_args()
board = args.pcb.read_text(encoding='utf-8-sig')
print('PCB SHA256', hashlib.sha256(args.pcb.read_bytes()).hexdigest())
print('ZIP SHA256', hashlib.sha256(args.archive.read_bytes()).hexdigest())


def obj(kind, text=board, indent=1):
    return re.findall('^\\t{%d}\\(%s(?=\\s|\\))[\\s\\S]*?^\\t{%d}\\)' % (indent, kind, indent), text, flags=re.M)


def nums(kind, text):
    return tuple(map(float, re.search('\\(' + kind + ' ([^\\)]*)\\)', text).group(1).split()))


def rename(text):
    return re.search('\\(property "Reference" "([^"]+)"', text).group(1)


def mn(x):
    return round(x * 1000000.0)


def countq(s):
    return {d: sum((1 for h in s if h[2] == d)) for d in sorted(set((h[2] for h in s)))}


def norm(x, y):
    return (mn(x), mn(y))


def edge(a, b):
    return tuple(sorted([a, b]))


def c7(t):
    return tuple((x / 1000000.0 for x in t))


# Assemble plated and non-plated hole lists from local pad coordinates.
expected = {'PTH': [], 'NPTH': []}
flashes = {}
supply_pads = {}
for t in obj('via'):
    xy = norm(*nums('at', t))
    expected['PTH'].append(xy + (mn(nums('drill', t)[0]), 'via'))
    flashes[xy] = (mn(nums('size', t)[0]), 'via')
for f in obj('footprint'):
    ref = rename(f)
    x, y, a = (*nums('at', f), 0)[:3]
    c, s = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    for pad in obj('pad', f, 2):
        m = re.match('^\\t\\t\\(pad "([^"]*)" (\\S+) (\\S+)', pad)
        pin, attr, shape = m.groups()
        u, v = nums('at', pad)[:2]
        xy = norm(x + u * c + v * s, y - u * s + v * c)
        if ref in ('F203', 'F204', 'D205', 'D206'):
            assert attr == 'smd' and shape == 'rect' and '(layer "F.Cu")' in f
            supply_pads[ref, pin] = xy
            branch = 'D205' if ref in ('F203', 'D205') else 'D206'
            net = {'1': f'Net-({branch}-K)', '2': 'V_MCU', 'C': f'Net-({branch}-K)',
                   'A': 'V_IN_B' if branch == 'D205' else 'V_IN_A'}[pin]
            assert f'(net "{net}")' in pad
            if ref.startswith('F'):
                assert nums('size', pad) == (1, 1.8) and a % 180 == 90
                assert nums('solder_mask_margin', pad) == (0.025,)
                assert '(layers "F.Cu" "F.Mask" "F.Paste")' in pad
        if attr in ['thru_hole', 'np_thru_hole']:
            da, = nums('drill', pad)
            key = 'PTH' if attr == 'thru_hole' else 'NPTH'
            expected[key].append(xy + (mn(da), ref + '.' + pin))
            if key == 'PTH':
                flashes[xy] = (mn(nums('size', pad)[0]), ref + '.' + pin)
    if ref == 'JP101':
        assert a == 0 and '(layer "B.Cu")' in f
        jp = norm(x, y)
        assert jp == (191650000, 79700000)
        assert '(layers "B.Cu" "B.Mask")' in f
assert sum((len(v) for v in expected.values())) == board.count('(drill ')
lines = [edge(norm(*nums('start', t)), norm(*nums('end', t))) for t in obj('gr_line') if '(layer "Edge.Cuts")' in t]
assert len(lines) == 4
bounds = [max(v) - min(v) for v in zip(*(a for pair in lines for a in pair))]
assert bounds == [100000000, 80000000]
print('Board holes', [(k, len(v), countq(v)) for k, v in expected.items()], 'outline', bounds)


# Read the ZIP directly and validate the job, layer functions and units.
with zipfile.ZipFile(args.archive) as z:
    assert z.testzip() is None
    assert len(z.namelist()) == 12 and len(set(z.namelist())) == 12
    files = {f: z.read(f).decode('utf-8-sig').replace('\r\n', '\n') for f in z.namelist()}
job, = [f for f in files if f.endswith('.gbrjob')]
meta = json.loads(files[job])
g = meta['GeneralSpecs']
print('Job', g)
assert g['LayerNumber'] == 4 and g['BoardThickness'] == 1.6 and (g['ProjectId']['Revision'] == '0.6.1')
assert len(meta['FilesAttributes']) == 9
assert len(files) == 12
assert set((f['FileFunction'] for f in meta['FilesAttributes'])) == set('Copper,L1,Top Copper,L2,Inr Copper,L3,Inr Copper,L4,Bot Legend,Top Legend,Bot SolderMask,Top SolderMask,Bot Profile'.split())
text = {}
for f in meta['FilesAttributes']:
    n = f['FileFunction']
    t = files[f['Path']]
    text[n] = t
    assert t.strip().endswith('M02*') and '%FSLAX46Y46*%' in t and ('%MOMM*%' in t)
    nf = n if n != 'Profile' else 'Profile,NP'
    assert '%tf.filefunction,' + nf.lower() + '*%' in t.lower(), (n, t[:400])
    assert n == 'Profile' or '%TF.FilePolarity,' + f['FilePolarity'] + '*%' in t
    assert '%TF.SameCoordinates,Original*%' in t and ',0.6.1*%' in t
    assert 'D01*' in t or 'D03*' in t


# Compare outline centre lines. Job dimensions include the 0.1 mm pen width.
tf = text['Profile']
start = None
segments = []
for x, y, op in re.findall('X(-?\\d+)Y(-?\\d+)D0(\\d)\\*', tf):
    pt = (int(x), -int(y))
    if op == '1':
        assert start is not None
        segments.append(edge(start, pt))
    else:
        assert op == '2'
    start = pt
assert sorted(lines) == sorted(segments), (lines, segments)
assert 'G02*' not in tf and 'G03*' not in tf
print('Outline positions and all nine header assignments OK')


# Match Excellon holes one to one with 0.5 micrometre rounding per axis and diameter.
exvias = []
for key, holes in expected.items():
    dpath, = [f for f in files if f.endswith('-' + key + '.drl')]
    t = files[dpath]
    assert 'FileFunction,' + ('Plated' if key == 'PTH' else 'NonPlated') + ',1,4,' + key in t
    assert 'METRIC' in t and 'G90' in t and t.strip().endswith('M30')
    tools = {i: mn(float(d)) for i, d in re.findall('^T(\\d+)C([0-9.]+)$', t, re.M)}
    tocheck = holes[:]
    maxdiff = (0, 0, 0)
    actual = []
    active = None
    for line in t.splitlines():
        if re.fullmatch('T\\d+', line):
            active = tools[line[1:]]
        if line.startswith('X'):
            m = re.fullmatch('X(-?[0-9.]+)Y(-?[0-9.]+)', line)
            x, y = map(float, m.groups())
            pt = (mn(x), -mn(y), active)
            actual.append(pt)
            matches = [p for p in tocheck if all((abs(a - b) <= 500 for a, b in zip(pt, p)))]
            assert len(matches) == 1, (line, pt, matches, sorted(tocheck, key=lambda t: sum((abs(a - b) for a, b in zip(t, pt))))[:2])
            p = matches[0]
            if p[3] == 'via':
                exvias.append(pt)
            maxdiff = tuple((max(abs(a - b), c) for a, b, c in zip(p, pt, maxdiff)))
            tocheck.remove(p)
    assert not tocheck, tocheck[:2]
    print(key, len(actual), 'match, max error X,Y,D in nm', maxdiff, countq(actual))


def apertures(t):
    return {i: (k, tuple((mn(float(a)) for a in d.split('X')))) for i, k, d in re.findall('%ADD(\\d+)([RCO]|RoundRect),([-0-9.X]+)\\*%', t)}


def getflashes(t):
    dt = apertures(t)
    fd = {}
    act = net = part = None
    for ln in t.splitlines():
        if ln.startswith('D') and ln[-1] == '*':
            act = ln[1:-1]
        elif ln.startswith('%TO.N,'):
            net = ln[6:-2]
        elif ln.startswith('%TO.P,'):
            part = ln[6:-2]
        elif ln == '%TD*%':
            net = part = None
        elif ln.endswith('D03*'):
            m = re.fullmatch('X(-?\\d+)Y(-?\\d+)D03\\*', ln)
            xy = (int(m[1]), -int(m[2]))
            fd.setdefault(xy, []).append((dt.get(act), net, part))
    return fd


cu = {n: getflashes(t) for n, t in text.items() if n.startswith('Copper')}
mask = {n: getflashes(t) for n, t in text.items() if n.startswith('SolderMask')}


# Compare each plated hole position and pad size on all four copper layers.
for n, fd in cu.items():
    missing = [(k, v) for k, v in flashes.items() if k not in fd]
    wrong = [(k, v, fd[k]) for k, v in flashes.items() if k in fd and (not any((a and min(a[1]) == v[0] for a, net, p in fd[k])))]
    print(n, len(flashes) - len(missing), 'of', len(flashes), 'matched', len(wrong), 'wrong diameters', missing[:2], wrong[:2])
    assert not missing and (not wrong)


for n, fd in mask.items():
    pths = [k for k, v in flashes.items() if v[1] != 'via']
    assert all((k in fd for k in pths))
    assert not any((k in fd for k, v in flashes.items() if v[1] == 'via'))
    print(n, len(pths), 'plated through-hole pad flashes, no via flashes')


# Verify the cuttable JP101 bridge and continuous solder mask window.
for n in ['Copper,L4,Bot', 'SolderMask,Bot']:
    t = text[n]
    m = re.search('%TO.C,JP101\\*%\\nG36\\*\\n([\\s\\S]*?)G37\\*', t)
    pts = [(int(u), -int(v)) for u, v in re.findall('X(-?\\d+)Y(-?\\d+)D0[12]\\*', m[1])]
    assert pts[0] == pts[-1] and len(pts) == 5
    x, y = jp
    w, h = (700000, 300000) if n in cu else (500000, 1500000)
    assert set(pts) == {(x + u * w // 2, y + v * h // 2) for u in (-1, 1) for v in (-1, 1)}
    assert all(((u == i) ^ (v == j) for (u, v), (i, j) in zip(pts, pts[1:])))
    for d, net_label, padref in [(1, '/MCU - Bluetooth - CAN/VE_CAN_GND', 'JP101,1,'), (-1, 'GND', 'JP101,2,')]:
        (ap, net, part), = (cu if n in cu else mask)[n][x + d * 750000, y]
        assert ap == ('R', (1000000, 1500000))
        if n in cu:
            assert net == net_label and part.startswith(padref)
    print(n, 'JP101 pads, central region', w / 1000000.0, h / 1000000.0, 'mm OK')


def thermals(t, n):
    """Measure terminal thermal widths at two transverse sections. J201 ground spokes are diagonal. Even crossings cancel polygon seams."""
    regs = []
    for region in re.findall('G36\\*\\n([\\s\\S]*?)G37\\*', t):
        pts = [(int(u), -int(v)) for u, v in re.findall('X(-?\\d+)Y(-?\\d+)D0[12]\\*', region)]
        for a, b in zip(pts, pts[1:]):
            regs.append((a, b))
    tocheck = {}
    for xy, (d, ref) in flashes.items():
        if not re.fullmatch('J[24567]01\\.\\d', ref):
            continue
        neck = 1000000 if ref in ['J201.1', 'J201.2', 'J201.7', 'J201.8'] else 800000
        x, y = xy
        near = [(a, b) for a, b in regs if min(a[0], b[0]) < x + 1400000 and max(a[0], b[0]) > x - 1400000 and (min(a[1], b[1]) < y + 1400000) and (max(a[1], b[1]) > y - 1400000)]
        if ref in ['J201.3', 'J201.4', 'J201.5', 'J201.6']:

            def rotate(p):
                u, v = (p[0] - x, p[1] - y)
                return (x + (u + v) / math.sqrt(2), y + (v - u) / math.sqrt(2))
            near = [(rotate(a), rotate(b)) for a, b in near]
        cnt = 0
        for axis in (0, 1):
            for side in (-1, 1):
                for rad in (1010000, 1160000):
                    cross = []
                    cut = xy[axis] + side * rad
                    cent = xy[1 - axis]
                    for a, b in near:
                        l, r = (a[axis], b[axis])
                        if min(l, r) <= cut < max(l, r):
                            v = a[1 - axis] + (cut - l) / (r - l) * (b[1 - axis] - a[1 - axis]) - cent
                            if abs(v) < 570000:
                                cross.append(round(v))
                    cross = [w for w, q in Counter(cross).items() if q % 2]
                    if cross:
                        if not (len(cross) == 2 and max((abs(abs(v) - neck / 2) for v in cross)) <= 100):
                            assert ',Inr' in n and cu[n][xy][0][1] != 'GND', (n, ref, axis, side, rad, cross)
                        else:
                            cnt += 1
        assert cnt == (8 if ',Inr' not in n or cu[n][xy][0][1] == 'GND' else 0), (n, ref, cnt)
        tocheck[ref] = cnt // 2
    assert len(tocheck) == 24
    return tocheck


for n in cu:
    a = thermals(text[n], n)
    print(n, Counter(a.values()), [(k, v) for k, v in sorted(a.items()) if v not in (0, 4)], sorted((k for k, v in a.items() if not v)))


def apert(xy, ap):
    """Describe a mask opening as a central rectangle swept by a disk."""
    kind, size = ap
    if kind == 'C':
        return (*xy, 0, 0, size[0] / 2)
    if kind == 'R':
        return (*xy, size[0] / 2, size[1] / 2, 0)
    assert kind == 'RoundRect'
    radius, *coords, rot = size
    assert rot == 0 and len(coords) == 8
    ex, ey = (abs(coords[0]), abs(coords[1]))
    assert set(zip(coords[::2], coords[1::2])) == {(i * ex, j * ey) for i in (-1, 1) for j in (-1, 1)}
    return (*xy, ex, ey, radius)


def dist(a, b):
    x, y, u, v, r = a
    x2, y2, u2, v2, r2 = b
    return math.hypot(max(0, abs(x - x2) - u - u2), max(0, abs(y - y2) - v - v2)) - r - r2


for n, fd in mask.items():
    shapes = [apert(k, ap) for k, d in fd.items() for ap, net, p in d]
    assert len(shapes) == text[n].count('D03*')
    if n == 'SolderMask,Bot':
        shapes.append((*jp, 250000, 750000, 0))
    assert text[n].count('G36*') == int(n == 'SolderMask,Bot')
    d, x, y, s = min(((dist((x, y, 0, 0, d / 2), s), x, y, s) for x, y, d in exvias for s in shapes))
    assert d >= 100000
    print(n, len(shapes), 'mask openings, closest via drill to mask in mm', d / 1000000.0, c7((x, y)), c7(s))
    gaps = sorted(((dist(a, b), a, b) for i, a in enumerate(shapes) for b in shapes[i + 1:]))
    shared = [(a, b) for g, a, b in gaps if g <= 0]
    if n == 'SolderMask,Top':
        assert len(shared) == 4 and all(((167001100, 88903600) in (a[:2], b[:2]) for a, b in shared)), 'Expected only the U201 exposed pad and its four extensions'
    else:
        assert len(shared) == 2 and all((jp in (a[:2], b[:2]) for a, b in shared)), 'Expected only JP101'
    assert min((g for g, a, b in gaps if g > 0)) >= 135000
    print(n, 'contacts', sum((1 for g, a, b in gaps if g <= 0)), 'closest distinct', next(((g / 1000000.0, c7(a), c7(b)) for g, a, b in gaps if g > 0)))



# Rev061 adds F203 and F204. Verify the actual copper paths in addition to
# the pad names. Distances are in nm. Rectangles are (cx, cy, half_x, half_y).
top = 'Copper,L1,Top'
inner = 'Copper,L3,Inr'


def strokes(layer):
    """Read KiCad's straight strokes. Region contours are handled separately."""
    t = text[layer]
    assert not any(token in t for token in ('%LPC', 'G02*', 'G03*'))
    tools = apertures(t)
    net = code = previous = None
    for line in re.sub(r'G36\*.*?G37\*', '', t, flags=re.S).splitlines():
        if line.startswith('%TO.N,'):
            net = line[6:-2]
        elif line == '%TD*%':
            net = None
        elif line.startswith('D'):
            code = line[1:-1]
        elif line.startswith('X'):
            m = re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*', line)
            assert m, line
            position = int(m[1]), -int(m[2])
            if m[3] == '1':
                kind, (width,) = tools[code]
                assert kind == 'C' and previous
                yield net, width, edge(previous, position)
            previous = position


def hits_box(segment, box, margin=0):
    """Clip a line segment to a closed box, conservatively widened for copper."""
    a, b = segment
    t0, t1 = 0.0, 1.0
    for i in (0, 1):
        radius = box[i + 2] + margin
        delta = b[i] - a[i]
        offset = box[i] - a[i]
        if delta == 0:
            if abs(offset) > radius:
                return False
        else:
            lo, hi = sorted(((offset - radius) / delta, (offset + radius) / delta))
            t0, t1 = max(t0, lo), min(t1, hi)
    return t0 <= t1


def check_isolation(boxes, allowed_pads, link):
    """Exclude any other front copper touching the two pads or their trace."""
    for xy, flashes_here in cu[top].items():
        if xy not in allowed_pads:
            for ap, name, part in flashes_here:
                assert all(dist(apert(xy, ap), (*box, 0)) > 0 for box in boxes), (xy, name, part)
    for route in routes[top]:
        if route != link:
            _, width, segment = route
            assert not any(hits_box(segment, box, width / 2) for box in boxes), route
    for region in re.findall(r'G36\*(.*?)G37\*', text[top], re.S):
        pts = [(int(x), -int(y)) for x, y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*', region)]
        assert pts[0] == pts[-1] and region.count('D02*') == 1
        for box in boxes:
            x, y = box[:2]
            inside = False
            for a, b in zip(pts, pts[1:]):
                if max(a[1], b[1]) < y - box[3] or min(a[1], b[1]) > y + box[3]:
                    continue
                assert not hits_box((a, b), box), ('polygon edge', box, a, b)
                if (a[1] > y) != (b[1] > y):
                    crossing = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])
                    if crossing > x:
                        inside = not inside
            assert not inside, ('covered by zone', box)


routes = {layer: list(strokes(layer)) for layer in (top, inner)}
vias = []
for fuse, diode, source in [('F203', 'D205', 'V_IN_B'), ('F204', 'D206', 'V_IN_A')]:
    cathode = 'Net-(' + diode + '-K)'
    for pin, net in [('1', cathode), ('2', 'V_MCU')]:
        xy = supply_pads[fuse, pin]
        (ap, label, part), = cu[top][xy]
        assert ap == ('R', (1800000, 1000000))
        assert label == net and part.split(',')[:2] == [fuse, pin]
        (opening, _, _), = mask['SolderMask,Top'][xy]
        assert apert(xy, opening) == (*xy, 900000, 500000, 25000)
    for pin, net in [('A', source), ('C', cathode)]:
        (ap, label, part), = cu[top][supply_pads[diode, pin]]
        assert ap == ('R', (1826500, 1921900))
        assert label == net and part.split(',')[:2] == [diode, pin]

    k = supply_pads[diode, 'C']
    p = supply_pads[fuse, '1']
    q = supply_pads[fuse, '2']
    assert p[1] == k[1] and q == (p[0], p[1] + 2800000)
    link = (cathode, 500000, edge(k, p))
    assert [r for r in routes[top] if r[0] == cathode] == [link]
    boxes = [(*k, 913250, 960950), (*p, 900000, 500000),
             ((k[0] + p[0]) / 2, k[1], abs(p[0] - k[0]) / 2, 250000)]
    check_isolation(boxes, {k, p}, link)
    via = norm(172.9011, q[1] / 1e6)
    assert flashes[via] == (600000, 'via') and (*via, 300000, 'via') in expected['PTH']
    assert all(fd[via][0][1] == 'V_MCU' for fd in cu.values())
    assert ('V_MCU', 400000, edge(q, via)) in routes[top]
    vias.append(via)
    print(f'{source} -> {diode}.C -> {fuse}.1, isolated cathode branch, 0.50 mm track')
    print(fuse, '1.00 x 1.80 mm pads, 1.05 x 1.85 mm mask apertures')
assert ('V_MCU', 400000, edge(*vias)) in routes[inner]
print('F203.2 and F204.2 share V_MCU via 0.40 mm front and In2.Cu traces.')

print('PASS: Rev061 ZIP and PCB geometry')
