import pcbnew as p,json,math,collections,xml.etree.ElementTree as ET
from pathlib import Path
b=p.LoadBoard('CAN LED Dimmer.kicad_pcb')
def xy(v):return [round(v.x/1e6,6),round(v.y/1e6,6)]
def uid(t):return str(t.m_Uuid.AsString())
tracks=[];vias=[];pads=[];zones=[]
for t in b.GetTracks():
 d=dict(id=uid(t),net=t.GetNetname(),a=xy(t.GetStart()),b=xy(t.GetEnd()),layer=b.GetLayerName(t.GetLayer()),width=(t.GetWidth(p.F_Cu) if isinstance(t,p.PCB_VIA) else t.GetWidth())/1e6)
 (vias if isinstance(t,p.PCB_VIA) else tracks).append(d)
for f in b.GetFootprints():
 for q in f.Pads():pads.append(dict(ref=f.GetReference(),value=f.GetValue(),pin=q.GetNumber(),net=q.GetNetname(),pos=xy(q.GetPosition()),size=xy(q.GetSize()),layers=[b.GetLayerName(l) for l in q.GetLayerSet().Seq() if l in [0,2,4,6,31]],id=uid(q)))
for z in b.Zones():
 zones.append(dict(name=z.GetZoneName(),net=z.GetNetname(),layers=[b.GetLayerName(l) for l in z.GetLayerSet().Seq()],keepout=z.GetIsRuleArea(),thermal=z.GetThermalReliefSpokeWidth()/1e6,connection=z.GetPadConnection()))
odd=[]
for t in tracks:
 dx=abs(t['a'][0]-t['b'][0]);dy=abs(t['a'][1]-t['b'][1]);t['length']=round(math.hypot(dx,dy),6)
 if min(dx,dy,abs(dx-dy))>0.002:odd.append(t)
seen={};dupes=[]
for t in tracks:
 key=(t['net'],t['layer'],tuple(sorted([tuple(t['a']),tuple(t['b'])])))
 if key in seen:dupes.append([seen[key],t])
 seen[key]=t
result=dict(tracks=tracks,vias=vias,pads=pads,zones=zones,odd_angles=odd,duplicates=dupes)
Path('review_2026-12-02/geometry.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print('COUNTS',len(tracks),len(vias),'ODD',len(odd),'DUP',len(dupes))
print('ODD',json.dumps(odd))
print('ZONES',json.dumps(zones))
for ref in ['J6','J7','J8','J9','J10','Q1','Q2','Q3','Q4','Q6','Q11','Q7','Q8','U4','B1','C5','C6','C7','C8','C26','R17','R18']:
 print(ref,[(q['pin'],q['net'],q['pos'],q['value']) for q in pads if q['ref']==ref])
print('IS_A',[t for t in tracks if t['net'].endswith('/IS_A')])

