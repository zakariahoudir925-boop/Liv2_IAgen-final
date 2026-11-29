#!/usr/bin/env python3
"""Évaluation L2: tests ACL et métriques Recall@5/MRR@10 sur annotations disponibles."""
from __future__ import annotations
import argparse,csv,json,re
from pathlib import Path

def toks(s): return set(re.findall(r'[a-zA-ZÀ-ÿ0-9_]+',s.lower()))
def sim(q,t):
 a=toks(q); b=toks(t); return len(a&b)/(len(a|b) or 1)
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--chunks',default='../results/ingestion/chunks.jsonl'); ap.add_argument('--questions',default='../questions/questions_20.csv'); ap.add_argument('--out',default='../results/evaluation.json'); args=ap.parse_args()
 base=Path(__file__).resolve().parent
 chunks=[json.loads(x) for x in (base/args.chunks).resolve().read_text().splitlines()]
 qs=list(csv.DictReader((base/args.questions).resolve().open()))
 tests=[]
 def allowed(group,r): return group in r['access_groups']
 tests.append({'id':'ACL-01','description':'techniciens_robots ne voit pas les documents automatismes','pass':all(not allowed('techniciens_robots',r) for r in chunks if r['family']=='automates_et_variateurs')})
 tests.append({'id':'ACL-02','description':'techniciens_automatismes ne voit pas les documents robots','pass':all(not allowed('techniciens_automatismes',r) for r in chunks if r['family']=='robots_industriels')})
 tests.append({'id':'ACL-03','description':'responsables voit les deux familles','pass':all(allowed('responsables',r) for r in chunks)})
 evals=[]
 for q in qs:
  cand=[r for r in chunks if allowed(q['group'],r)]
  ranked=sorted(cand,key=lambda r:sim(q['question'],r.get('text','')),reverse=True)[:5]
  gold=q.get('gold_document_id','').strip()
  if gold:
   ranks=[i+1 for i,r in enumerate(ranked) if r['document_id']==gold]
   recall=1 if ranks else 0; mrr=(1/ranks[0]) if ranks else 0; status='computed'
  else: recall=mrr=None; status='annotation_required'
  evals.append({'id':q['id'],'mode':'text_only','status':status,'recall_at_5':recall,'mrr_at_10':mrr,'top5':[r['document_id'] for r in ranked]})
 computed=[x for x in evals if x['status']=='computed']
 result={'questions_total':len(qs),'questions_computed':len(computed),'tests':tests,'metrics':{'recall_at_5':sum(x['recall_at_5'] for x in computed)/len(computed) if computed else None,'mrr_at_10':sum(x['mrr_at_10'] for x in computed)/len(computed) if computed else None},'evaluation':evals,'note':'Les 20 questions sont préparées; les scores finaux exigent une annotation humaine document/page.'}
 (base/args.out).resolve().write_text(json.dumps(result,ensure_ascii=False,indent=2)); print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
