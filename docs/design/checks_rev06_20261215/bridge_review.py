"""KiCad 10 check of JP101 with and without a virtual 0.1 mm cut.
Use KiCad Python from the project directory on a saved, filled Rev 0.6 board.
The cut is applied only to an in-memory copy of the B.Cu polygons.
"""
from collections import defaultdict
from pathlib import Path
import sys
import pcbnew as pcb


def contours(board, layer):
    parts = pcb.SHAPE_POLY_SET()
    board.ConvertBrdLayerToPolygonalContours(layer, parts)
    parts.Simplify()
    return parts


def conductive_path(board, copper, start):
    # Each filled outline is a node. Join layers at plated holes only.
    edges = defaultdict(set)

    def nodes(pt):
        return {(layer, i) for layer, poly in copper.items()
                for i in range(poly.OutlineCount()) if poly.Contains(pt, i)}

    barrels = [p for p in board.GetPads() if p.GetAttribute() == pcb.PAD_ATTRIB_PTH]
    barrels.extend(t for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
    for item in barrels:
        touches = nodes(item.GetPosition())
        for part in touches:
            edges[part].update(touches)

    seen = set()
    todo = list(nodes(start.GetPosition()))
    while todo:
        part = todo.pop()
        if part not in seen:
            seen.add(part)
            todo.extend(edges[part] - seen)

    def reaches(pad):
        return any(node in seen and pad.IsOnLayer(node[0]) for node in nodes(pad.GetPosition()))
    return reaches


def check(board):
    def pad(ref, number):
        fp = board.FindFootprintByReference(ref)
        return next(t for t in fp.Pads() if t.GetNumber() == str(number))

    a, b = pad("J102", 3), pad("J103", 3)
    p1, p2 = pad("JP101", 1), pad("JP101", 2)
    assert a.GetNetname() == b.GetNetname() == p1.GetNetname() == "/MCU - Bluetooth - CAN/VE_CAN_GND"
    assert p2.GetNetname() == "GND"
    assert board.FindFootprintByReference("JP101").IsNetTie()
    assert p1.IsOnLayer(pcb.B_Cu) and p2.IsOnLayer(pcb.B_Cu)
    assert p1.GetPosition().y == p2.GetPosition().y
    assert p1.GetPosition().x - p2.GetPosition().x == pcb.FromMM(1.5)
    origin = board.FindFootprintByReference("JP101").GetPosition()

    def point(dx, dy):
        return origin + pcb.VECTOR2I(pcb.FromMM(dx), pcb.FromMM(dy))

    layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu)
    copper = {layer: contours(board, layer) for layer in layers}
    bottom = copper[pcb.B_Cu]
    mask, paste = (contours(board, l) for l in (pcb.B_Mask, pcb.B_Paste))
    for ix in range(-24, 25):
        for iy in (-84, -76, -74, -16, -14, 0, 14, 16, 74, 76, 84):
            pos = point(ix / 100, iy / 100)
            assert bottom.Contains(pos) == (abs(iy) < 15), (ix, iy)
            assert mask.Contains(pos) == (abs(iy) < 75)
            assert not paste.Contains(pos)
    assert not any(t.IsOnLayer(pcb.B_Paste) for t in (p1, p2))
    before = conductive_path(board, copper, a)
    assert all(before(t) for t in (b, p1, p2, pad("J201", 3)))
    print("JP101 closed: both RJ45 pin 3 contacts connected to board GND")
    cut = pcb.SHAPE_POLY_SET()
    cut.NewOutline()
    for x, y in ((-.05, -.32), (.05, -.32), (.05, .32), (-.05, .32)):
        cut.Append(point(x, y))
    bottom.BooleanSubtract(cut)
    assert not bottom.Contains(origin)
    after = conductive_path(board, copper, a)
    assert after(b) and after(p1) and not after(p2)
    assert not any(after(t) for t in board.GetPads() if t.GetNetname() == "GND")
    print("JP101 cut: J102.3, J103.3 and JP101.1 remain together, no copper path to board GND")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled.")
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "CAN LED Dimmer.kicad_pcb")
    check(pcb.LoadBoard(str(path.resolve(strict=True))))
