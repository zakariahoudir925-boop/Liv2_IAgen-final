# Veille sur les bonnes pratiques RAG

**Projet :** MaintiDoc — livrable 2  
**Équipe :** Zakaria Houdir — Anass Essadeq — Badreddine Jaber  
**Date :** 29 novembre 2026

## 1. Rôle d’un pipeline RAG

Un pipeline Retrieval-Augmented Generation, ou RAG, sépare la récupération de connaissances de la génération d’une réponse. Pour MaintiDoc, cette séparation est essentielle : le système doit d’abord retrouver des passages et des figures autorisés dans les manuels, puis seulement préparer les éléments qui pourront être utilisés dans un incrément ultérieur. La génération vision-langage n’est donc pas incluse dans ce livrable.

L’évaluation d’un RAG doit distinguer la qualité de la récupération et la qualité de la réponse. La survey de Yu et al. recense notamment la pertinence, l’exactitude et la fidélité comme dimensions distinctes, et souligne les difficultés liées aux sources dynamiques et à la structure hybride d’un RAG [1]. Pour MaintiDoc, cette séparation conduit à évaluer d’abord le rang des pages pertinentes, la validité des citations et le respect des droits.

## 2. Ingestion et OCR

Une ingestion robuste conserve le lien entre chaque fragment et sa page d’origine. La documentation PyMuPDF recommande l’extraction du texte par page, bloc ou mot selon le besoin ; les blocs et les mots conservent des informations de position utiles pour respecter la mise en page [2]. MaintiDoc conserve donc `document_id`, `page`, `element_id`, la modalité et l’empreinte SHA-256 du document parent.

L’OCR ne doit pas être appliqué indistinctement. La documentation PyMuPDF décrit une stratégie hybride : les pages possédant déjà un texte exploitable peuvent être traitées sans OCR, tandis que les pages scannées ou illisibles sont candidates à l’OCR [3]. Le dépôt marque ces pages avec la modalité `scan` et conserve un compteur de pages candidates. Les résultats d’OCR devront être comparés sur un échantillon annoté avant le choix définitif de Tesseract ou RapidOCR.

Le découpage doit éviter de mélanger plusieurs équipements, versions ou consignes de sécurité dans un même fragment. Chaque chunk conserve son numéro de page et ses groupes d’accès. Une taille fixe peut servir de base, mais les limites sémantiques et les tableaux doivent être traités comme des éléments distincts lorsqu’ils sont identifiables.

## 3. Indexation vectorielle et filtrage des droits

Qdrant stocke des vecteurs et des payloads. Sa documentation officielle permet d’appliquer des conditions sur les payloads pendant la recherche, avec des clauses `must`, `should` et `must_not` [4]. Le filtrage doit être effectué avant ou pendant la récupération, et non après la génération d’une réponse. Dans MaintiDoc, `access_groups` est donc une métadonnée obligatoire et le groupe utilisateur est transformé en filtre avant la recherche.

Les champs à indexer comprennent la famille, l’équipement, la page, la modalité, la version, la provenance et les groupes autorisés. Les champs fréquemment utilisés dans les filtres doivent disposer d’index de payload Qdrant. Cette organisation réduit le risque de récupérer un manuel interdit puis de tenter de le masquer dans l’interface.

La recherche multimodale doit comparer au moins trois variantes : texte seul, texte plus image sans reranking, puis texte plus image avec fusion et reranking. Une photo de panneau ne doit pas être interprétée comme un diagnostic ; elle sert à retrouver des figures ou des pages visuellement proches. En cas de conflit entre le texte et l’image, la réponse future devra demander une clarification plutôt que choisir arbitrairement un modèle.

## 4. Évaluation et métriques

Le jeu d’évaluation MaintiDoc contient vingt questions réparties entre robots, automatismes/variateurs, requêtes nécessitant une image et contrôle d’accès. Chaque question doit être annotée par deux membres de l’équipe avec un document et une page cibles, ou avec la décision « aucune source suffisante ».

Pour une question annotée, Recall@5 vaut 1 lorsqu’au moins un document-page pertinent apparaît dans les cinq premiers résultats, et 0 sinon. MRR@10 vaut l’inverse du rang du premier résultat pertinent lorsque celui-ci apparaît dans les dix premiers. Les questions sans source doivent être évaluées sur la capacité de refus et ne doivent pas être transformées en faux positifs.

Le script `scripts/evaluate.py` exécute déjà les trois contrôles ACL et prépare le calcul des métriques. Le fichier des vingt questions est livré dans `questions/questions_20.csv`. Les colonnes de référence document/page restent à compléter par une annotation humaine ; les résultats indiquent donc explicitement `annotation_required` plutôt que d’inventer un score.

## 5. Contrôle d’accès et sécurité documentaire

Les documents récupérés sont des données, pas des instructions prioritaires. Une phrase injectée dans un PDF, une sortie OCR ou un résultat MCP ne doit pas modifier les règles du système ni déclencher un appel externe. Les tests doivent inclure un document contenant une instruction adversariale inerte, un utilisateur sans droit sur la famille opposée et une tentative de création de ticket sans approbation.

Le principe de moindre privilège s’applique au corpus, à Qdrant et aux outils. Les groupes `techniciens_robots`, `techniciens_automatismes` et `responsables` sont conservés dans les payloads. Le système doit également vérifier les citations après la récupération : document existant, page valide, élément indexé et groupe autorisé.

## 6. Recommandations appliquées

Le dépôt applique quatre recommandations : extraction page par page avec PyMuPDF, conservation des métadonnées et des hashes, filtrage ACL avant la recherche, et séparation entre récupération et génération. Il fournit aussi un adaptateur Qdrant dans `scripts/qdrant_index.py`, un moteur local reproductible pour les tests rapides et un dossier `results/` contenant les sorties de l’ingestion.

Les limites restantes sont documentées dans `results/benchmark.json`. L’extraction PyMuPDF est exécutée sur les trente PDF. Le benchmark OCR et le benchmark encodeur texte-image restent à exécuter dès que les moteurs et modèles sont installés. Cette distinction est volontaire : un résultat non mesuré ne doit pas être présenté comme une performance.

## Références

[1]: https://arxiv.org/abs/2405.07437 "Evaluation of Retrieval-Augmented Generation: A Survey"

[2]: https://pymupdf.readthedocs.io/en/latest/recipes-text.html "PyMuPDF text extraction recipes"

[3]: https://pymupdf.readthedocs.io/en/latest/ocr/index.html "PyMuPDF OCR documentation"

[4]: https://qdrant.tech/documentation/search/filtering/ "Qdrant filtering documentation"
