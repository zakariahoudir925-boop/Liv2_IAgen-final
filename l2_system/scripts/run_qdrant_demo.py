#!/usr/bin/env python3
import json,time
from pathlib import Path
from sklearn.feature_extraction.text import HashingVectorizer
from qdrant_client import QdrantClient,models
base=Path(__file__).resolve().parent
rows=[json.loads(x) for x in (base/'../results/ingestion/chunks.jsonl').resolve().read_text().splitlines()]
vec=HashingVectorizer(n_features=384,alternate_sign=False,norm='l2')
X=vec.transform([r.get('text','') for r in rows]).toarray().tolist()
client=QdrantClient(':memory:'); col='maintidoc_l2'
client.create_collection(col, vectors_config=models.VectorParams(size=384,distance=models.Distance.COSINE))
points=[models.PointStruct(id=i,vector=X[i],payload=rows[i]) for i in range(len(rows))]
for start in range(0,len(points),500): client.upsert(col,points[start:start+500])
query='code défaut variateur alarme'; q=vec.transform([query]).toarray()[0].tolist()
flt=models.Filter(must=[models.FieldCondition(key='access_groups',match=models.MatchValue(value='techniciens_automatismes'))])
res=client.query_points(collection_name=col,query=q,query_filter=flt,limit=5,with_payload=True).points
out={'status':'executed','mode':'qdrant_local_memory','collection':col,'points':len(points),'query':query,'acl_group':'techniciens_automatismes','results':[{'score':round(x.score,5),'document_id':x.payload['document_id'],'page':x.payload['page'],'chunk_id':x.payload['chunk_id']} for x in res]}
(base/'../results/qdrant_execution.json').resolve().write_text(json.dumps(out,ensure_ascii=False,indent=2)); print(json.dumps(out,ensure_ascii=False,indent=2))
