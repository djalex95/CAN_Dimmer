import json,collections,xml.etree.ElementTree as E,hashlib
from pathlib import Path
g=json.loads(Path('review_2026-12-02/geometry.json').read_text());d=json.loads(Path('review_2026-12-02/drc.json').read_text())
print('DRC',collections.Counter(x['type'] for x in d['violations']))
print('HASH',[(Path(x['Path']).name,hashlib.sha256(Path(x['Path']).read_bytes()).hexdigest().upper()==x['Hash']) for x in json.loads(Path('review_2026-12-02/source_hashes.json').read_text(encoding='utf-8-sig'))])
for n in ['/LED Outputs/IS_A','+3V3','+5V','V_MCU']:
 print('NET',n);print('VIAS',[x for x in g['vias'] if x['net']==n]);print('TRACKS',[x for x in g['tracks'] if x['net']==n])
r=E.parse('review_2026-12-02/netlist.xml').getroot()
for c in r.findall('./components/comp'):
 if c.attrib['ref'] in ['C5','C7','C8','F1','F2','Q3']:print(E.tostring(c,encoding='unicode'))
