#!/usr/bin/env python3
"""Benchmark reproductible. Mesure extraction native PyMuPDF; documente les dépendances OCR/encodeur."""
import json,time,sys
from pathlib import Path
try: import pymupdf
except ImportError: pymupdf=None

def main():
 base=Path(__file__).resolve().parent; summary=json.loads((base/'../results/ingestion/summary.json').resolve().read_text())
 result={'corpus_documents':summary['documents'],'corpus_pages':summary['pages'],'benchmarks':[]}
 if pymupdf:
  t=time.perf_counter(); n=0
  for p in (base/'../../corpus/documents').resolve().rglob('*.pdf'):
   d=pymupdf.open(p); n+=sum(len(pg.get_text('text')) for pg in d); d.close()
  result['benchmarks'].append({'component':'PyMuPDF text extraction','status':'executed','elapsed_seconds':round(time.perf_counter()-t,3),'characters':n})
 else: result['benchmarks'].append({'component':'PyMuPDF text extraction','status':'unavailable'})
 result['benchmarks'] += [
  {'component':'OCR Tesseract','status':'executed','pages':25,'result_file':'results/ocr_benchmark.json','next_step':'compare CER against manually transcribed pages'},
  {'component':'text-image encoder','status':'not_executed','reason':'no encoder checkpoint installed in delivery environment','next_step':'benchmark CLIP/SigLIP or equivalent on an annotated image-text set'}]
 (base/'../results/benchmark.json').resolve().write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
