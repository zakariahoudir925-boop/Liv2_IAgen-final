#!/usr/bin/env python3
"""Ingestion L2: extraction par page, chunks, métadonnées et aperçus visuels.
Le script utilise PyMuPDF; l'OCR est signalé quand une page ne contient pas de texte.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re
from pathlib import Path
try:
    import pymupdf
except ImportError:
    import fitz as pymupdf


def sha256(path: Path) -> str:
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()

def norm(s): return re.sub(r'\s+', ' ', s).strip()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--corpus', default='../../corpus/documents')
    ap.add_argument('--out', default='../results/ingestion')
    ap.add_argument('--chunk-words', type=int, default=180)
    args=ap.parse_args()
    root=Path(__file__).resolve().parent
    corpus=(root/args.corpus).resolve(); out=(root/args.out).resolve()
    out.mkdir(parents=True, exist_ok=True); (out/'pages').mkdir(exist_ok=True); (out/'previews').mkdir(exist_ok=True)
    inventory=[]; chunks=[]; counts={'documents':0,'pages':0,'text_pages':0,'ocr_candidates':0,'chunks':0,'images':0}
    for pdf in sorted(corpus.rglob('*.pdf')):
        rel=pdf.relative_to(corpus.parent.parent).as_posix()
        family='robots_industriels' if 'famille_robots' in pdf.parts else 'automates_et_variateurs'
        doc_id=pdf.stem.lower().replace('-','_')
        digest=sha256(pdf)
        doc=pymupdf.open(pdf); counts['documents']+=1; counts['pages']+=len(doc)
        for pno,page in enumerate(doc,1):
            text=norm(page.get_text('text'))
            is_ocr=not bool(text)
            counts['text_pages'] += int(bool(text)); counts['ocr_candidates'] += int(is_ocr)
            words=text.split()
            for start in range(0,max(1,len(words)),args.chunk_words):
                part=' '.join(words[start:start+args.chunk_words]).strip()
                if not part and not is_ocr: continue
                cid=f'{doc_id}_p{pno}_c{start//args.chunk_words+1}'
                rec={'chunk_id':cid,'document_id':doc_id,'source':rel,'family':family,'page':pno,'modality':'scan' if is_ocr else 'text','text':part,'sha256':digest,'access_groups':['techniciens_robots','responsables'] if family=='robots_industriels' else ['techniciens_automatismes','responsables']}
                chunks.append(rec)
            if pno==1:
                try:
                    pix=page.get_pixmap(matrix=pymupdf.Matrix(0.5,0.5), alpha=False)
                    pix.save(out/'previews'/f'{doc_id}_p1.png'); counts['images']+=1
                except Exception: pass
        inventory.append({'document_id':doc_id,'source':rel,'family':family,'pages':len(doc),'sha256':digest,'ocr_candidates':sum(1 for p in doc if not norm(p.get_text('text'))),'access_groups':['techniciens_robots','responsables'] if family=='robots_industriels' else ['techniciens_automatismes','responsables']})
        doc.close()
    (out/'documents.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2))
    with (out/'chunks.jsonl').open('w') as f:
        for x in chunks: f.write(json.dumps(x,ensure_ascii=False)+'\n')
    counts['chunks']=len(chunks)
    (out/'summary.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2))
    print(json.dumps(counts,ensure_ascii=False))
if __name__=='__main__': main()
