import pcbnew as p,json,shutil
from pathlib import Path
b=p.LoadBoard('CAN LED Dimmer.kicad_pcb')
ids={'2884e152-7be7-424c-8850-227bce7995b2','e7ad8e73-1374-4fc0-8704-4f618a2df54d','22204004-7f9d-45aa-9210-8acabca1350f','d82ff9d5-7f1f-4fcb-9a1c-c73b6a98f459','f7accde9-084b-4c9c-8109-08de2083b764','16286aee-4bd1-4037-ac78-407b233f5a7d','afed72f8-c917-4576-9a50-21fe8774e5ec','b0c46d50-7beb-4b58-bfbd-b21ddfe3132f'}
for t in list(b.GetTracks()):
 if t.m_Uuid.AsString() in ids:b.Remove(t)
p.SaveBoard('review_2026-12-02/without_redundant.kicad_pcb',b)
for ext in ['.kicad_pro','.kicad_dru']:shutil.copyfile('CAN LED Dimmer'+ext,'review_2026-12-02/without_redundant'+ext)
Path('review_2026-12-02/test_removed_uuids.json').write_text(json.dumps(sorted(ids),indent=2))
