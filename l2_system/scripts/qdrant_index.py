#!/usr/bin/env python3
"""Adaptateur Qdrant. Nécessite un serveur Qdrant et un modèle d'embedding fourni par l'équipe.
Le script prépare les payloads et montre le filtre ACL appliqué avant la recherche.
"""
import argparse,json
from pathlib import Path
try:
 from qdrant_client import QdrantClient,models
except ImportError: QdrantClient=None

def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--url',default='http://localhost:6333'); ap.add_argument('--collection',default='maintidoc_l2'); ap.add_argument('--chunks',default='../results/ingestion/chunks.jsonl'); args=ap.parse_args()
 if QdrantClient is None: raise SystemExit('qdrant-client indisponible')
 client=QdrantClient(url=args.url)
 client.create_collection(collection_name=args.collection,vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE),timeout=30)
 payloads=[]
 for i,line in enumerate((Path(__file__).resolve().parent/args.chunks).resolve().read_text().splitlines()):
  r=json.loads(line); payloads.append({'id':i,'payload':r})
 print(json.dumps({'collection':args.collection,'payload_count':len(payloads),'acl_filter_example':{'must':[{'key':'access_groups','match':{'value':'techniciens_robots'}}]}},ensure_ascii=False,indent=2))
if __name__=='__main__': main()
