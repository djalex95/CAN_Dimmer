"""Sweep output and freewheel inductance in the D404 approximation."""
from pathlib import Path
from channel import run_directory, simulate


def sweep():
    base = Path(__file__).resolve().parent
    print("Vs_V;Rload_ohm;Lcable_uH;L404_nH;short;Ipeak_A;Idiode_peak_A;Vds_min_V;"
          "Vgs_min_V;Vgs_max_V;Vin_max_V;Ifet_below500mA_us;Iload_below500mA_us")
    with run_directory():
        for v in (12, 14.4):
            for lc in (0.2, 1, 2, 5):
                for lp in (5, 20):
                    for fault in (False, True):
                        d = simulate(base, v, v/5, lc, fault, diode="D404", lp=lp, fault_reset_us=250)

                        def delay(tm):
                            return f"{tm*1e6-30:.3f}" if fault and tm else "-"

                        print(f"{v};{v/5};{lc};{lp};{int(fault)};{max(d.i):.3f};{max(d.diode):.3f};"
                              f"{min(d.ds):.3f};{min(d.gs):.3f};{max(d.gs):.3f};{max(d.vi):.3f};"
                              f"{delay(d.tfet)};{delay(d.tload)}", flush=True)


if __name__ == "__main__":
    sweep()
