import pcbnew as p,json,xml.etree.ElementTree as E,collections
from pathlib import Path
b=p.LoadBoard('CAN LED Dimmer.kicad_pcb');g=json.loads(Path('review_2026-12-02/geometry.json').read_text());r=E.parse('review_2026-12-02/netlist.xml').getroot()
sch={};pcb={}
for n in r.findall('./nets/net'):
 members=frozenset((q.get('ref'),q.get('pin')) for q in n.findall('node') if not q.get('ref').startswith('#'))
 for k in members:sch[k]=members
for n in set(q['net'] for q in g['pads'] if q['net']):
 members=frozenset((q['ref'],q['pin']) for q in g['pads'] if q['net']==n and q['pin'])
 for k in members:pcb[k]=members
mismatch=[(k,sorted(v),sorted(pcb.get(k,[]))) for k,v in sch.items() if len(v)>1 and pcb.get(k)!=v]
print('NET_MISMATCH',mismatch)
for v in g['vias']:
 if v['net']=='+3V3':
  pt=p.VECTOR2I(round(v['a'][0]*1e6),round(v['a'][1]*1e6));print('3V3_VIA_ZONE',v['a'],[z.GetFilledPolysList(p.In2_Cu).Contains(pt) for z in b.Zones() if z.GetNetname()=='+3V3' and z.IsOnLayer(p.In2_Cu)])
print('PAD SEGMENTS',len(json.load(open('review_2026-12-02/pad_contained_segments.json'))))
print('IN1 TRACKS',len([t for t in g['tracks'] if t['layer']=='In1.Cu']))
# pointwise centerline coverage only, not whole copper envelope
inside=[]
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 for z in b.Zones():
  if z.GetIsRuleArea() or z.GetNetCode()!=t.GetNetCode() or not z.IsOnLayer(t.GetLayer()):continue
  a=t.GetStart();c=t.GetEnd();poly=z.GetFilledPolysList(t.GetLayer())
  if all(poly.Contains(p.VECTOR2I(round(a.x+(c.x-a.x)*k/20),round(a.y+(c.y-a.y)*k/20))) for k in range(21)):
   inside.append((t.m_Uuid.AsString(),t.GetNetname(),b.GetLayerName(t.GetLayer()),round(t.GetLength()/1e6,3)));break
print('ZONE_CANDIDATES',len(inside),inside[:30]);Path('review_2026-12-02/zone_candidates.json').write_text(json.dumps(inside,indent=2))
