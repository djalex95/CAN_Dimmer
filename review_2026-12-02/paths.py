import json,xml.etree.ElementTree as E,collections
from pathlib import Path
g=json.loads(Path('review_2026-12-02/geometry.json').read_text());r=E.parse('review_2026-12-02/netlist.xml').getroot()
for n in r.findall('./nets/net'):
 nodes=[(q.get('ref'),q.get('pin'),q.get('pinfunction')) for q in n.findall('node')]
 if any(q[0] in ['Q3','Q7','Q8'] for q in nodes):print(n.get('name'),nodes)
print('3V3 BACK',[t for t in g['tracks'] if t['net']=='+3V3' and t['layer']!='F.Cu'])
print('TEST',collections.Counter(x['type'] for x in json.load(open('review_2026-12-02/drc_without_orphan.json'))['violations']))
