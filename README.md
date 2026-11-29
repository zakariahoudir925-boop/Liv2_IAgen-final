# MaintiDoc — livrables finaux

Projet documentaire multimodal et agentique pour la maintenance industrielle.

## Livrables

- **Livrable 1** : cadrage, corpus et architecture — maintenance préventive conditionnelle et corrective encadrée.
- **Livrable 2** : pipeline documentaire et protocole d’évaluation — maintenance préventive conditionnelle et corrective encadrée.

Les deux rapports PDF incluent une bibliographie visible avec les URL des sources Kaggle, la documentation Kaggle et les licences déclarées.

## Contenu du dépôt

- `docs/` : les deux rapports PDF finaux.
- `corpus/documents/` : 30 PDF réels téléchargés depuis Kaggle, répartis entre les familles automatisation et robots.
- `corpus/inventaire.csv` : inventaire et provenance des 30 documents.
- `corpus/licences_sources.md` : licences déclarées et réserves de droits.
- `corpus/prompts_corpus.md` : prompts et traçabilité de recherche et de vérification.
- `corpus/SHA256SUMS.txt` : empreintes SHA-256 des 30 PDF du corpus.
- `corpus/pdf_file_signatures.txt` : contrôle des signatures PDF.
- `SHA256SUMS_FINAL.txt` : empreintes des principaux fichiers publiés.

Les fichiers sont publiés directement dans ce dépôt ; aucune archive ZIP n’est nécessaire pour consulter ou vérifier le projet.

## Livrable 2 fonctionnel
Le dossier `l2_system/` contient les scripts d’ingestion PyMuPDF, la préparation Qdrant, la recherche filtrée, les trois tests ACL, les 20 questions, les résultats, le benchmark et la veille RAG séparée. Le tag GitHub associé est `v0.2-L2`.
