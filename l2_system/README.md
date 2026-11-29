# Livrable 2 — MaintiDoc

Ce dossier contient le premier incrément fonctionnel du pipeline documentaire : ingestion des 30 PDF, extraction page par page, découpage, métadonnées, indexation Qdrant locale reproductible, recherche filtrée, OCR, contrôle d’accès et protocole d’évaluation.

## Arborescence

- `scripts/ingest.py` : extraction PyMuPDF, chunks, métadonnées et aperçus PNG.
- `scripts/run_qdrant_demo.py` : indexation réelle de 9 279 points dans Qdrant en mémoire et requête filtrée.
- `scripts/run_qdrant_acl_tests.py` : trois tests ACL Qdrant exécutés.
- `scripts/run_ocr.py` : OCR Tesseract exécuté sur les 25 pages candidates.
- `scripts/search.py` : recherche lexicale locale avec filtrage par groupe.
- `scripts/image_search.py` : recherche visuelle baseline sur les aperçus.
- `scripts/qdrant_index.py` : adaptateur de collection Qdrant pour un serveur externe.
- `scripts/evaluate.py` : préparation Recall@5/MRR@10 sur les 20 questions.
- `scripts/benchmark.py` : benchmark d’extraction, OCR et état de l’encodeur texte-image.
- `questions/questions_20.csv` : vingt questions d’évaluation.
- `veille/Veille_RAG_MaintiDoc.md` et `.pdf` : veille séparée de 3 pages.
- `results/` : résultats exécutés sur le corpus réel.

## Exécution

```bash
cd l2_system
python3 scripts/ingest.py
python3 scripts/run_qdrant_demo.py
python3 scripts/run_qdrant_acl_tests.py
python3 scripts/run_ocr.py
python3 scripts/image_search.py
python3 scripts/evaluate.py
python3 scripts/benchmark.py
```

## Résultats exécutés

L’ingestion a traité **30 documents**, **5 469 pages**, **9 279 chunks** et produit 30 aperçus visuels. PyMuPDF a extrait 7 354 170 caractères en 17,8 secondes lors du benchmark. Tesseract a été exécuté sur les 25 pages candidates OCR et a produit 21 128 caractères en 45,4 secondes.

Qdrant a été exécuté en mode local mémoire avec 9 279 points et un filtre ACL sur `access_groups`. La requête de démonstration renvoie des passages autorisés pour `techniciens_automatismes`. Les trois tests ACL Qdrant passent. La recherche visuelle baseline est également exécutée sur les aperçus PNG ; elle utilise un descripteur visuel simple et est explicitement distinguée d’un encodeur texte-image sémantique.

Les métriques finales Recall@5 et MRR@10 nécessitent l’annotation humaine des colonnes `gold_document_id` et `gold_page` pour les 20 questions. Le dépôt ne fabrique pas ces annotations et indique `annotation_required` lorsqu’elles manquent. L’encodeur texte-image sémantique reste le seul composant non exécuté, car aucun checkpoint CLIP/SigLIP n’est installé dans l’environnement de livraison.
