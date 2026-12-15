"""Board-specific KiCad 10 solder-mask checks for CAN LED Dimmer Rev 0.6.
Run from the KiCad project root with KiCad Python and the board path as argument.
All output is in mm. Geometry uses the nominal rounded offset of copper pads.
Use together with a refilled DRC for zone and silk checks. No fabrication output.
"""
import math
from itertools import combinations
from pathlib import Path
import sys
from typing import NamedTuple
import pcbnew as p


def xy(point):
    return point.x / 1e6, point.y / 1e6


class Shape(NamedTuple):
    x: float
    y: float
    hx: float
    hy: float
    radius: float
    net: str
    pad: str

    def gap(self, other):
        dx = abs(self.x - other.x) - self.hx - other.hx
        dy = abs(self.y - other.y) - self.hy - other.hy
        return (math.hypot(max(0, dx), max(0, dy)) + min(max(dx, dy), 0)
                - self.radius - other.radius)

    def gap_to_track(self, start, end, radius):
        x, y = start[0] - self.x, start[1] - self.y
        dx, dy = end[0] - start[0], end[1] - start[1]
        # Orthogonal projection onto the four corners, edge crossings, endpoints.
        candidates = [0, 1]
        for sx in (-self.hx, self.hx):
            if dx:
                candidates.append((sx - x) / dx)
            for sy in (-self.hy, self.hy):
                if dy:
                    candidates.append((sy - y) / dy)
                if dx or dy:
                    candidates.append(((sx-x)*dx + (sy-y)*dy) / (dx*dx + dy*dy))
        dist = min(math.hypot(max(0, abs(x+t*dx) - self.hx), max(0, abs(y+t*dy) - self.hy))
                   for t in candidates if 0 <= t <= 1)
        return dist - self.radius - radius


def aperture(footprint, pad, mask_layer, copper_layer):
    shape = pad.GetShape()
    w, h = xy(pad.GetSize())
    angle = pad.GetOrientationDegrees()
    if angle % 90:
        raise ValueError(f"{footprint}: pad not aligned to axes")
    if angle % 180:
        w, h = h, w
    radius = {
        p.PAD_SHAPE_CIRCLE: min(w, h) / 2,
        p.PAD_SHAPE_RECT: 0.0,
        p.PAD_SHAPE_ROUNDRECT: pad.GetRoundRectCornerRadius(copper_layer) / 1e6,
    }[shape]
    expansion = pad.GetSolderMaskExpansion(mask_layer) / 1e6
    if expansion < 0:
        raise ValueError("Negative expansion not supported")
    return Shape(*xy(pad.GetPosition()), w/2-radius, h/2-radius, radius+expansion,
                 pad.GetNetname(), footprint + "." + (pad.GetNumber() or "NPTH"))


def check(board, mask, copper):
    pads = [aperture(f.GetReference(), a, mask, copper)
            for f in board.GetFootprints() for a in f.Pads() if a.IsOnLayer(mask)]
    holes, rings, traces = [], [], []
    for track in board.GetTracks():
        if isinstance(track, p.PCB_VIA):
            if not track.IsTented(mask):
                raise ValueError("This audit assumes all vias are tented.")
            position = xy(track.GetPosition())
            ring = Shape(*position, 0, 0, track.GetWidth(copper)/2e6,
                         track.GetNetname(), f"via {position}")
            rings.append(ring)
            holes.append(ring._replace(radius=track.GetDrillValue()/2e6))
        elif track.GetLayer() == copper:
            if track.GetClass() != "PCB_TRACK":
                raise ValueError("This audit assumes straight tracks.")
            traces.append((track.GetNetname(), xy(track.GetStart()), xy(track.GetEnd()), track.GetWidth()/2e6))
    print(board.GetLayerName(mask), "pad openings", len(pads), "tented vias", len(holes))
    # U201: exposed ground pad formed from main land and four touching extensions.
    ep = {f"U201.{i}" for i in range(11, 16)}
    separate, merged = [], []
    for a, b in combinations(pads, 2):
        gap = round(a.gap(b), 7)
        if gap <= 0 and {a.pad, b.pad} <= ep and a.net == b.net == "GND":
            merged.append((a.pad, b.pad))
        else:
            separate.append((gap, a.pad, b.pad))
    print("GND EP joins", merged)
    checks = [
        ("Separate pad openings", .10, separate),
        ("Via drills", .10, [(a.gap(b), a.pad, b.pad) for a in pads for b in holes]),
        ("Other net via copper", .09,
         [(a.gap(b), a.pad, b.pad) for a in pads for b in rings if a.net != b.net]),
        ("Other net traces", .09,
         [(a.gap_to_track(z, w, r), a.pad, net) for a in pads for net, z, w, r in traces
          if a.net != net and min(z[0], w[0])-a.hx-2 < a.x < max(z[0], w[0])+a.hx+2
          and min(z[1], w[1])-a.hy-2 < a.y < max(z[1], w[1])+a.hy+2]),
    ]
    failed = 0
    for name, threshold, rows in checks:
        if not rows:
            continue
        gap, a, b = min(rows)
        too_close = sorted((round(g, 7), x, y) for g, x, y in rows if g < threshold-1e-7)
        print(f"{name}: {gap:.6f}  {a} -> {b}  below {threshold:.2f} mm: {len(too_close)}")
        for row in too_close:
            print("  ", row)
        failed += len(too_close)
    return failed


if __name__ == "__main__":
    filename = Path(sys.argv[1] if len(sys.argv) > 1 else "CAN LED Dimmer.kicad_pcb")
    project = p.LoadBoard(str(filename.resolve(strict=True)))
    if project.GetDesignSettings().m_SolderMaskMinWidth:
        raise ValueError("This audit assumes no automatic solder-mask web removal.")
    n = check(project, p.F_Mask, p.F_Cu) + check(project, p.B_Mask, p.B_Cu)
    sys.exit(1 if n else 0)
