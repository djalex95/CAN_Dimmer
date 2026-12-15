"""Reproduce the 49 Rev. 0.6 comparison cases of a11014d, independent of D404."""
from pathlib import Path
import sys

from channel import run_directory, simulate


def evaluate(v, r, lc, fault, ext=False, trip=6, ns=5, clamp=False, ls=.2, lp=5):
    d = simulate(base, v, r, lc, fault, ext=ext, trip=trip, ns=ns,
                 diode='generic' if clamp else None, ls=ls, lp=lp)

    def delay(tm):
        return f'{tm*1e6-30:.3f}' if fault and tm else '-'

    print(f'{v};{r};{ls};{lc};{int(fault)};{int(ext)};{lp if clamp else 0};{trip};{ns};'
          f'{d.i29:.3f};{max(d.i):.3f};{max(d.fet):.3f};{max(d.diode):.3f};'
          f'{min(d.ds):.3f};{min(d.out):.3f};{min(d.gs):.3f};{max(d.gs):.3f};'
          f'{min(d.vi):.3f};{max(d.vi):.3f};{max(d.src):.3f};'
          f'{max(map(abs,d.drv))*1000/68:.1f};{d.alert48:.3f};{d.g48:.3f};'
          f'{delay(d.ta)};{delay(d.tfet)};{delay(d.tload)};{d.after:.3f}',flush=True)


if __name__ == '__main__':
    base = Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent).resolve()
    print('Vs_V;Rload_ohm;Lin_uH;Lcable_uH;short;ext47u;freewheel_nH;trip_A;maxstep_ns;I29us_A;Imax_A;'
          'Ifet_max_A;Idiode_max_A;Vds_min_V;Vout_min_V;Vgs_min_V;Vgs_max_V;Vin_min_V;Vin_max_V;Vsource_max_V;'
          'Igate_abs_mA;Alert48us_V;Gate401_48us_V;Alert_delay_us;Ifet_below500mA_us;Iload_below500mA_us;Alert_after_reset_V')
    with run_directory():
        for v in (12,14.4):
            evaluate(v,v/2,1,False)
            for clamp in (False,True):
                for lc in (1,2,5):
                    evaluate(v,v/5,lc,False,clamp=clamp)
                for lc in (0.2,1,5):
                    evaluate(v,v/2,lc,True,clamp=clamp)
                evaluate(v,v/5,1,True,clamp=clamp)
                evaluate(v,v/2,1,True,clamp=clamp,ls=1)
                evaluate(v,v/2,1,True,clamp=clamp,ext=True)
                evaluate(v,v/2,1,True,clamp=clamp,ns=2)
                evaluate(v,v/5,5,False,clamp=clamp,ns=2)
            evaluate(v,v/2,1,True,clamp=True,lp=20)
        evaluate(14.4,2.4,1,False)
