# Livrable 2 — MaintiDoc

Ce dossier contient le premier incrément fonctionnel du pipeline documentaire : ingestion des 30 PDF, extraction page par page, découpage, métadonnées, recherche locale reproductible, préparation Qdrant, contrôle d’accès et protocole d’évaluation.

## Arborescence

- `scripts/ingest.py` : extraction PyMuPDF, chunks, métadonnées et aperçus PNG.
- `scripts/search.py` : recherche lexicale locale avec filtrage par groupe.
- `scripts/qdrant_index.py` : adaptateur de création de collection et exemple de filtre Qdrant.
- `scripts/evaluate.py` : trois tests ACL et préparation Recall@5/MRR@10.
- `scripts/benchmark.py` : benchmark d’extraction et état des benchmarks OCR/encodeur.
- `questions/questions_20.csv` : vingt questions d’évaluation.
- `veille/Veille_RAG_MaintiDoc.md` et `.pdf` : veille séparée de 3 à 4 pages.
- `results/` : résultats générés sur le corpus réel.

## Exécution

```bash
cd l2_system
python3 scripts/ingest.py
python3 scripts/search.py "code défaut variateur alarme" --group techniciens_automatismes
python3 scripts/evaluate.py
python3 scripts/benchmark.py
```

L’ingestion réellement exécutée produit 30 documents, 5 469 pages, 9 279 chunks et 30 aperçus de première page. Les pages sans texte natif sont signalées comme candidates OCR. Les trois tests ACL passent.

Les métriques finales Recall@5 et MRR@10 nécessitent l’annotation humaine des colonnes `gold_document_id` et `gold_page` pour les 20 questions. Le dépôt ne fabrique pas ces annotations et indique `annotation_required` lorsqu’elles manquent.

Qdrant est l’outil cible imposé. Le script `qdrant_index.py` fournit l’adaptateur et le filtre de payload. Il nécessite un serveur Qdrant et un modèle d’embedding configuré par l’équipe. Le mode local lexical sert de référence reproductible lorsque ces services ne sont pas disponibles.
