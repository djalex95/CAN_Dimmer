import pcbnew as p,json,collections
from pathlib import Path
from PIL import Image,ImageDraw
b=p.LoadBoard('CAN LED Dimmer.kicad_pcb')
contained=[]
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):continue
 for f in b.GetFootprints():
  for pad in f.Pads():
   if pad.GetNetCode()==t.GetNetCode() and pad.IsOnLayer(t.GetLayer()) and pad.HitTest(t.GetStart()) and pad.HitTest(t.GetEnd()):contained.append([t.m_Uuid.AsString(),f.GetReference(),pad.GetNumber(),round(t.GetLength()/1e6,5)])
print('IN_PAD',contained)
y=next(f for f in b.GetFootprints() if f.GetReference()=='Y1');bb=y.GetBoundingBox(False,False)
print('Y1_BOX',bb.GetX()/1e6,bb.GetY()/1e6,bb.GetWidth()/1e6,bb.GetHeight()/1e6)
print('Y1_TRACKS',[(t.GetNetname(),b.GetLayerName(t.GetLayer()),t.m_Uuid.AsString()) for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and bb.Intersects(t.GetBoundingBox())])
for layer in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:
 im=Image.new('RGB',(1800,1450),'white');d=ImageDraw.Draw(im);scale=17
 def pos(v):return ((v.x/1e6-97)*scale,(v.y/1e6-50)*scale)
 for z in b.Zones():
  if z.GetIsRuleArea() or not z.IsOnLayer(layer):continue
  poly=z.GetFilledPolysList(layer)
  for k in range(poly.OutlineCount()):
   pts=[pos(poly.Outline(k).CPoint(i)) for i in range(poly.Outline(k).PointCount())]
   if len(pts)>2:d.polygon(pts,fill='#dce6dc' if z.GetNetname()=='GND' else '#d3c4a5')
 for t in b.GetTracks():
  if not t.IsOnLayer(layer):continue
  if isinstance(t,p.PCB_VIA):
   x,y=pos(t.GetPosition());d.ellipse((x-2,y-2,x+2,y+2),fill='#777777')
  else:d.line([pos(t.GetStart()),pos(t.GetEnd())],fill='#b02020',width=max(1,int(t.GetWidth()/1e6*scale)))
 for f in b.GetFootprints():
  for pad in f.Pads():
   if pad.IsOnLayer(layer):
    x,y=pos(pad.GetPosition());d.ellipse((x-3,y-3,x+3,y+3),fill='#111111')
  d.text(pos(f.GetPosition()),f.GetReference(),fill='blue')
 im.save('review_2026-12-02/'+b.GetLayerName(layer)+'.png')
Path('review_2026-12-02/pad_contained_segments.json').write_text(json.dumps(contained,indent=2))
