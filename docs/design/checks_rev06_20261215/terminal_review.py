"""KiCad 10, CAN LED Dimmer Rev 0.6. Verify filled connector thermals.

Run with KiCad Python from the project directory after refilling the PCB.
Pass a board path to check a different copy. This is a geometry check only.
"""
import math
from pathlib import Path
import sys
import pcbnew as pcb


def check(board):
    layers = (pcb.F_Cu, pcb.In1_Cu, pcb.In2_Cu, pcb.B_Cu)
    zones = {(z.GetNetname(), z.GetLayer()): z for z in board.Zones() if z.GetNetname()}
    total = 0
    for ref in ("J201", "J401", "J501", "J601", "J701"):
        pads = list(board.FindFootprintByReference(ref).Pads())
        assert len(pads) == (8 if ref == "J201" else 4), ref
        for pad in pads:
            label = f"{ref}.{pad.GetNumber()}"
            n = int(pad.GetNumber())
            ground = n in ((3, 4, 5, 6) if ref == "J201" else (3, 4))
            assert (pad.GetNetname() == "GND") == ground, label
            width = 1.0 if ref == "J201" and not ground else 0.8
            theta = 45 if ref == "J201" and ground else 0
            assert pad.GetLocalZoneConnection() == pcb.ZONE_CONNECTION_THERMAL, label
            assert pad.GetLocalThermalSpokeWidthOverride() == pcb.FromMM(width), label
            assert pad.GetLocalThermalGapOverride() == pcb.FromMM(0.35), label
            assert pad.GetThermalSpokeAngleDegrees() == theta, label
            for layer in layers:
                if not ground and layer in (pcb.In1_Cu, pcb.In2_Cu):
                    continue
                zone = zones[pad.GetNetname(), layer]
                for i in range(4):
                    angle = math.radians(theta + i * 90)
                    context = (label, board.GetLayerName(layer), i)
                    assert check_spoke(pad, zone, angle, width), context
                    total += 1
        print(ref, "OK")
    assert total == 288, total
    print(total, "spokes present in the filled board")


def check_spoke(pad, zone, angle, width):
    def copper(rad, distance, offset=0):
        dx, dy = math.cos(rad), math.sin(rad)
        v = pcb.VECTOR2I(round((dx * distance - dy * offset) * 1e6),
                         round((dy * distance + dx * offset) * 1e6))
        return zone.HitTestFilledArea(zone.GetLayer(), pad.GetPosition() + v)

    # Look midway between adjacent spokes, outside the 1.95 mm pad.
    radius = 1.15 * math.sqrt(2) if pad.GetShape() == pcb.PAD_SHAPE_RECT else 1.15
    if copper(angle + math.pi / 4, radius):
        return False
    # Probe 10 um inside each edge, and along the centerline.
    half = width / 2 - 0.01
    return all(copper(angle, d, offset) for d in (1.025, 1.15, 1.285, 1.36)
               for offset in (-half, 0, half))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled.")
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "CAN LED Dimmer.kicad_pcb")
    check(pcb.LoadBoard(str(path.resolve(strict=True))))
