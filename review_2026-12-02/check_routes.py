import json,collections,math
from pathlib import Path
g=json.loads(Path('review_2026-12-02/geometry.json').read_text());e=collections.defaultdict(list)
for t in g['tracks']:
 for pt in [t['a'],t['b']]:e[(t['net'],t['layer'],tuple(pt))].append(t)
steps=[]
for (net,layer,pt),ts in e.items():
 if len(ts)==2 and ts[0]['width']!=ts[1]['width'] and not any(v['net']==net and math.dist(v['a'],pt)<0.002 for v in g['vias']):steps.append(dict(net=net,layer=layer,pos=pt,widths=[t['width'] for t in ts],ids=[t['id'] for t in ts]))
Path('review_2026-12-02/routing_checks.json').write_text(json.dumps(dict(width_steps=steps),indent=2))
print('Width-transition candidates:',len(steps))
