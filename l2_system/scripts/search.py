#!/usr/bin/env python3
"""Recherche L2 reproductible. Mode local lexical par défaut; mode Qdrant activable si serveur disponible."""
from __future__ import annotations
import argparse, json, math, re
from pathlib import Path

def toks(s): return set(re.findall(r'[a-zA-ZÀ-ÿ0-9_]+', s.lower()))
def score(q, text):
    a=toks(q); b=toks(text)
    return len(a&b)/(math.sqrt(len(a)*len(b)) or 1)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('query'); ap.add_argument('--group',default='responsables'); ap.add_argument('--family'); ap.add_argument('--topk',type=int,default=5); ap.add_argument('--chunks',default='../results/ingestion/chunks.jsonl'); ap.add_argument('--out',default='../results/search_last.json'); args=ap.parse_args()
    p=(Path(__file__).resolve().parent/args.chunks).resolve(); rows=[]
    for line in p.read_text().splitlines():
        r=json.loads(line)
        if args.group not in r['access_groups']: continue
        if args.family and r['family']!=args.family: continue
        s=score(args.query,r.get('text',''))
        if s>0: rows.append((s,r))
    rows.sort(key=lambda x:x[0],reverse=True)
    out=[{'score':round(s,6),**r} for s,r in rows[:args.topk]]
    result={'query':args.query,'group':args.group,'family':args.family,'mode':'local_lexical','results':out}
    target=(Path(__file__).resolve().parent/args.out).resolve(); target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
