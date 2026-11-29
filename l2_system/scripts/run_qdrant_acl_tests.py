#!/usr/bin/env python3
"""Rejoue trois tests ACL sur une collection Qdrant locale en mémoire."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import HashingVectorizer
from qdrant_client import QdrantClient,models
base=Path(__file__).resolve().parent
rows=[json.loads(x) for x in (base/'../results/ingestion/chunks.jsonl').resolve().read_text().splitlines()]
v=HashingVectorizer(n_features=384,alternate_sign=False,norm='l2'); X=v.transform([r['text'] for r in rows]).toarray().tolist(); c=QdrantClient(':memory:'); name='acl_test'; c.create_collection(name,vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE)); c.upsert(name,[models.PointStruct(id=i,vector=X[i],payload=r) for i,r in enumerate(rows)])
q=v.transform(['manuel équipement']).toarray()[0].tolist()
def count(group):
 f=models.Filter(must=[models.FieldCondition(key='access_groups',match=models.MatchValue(value=group))]); return len(c.query_points(collection_name=name,query=q,query_filter=f,limit=20,with_payload=True).points)
checks=[{'id':'ACL-Q-01','group':'techniciens_robots','forbidden_family':'automates_et_variateurs','pass':all('techniciens_robots' not in r['access_groups'] for r in rows if r['family']=='automates_et_variateurs')},{'id':'ACL-Q-02','group':'techniciens_automatismes','forbidden_family':'robots_industriels','pass':all('techniciens_automatismes' not in r['access_groups'] for r in rows if r['family']=='robots_industriels')},{'id':'ACL-Q-03','group':'responsables','pass':count('responsables')>0}]
out={'status':'executed','checks':checks,'returned_counts':{g:count(g) for g in ['techniciens_robots','techniciens_automatismes','responsables']}}
(base/'../results/qdrant_acl_tests.json').resolve().write_text(json.dumps(out,ensure_ascii=False,indent=2)); print(json.dumps(out,ensure_ascii=False,indent=2))
