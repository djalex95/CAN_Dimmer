"""Independent 12 V checks using the KiCad 10 ngspice DLL and existing channel model.

Run from beside kanal1.cir or pass its directory as argument. No project file is changed.
"""
import ctypes
import math
import os
from pathlib import Path
import re
import sys
import tempfile

base = Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).parent).resolve()
source = (base / 'kanal1.cir').read_text(encoding='utf8')
models = (base / 'models.lib').read_text(encoding='utf8')
bin_dir = Path(sys.executable).parent
if os.name != 'nt' or not (bin_dir / 'ngspice.dll').is_file():
    raise SystemExit('Mit KiCad-Python unter Windows starten. ngspice.dll muss neben python.exe liegen.')
dll_dir = os.add_dll_directory(str(bin_dir))
ng = ctypes.CDLL(str(bin_dir / 'ngspice.dll'))
P = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_void_p)
E = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_int, ctypes.c_bool, ctypes.c_bool, ctypes.c_int, ctypes.c_void_p)
logs = []
cb = P(lambda s,i,u: logs.append(s.decode(errors='replace')) or 0)
ex = E(lambda *a: 0)
ng.ngSpice_Init(cb,cb,ex,None,None,None,None)

def cmd(s):
    if ng.ngSpice_Command(s.encode()):
        raise RuntimeError(s + '\n' + '\n'.join(logs[-10:]))

def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Check original circuit: {old}')
    return text.replace(old, new)

def evaluate(v, r, lc, fault, ext=False, trip=6, ns=5, clamp=False, ls=.2, lp=5):
    # Positive bus only. Piecewise linear D204 surrogate, Rsrc represents total input path.
    s = replace(source,'.include models.lib',models)
    if not ext:
        s = replace(s,'Cbulk vin cb 47u\nRcb cb 0 30m','')
    s = replace(s,'Lsrc vs2 vin 200n',f'Lsrc vs2 vin {ls}u')
    s = replace(s,'MQ403 out g src IPD50P04','MQ403 drain g src IPD50P04\nVsense drain out 0')
    if clamp:
        # Optional comparison only. Illustrative junction, not a component selection.
        s = replace(s,'Rload out2 0 {RLOAD}',f'''Rload out2 0 {{RLOAD}}
Lfree 0 an {lp}n
Dfree an out Dtest
.model Dtest D(Is=4n N=1.1 Rs=0.03 Cjo=200p)''')
    s = replace(s,'C401 vin 0 100n','''C401 vin 0 100n
Btv vin 0 I=max(0,(V(vin)-31.5)/0.69)
D206 vin vmcu Dsch
.model Dsch D(Is=1e-6 N=1.1 Rs=0.1)
C201 vmcu 0 100n
C202 vmcu 0 4.7u
Rmc vmcu 0 470
R410 pwm ind 1k
D403 ind 0 Dgreen
.model Dgreen D(Is=1e-20 N=2 Rs=10)''')
    s = replace(s,'Lcab out out2 1u',f'Lcab out out2 {lc}u')
    # Bias established before the first PWM edge. Four 80 uA LIMIT current sources.
    dac = (trip*0.2 * (1/2550+1/2430) - 320e-6)*2550
    s = replace(s,'Vlim lim 0 {VLIM}',f'''Vdac dac 0 {dac:.9f}
R302 dac lim 2550
R303 lim 0 2430
Ilim 0 lim 320u
C301 lim 0 100n''')
    trst = 125 if fault and clamp else 60
    tend = trst + 10
    s = re.sub(r'^\.param .*$',f'.param VSUP={v} RLOAD={r} TSH={"30u" if fault else "1"} TON=40u TD=10u TRST={trst}u TPWM2=1',s,flags=re.M)
    s = replace(s,'Vrst ina_latch_1 0 PWL(0 3.3','Vrst ina_latch_1 0 PWL(0 3.3 2u 3.3 2.01u 0 4u 0 4.01u 3.3')
    s = replace(s,'\n.end\n',f'\n.options method=gear reltol=1e-4\n.tran {ns}n {tend}u 0 {ns}n\n.end\n')
    logs.clear()
    cmd('destroy all')
    for line in s.splitlines():
        if line.strip():
            cmd('circbyline '+line)
    cmd('run')
    cmd('set wr_singlescale')
    cmd('set wr_vecnames')
    cmd('wrdata vectors.txt lcab#branch v(out,src) v(g,src) v(vin) v(src) v(alert) v(lim) v(g401) v(g,e) vsense#branch v(out)')
    vec = Path('vectors.txt')
    if not vec.exists():
        raise ValueError(logs[-15:])
    raw = vec.read_text().splitlines()
    vec.unlink()
    rows = [list(map(float,row.split())) for row in raw[1:] if row.strip()]
    if not rows or rows[-1][0]<(tend-.001)*1e-6 or not all(math.isfinite(a) for row in rows for a in row):
        raise ValueError(logs[-15:])
    t,i,ds,gs,vi,src,alert,lim,g401,drv,fet,out = zip(*rows)
    def val(x,us):
        return x[next(k for k,time in enumerate(t) if time>=us*1e-6)]
    if abs(val(lim,25)-trip*.2) >= 1e-4 or val(alert,9) <= 3:
        raise RuntimeError(f'Unexpected startup bias: {val(lim,25)}, {val(alert,9)}')
    ta = next((tm for tm,a in zip(t,alert) if tm>9e-6 and a<1),None)
    if (fault and (ta is None or ta < 30e-6 or val(alert,48)>1)) or (not fault and ta):
        raise RuntimeError(f'Check trip timing for {v} V, R={r}, L={lc} uH, short={fault}')
    if val(alert,trst+7)<3 or abs(val(i,trst-1))>.5:
        raise RuntimeError('Check latch reset or residual cable current')
    def below(x):
        # Last excursion >= 500 mA after ALERT, including ringing.
        if not ta:
            return None
        last = max((k for k,tm in enumerate(t) if tm>=ta and abs(x[k])>=.5),default=-1)
        if last == len(t)-1:
            raise RuntimeError('Load current has not settled')
        return t[last+1] if last>=0 else ta
    diode = [a-b for a,b in zip(i,fet)]
    # First opening of the hardware fault path. No second PWM pulse.
    def delay(tm):
        return f'{tm*1e6-30:.3f}' if fault and tm else '-'
    print(f'{v};{r};{ls};{lc};{int(fault)};{int(ext)};{lp if clamp else 0};{trip};{ns};'
          f'{val(i,29):.3f};{max(i):.3f};{max(fet):.3f};{max(diode):.3f};{min(ds):.3f};{min(out):.3f};'
          f'{min(gs):.3f};{max(gs):.3f};{min(vi):.3f};{max(vi):.3f};{max(src):.3f};'
          f'{max(map(abs,drv))*1000/68:.1f};{val(alert,48):.3f};{val(g401,48):.3f};'
          f'{delay(ta)};{delay(below(fet))};{delay(below(i))};{val(alert,trst+7):.3f}',flush=True)

print('Vs_V;Rload_ohm;Lin_uH;Lcable_uH;short;ext47u;freewheel_nH;trip_A;maxstep_ns;I29us_A;Imax_A;'
      'Ifet_max_A;Idiode_max_A;Vds_min_V;Vout_min_V;Vgs_min_V;Vgs_max_V;Vin_min_V;Vin_max_V;Vsource_max_V;'
      'Igate_abs_mA;Alert48us_V;Gate401_48us_V;Alert_delay_us;Ifet_below500mA_us;Iload_below500mA_us;Alert_after_reset_V')
cwd = Path.cwd()
with tempfile.TemporaryDirectory(dir=cwd) as work:
    os.chdir(work)
    try:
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
    finally:
        os.chdir(cwd)
