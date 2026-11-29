#!/usr/bin/env python3
from pathlib import Path
import json,math
from PIL import Image

def feat(p):
 im=Image.open(p).convert('RGB').resize((32,32)); px=list(im.getdata()); return [sum(c[i] for c in px)/len(px) for i in range(3)]
def dist(a,b): return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))
base=Path(__file__).resolve().parent; imgs=sorted((base/'../results/ingestion/previews').resolve().glob('*.png')); query=imgs[0]; q=feat(query); ranked=sorted([(dist(q,feat(p)),p.name) for p in imgs])[:5]
out={'status':'executed','mode':'image_descriptor_baseline','query_image':query.name,'results':[{'distance':round(d,3),'image':n} for d,n in ranked],'note':'Baseline visuel par histogramme moyen; ce n’est pas un encodeur texte-image sémantique.'}
(base/'../results/image_search.json').resolve().write_text(json.dumps(out,ensure_ascii=False,indent=2)); print(json.dumps(out,ensure_ascii=False,indent=2))
