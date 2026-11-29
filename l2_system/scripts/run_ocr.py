#!/usr/bin/env python3
import json,subprocess,tempfile,time
from pathlib import Path
try: import pymupdf
except ImportError: import fitz as pymupdf
base=Path(__file__).resolve().parent; corpus=(base/'../../corpus/documents').resolve(); out=(base/'../results/ocr').resolve(); out.mkdir(exist_ok=True)
rows=[]; total_chars=0; t0=time.perf_counter()
for pdf in sorted(corpus.rglob('*.pdf')):
 d=pymupdf.open(pdf)
 for i,p in enumerate(d):
  native=p.get_text('text').strip()
  if native: continue
  pix=p.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5),alpha=False)
  with tempfile.NamedTemporaryFile(suffix='.png',delete=False) as f: img=f.name
  pix.save(img)
  txt=out/f'{pdf.stem}_p{i+1}.txt'
  subprocess.run(['tesseract',img,str(txt.with_suffix('')),'-l','eng'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=False)
  text=txt.read_text(errors='ignore') if txt.exists() else ''
  total_chars+=len(text)
  rows.append({'document':pdf.name,'page':i+1,'native_chars':0,'ocr_chars':len(text),'status':'executed'})
  Path(img).unlink(missing_ok=True)
 d.close()
result={'status':'executed','engine':'Tesseract','pages':len(rows),'ocr_characters':total_chars,'elapsed_seconds':round(time.perf_counter()-t0,3),'pages_detail':rows}
(base/'../results/ocr_benchmark.json').resolve().write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps({k:v for k,v in result.items() if k!='pages_detail'},ensure_ascii=False,indent=2))
