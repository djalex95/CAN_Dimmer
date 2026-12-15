"""KiCad 10 ngspice support for one Rev. 0.6 output.

No hardware control. Model selection applies to the in-memory netlist only.
"""
import ctypes
import math
import os
from pathlib import Path
import re
import sys
import tempfile

from contextlib import contextmanager
from types import SimpleNamespace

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


@contextmanager
def run_directory():
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(dir=cwd) as work:
        os.chdir(work)
        try:
            yield
        finally:
            os.chdir(cwd)


def simulate(base, v, r, lc, fault, *, ext=False, trip=6, ns=5,
             diode='D404', ls=.2, lp=5, fault_reset_us=125):
    """Call inside run_directory. Units V, ohm, µH, A, ns, µH, nH."""
    source = (base / 'kanal1.cir').read_text(encoding='utf8')
    models = (base / 'models.lib').read_text(encoding='utf8')
    s = replace(source, '.include models.lib', models)
    if ext:
        s = replace(s, 'C401 vin 0 100n', 'Cbulk vin cb 47u\nRcb cb 0 30m\nC401 vin 0 100n')
    s = replace(s, 'Lsrc vs2 vin 200n', f'Lsrc vs2 vin {ls}u')
    s = replace(s, 'Lcab out out2 2u', f'Lcab out out2 {lc}u')
    # Preserve the original anonymous junction for the a11014d A/B comparison.
    branch = 'L404 0 an 5n\nD404 an out STPS5L60U_APPROX'
    if diode == 'generic':
        s = replace(s, branch, f'Lfree 0 an {lp}n\nDfree an out Dtest\n'
                    '.model Dtest D(Is=4n N=1.1 Rs=0.03 Cjo=200p)')
    elif diode == 'D404':
        s = replace(s, 'L404 0 an 5n', f'L404 0 an {lp}n')
    elif diode is None:
        s = replace(s, branch, '')
    else:
        raise ValueError(f'Unknown freewheel model {diode!r}')
    dac = (trip*0.2 * (1/2550+1/2430) - 320e-6)*2550
    s = replace(s, 'Vdac dac 0 1.643259259', f'Vdac dac 0 {dac:.9f}')
    trst = fault_reset_us if fault and diode else 60
    tend = trst + 10
    s = re.sub(r'^\.param .*$',f'.param VSUP={v} RLOAD={r} TSH={"30u" if fault else "1"} TON=40u TD=10u TRST={trst}u TPWM2=1',s,flags=re.M)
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
    idiode = [a-b for a,b in zip(i,fet)]

    return SimpleNamespace(t=t, i=i, ds=ds, gs=gs, vi=vi, src=src, alert=alert,
                           lim=lim, g401=g401, drv=drv, fet=fet, out=out, diode=idiode,
                           ta=ta, tfet=below(fet), tload=below(i), trst=trst,
                           i29=val(i,29), alert48=val(alert,48), g48=val(g401,48),
                           after=val(alert,trst+7))
