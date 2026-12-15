"""KiCad 10, Rev 0.6. Run after saving the refilled PCB, with KiCad Python.
Usage from the project directory: python path/to/output_review.py
Checks connectivity, channel symmetry and filled copper at critical points.
"""
from pathlib import Path
import sys
import pcbnew as pcb


def points(pad):
    box = pad.GetBoundingBox()
    for x in (box.GetLeft(), box.GetRight()):
        for y in (box.GetTop(), box.GetBottom()):
            yield pcb.VECTOR2I(x, y)


def xy(item):
    pos = item.GetPosition()
    return pos.x, pos.y


def uid(item):
    return item.m_Uuid.AsString()


def check_channel(board, layer_zones, vias, number):
    def part(suffix):
        ref = suffix[0] + str(3 + number) + suffix[1:]
        return board.FindFootprintByReference(ref)

    def filled(net, layer, point):
        return any(zone.HitTestFilledArea(layer, point) for zone in layer_zones[net, layer])

    group = next(g for g in board.Groups() if g.GetName().startswith(f"Kanal {number} -"))
    members = {uid(item) for item in group.GetItems()}
    ground = [v for v in vias if uid(v) in members and v.GetNetname() == "GND"]
    assert all(filled("GND", pcb.In1_Cu, v.GetPosition()) for v in ground)
    net = f"/LED Outputs/LED_OUT_{number}"
    links = [v for v in vias if v.GetNetname() == net]
    assert len(links) == 6 and all(v.GetDrillValue() == 400000 for v in links)
    drain = next(p for p in part("Q03").Pads() if p.GetNumber() == "3")
    contacts = [p for p in part("J01").Pads() if p.GetNetname() == net]
    assert drain.GetNetname() == net and len(contacts) == 2
    for layer in (pcb.F_Cu, pcb.B_Cu):
        zone, = layer_zones[net, layer]
        assert zone.GetFilledPolysList(layer).OutlineCount() == 1
        assert all(filled(net, layer, p) for p in points(drain))
        assert all(filled(net, layer, t.GetPosition()) for t in links)
        # Connector holes lie in thermal clearances. Check each spoke, then
        # check the actual electrical connection to both pins below.
        for terminal in contacts:
            assert terminal.GetLocalZoneConnection() == pcb.ZONE_CONNECTION_THERMAL
            for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                for dist in (1.025, 1.15, 1.285, 1.36):
                    offset = pcb.VECTOR2I(dx * pcb.FromMM(dist), dy * pcb.FromMM(dist))
                    assert filled(net, layer, terminal.GetPosition() + offset)
    connected = {uid(t) for t in board.GetConnectivity().GetConnectedItems(drain)}
    assert all(uid(t) in connected for t in contacts + links)

    # All four diodes have the same orientation and local return path.
    diode = part("D04")
    y = 70550000 + (number - 1) * 15000000
    assert uid(diode) in members and diode.GetValue() == "STPS5L60U"
    assert xy(diode) == (118800000, y) and diode.GetLayer() == pcb.F_Cu
    assert abs(diode.GetOrientationDegrees()) == 180
    pads = {p.GetNumber(): p for p in diode.Pads()}
    for pin, name, x in (("1", net, 120910000), ("2", "GND", 116690000)):
        pad = pads[pin]
        assert pad.GetNetname() == name and xy(pad) == (x, y)
        assert all(filled(name, pcb.F_Cu, point) for point in points(pad))
    for dy in (-680000, 680000):
        via = next(v for v in ground if xy(v) == (118080000, y + dy))
        assert via.GetDrillValue() == 300000 and via.GetWidth(pcb.F_Cu) == 600000
        assert filled("GND", pcb.F_Cu, via.GetPosition())

    latch = f"INA_LATCH_{number}"
    pad = next(p for p in board.GetPads() if p.GetNetname() == latch)
    terminals = [t for t in board.GetConnectivity().GetConnectedItems(pad) if t.GetClass() == "PAD"]
    assert len(terminals) == 3
    print(net, diode.GetReference(), "polarity, pads, both pours, 6 vias, GND and latch OK")
    return len(ground)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled.")
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "CAN LED Dimmer.kicad_pcb")
    board = pcb.LoadBoard(str(path.resolve(strict=True)))
    board.BuildConnectivity()
    assert board.GetConnectivity().GetUnconnectedCount(False) == 0
    zones = {}
    for zone in board.Zones():
        if zone.GetNetname():
            zones.setdefault((zone.GetNetname(), zone.GetLayer()), []).append(zone)
    plane, = zones["GND", pcb.In1_Cu]
    assert plane.GetFilledPolysList(pcb.In1_Cu).OutlineCount() == 1
    vias = [item for item in board.GetTracks() if item.GetClass() == "PCB_VIA"]
    count = sum(check_channel(board, zones, vias, i) for i in range(1, 5))
    assert count == 42
    print(count, "channel GND vias on a continuous In1.Cu plane")


if __name__ == "__main__":
    main()
