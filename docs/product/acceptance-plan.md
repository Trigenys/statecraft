# P07 — Plan d'acceptation et maîtrise du périmètre
Issue #15. Accord utilisateur du 08/12/2026 sur la base de design; pas de validation juridique, de performance, de conformité des gardes ni de visa technique des deux cofondateurs. 89 exigences fonctionnelles et 18 NFR avec 107 identifiants de test; conception, non exécution. Les cas Given/When/Then sont des critères de haut niveau; D01/D05/F01 établiront les fixtures, gardes, oracles et scénarios négatifs détaillés. Aucun test ne doit passer sur simple existence d'un fichier.

## Tranche minimale proposée (profondeur à arbitrer)
- **V01 Démarrage et onboarding** (9 capacités) : 1 pack réel qualifié, 1 territoire local jouable, briefing sourcé, 3 origines candidates et 1 objectif révisable; pas de pays supplémentaires exigés.
- **V02 Entrée électorale** (12 capacités) : 1 type de scrutin local qualifié, voies admissibles du pack, campagne à agenda limitée, résultat et installation ou reprise. Création de parti P03 reste incrément MVP sauf arbitrage.
- **V03 Gouvernance locale** (11 capacités) : 1 conseil, 1 service, 1 projet, crédit/engagement/paiement/réception, au moins une alternative et un refus; exécutif uniquement si légal.
- **V04 Société et conséquence** (8 capacités) : petites cohortes synthétiques, 4 NPC de fixture au minimum pour le parcours test, un incident et une conséquence explicable; pas de prévision réelle.
- **V05 Narration et continuité** (6 capacités) : scènes conditionnelles, au moins 3 réponses pertinentes dans un dilemme, choix refus/report, mémoire et conséquence différée; mois calme possible.
- **V06 Qualité et accessibilité** (6 capacités) : rejeu, sauvegarde/import, solo hors ligne, PC/Android, FR/EN; pas de service cloud requis.
Une capacité slice ne signifie pas système complet. 52 capacités de base, +22 MVP, +15 extensions. Pas d'ajout spéculatif à la base sans décision. Les 6 groupes sont des incréments, pas une nouvelle architecture. Pays pilote non choisi; Valmont/Asteria uniquement fixtures.

## Qualification
- D01 : commandes, événements, invariants, gardes et alternatives, 16 parcours P06; fixtures et oracles spécifiques. D02–D05 : données, transactions, migrations, concurrence et reprise. A01/R01/R02/R03 : profils d'appareil et modèles à confirmer; pas de chiffres déclarés mesurés. F01 : au moins 3 participants pour l'évaluation formative.
- G3/Q01 : tests fonctionnels slice, au moins 5 testeurs externes, >=4/5 terminent 15–30 min sans aide critique et expliquent autorité/conséquences, zéro bloquant, reprise PC et smoke Android. Cibles héritées de roadmap, non observations. G4/Q02 : MVP, >=10 sessions et zéro critique. G5/Q03–Q04 : 18 NFR, au moins 15 bêta-testeurs, >=80% compréhension/tutoriel, >=20 sauvegardes/migrations sans perte, 0 P0/P1. Les extensions ont un gate séparé et ne bloquent pas G3/G4 sauf réallocation explicite.
- Cibles matériels proposées : Candidat: Android arm64, 4 Gio RAM, écran 60 Hz; modèle et OS exacts à confirmer A01/R01/Q03, aucun appareil testé. Candidat: x64, 8 Gio RAM, graphique intégré, écran 1080p 60 Hz; références exactes à confirmer A01/R01/Q03. Les valeurs cibles nécessitent accord et protocole exact avant essai. Les tests de performance NFR-02–07 distinguent warm-up, charge, versions, appareil et mesures brutes. Les critères pédagogiques ne sont pas une preuve de prédiction politique.
- Statuts de preuve : PLANNED_NOT_EXECUTED, PASS, FAIL, BLOCKED, NOT_APPLICABLE motivé. Preuve = commit exact, version pack, plateforme, fixture/seed, commandes, résultat brut et référence; pas de statut PASS sur les prototypes hors scope. Les tests JS des labs restent preuves de R&D limitées.

## Évolutivité sans sur-ingénierie
1. Contenu compatible (pays, personnages, scènes, textes, paramètres) : ajouter par manifeste et schéma versionné; validation des références, provenance, licences, tests de pack et règles. Aucune modification du moteur si les primitives existantes suffisent. Ne pas permettre code arbitraire.
2. Nouvelle règle métier : nouveau contrat ou nouvelle version du contrat et règle du propriétaire; conserver IDs, migration, tests de non-régression et journal de décision. Pas de garantie d'ajout sans code pour une nouvelle institution.
3. Nouvelle fonctionnalité : ID stable, realm propriétaire, valeur, dépendances, exigence, test, impact sur données/UI/art/coût; revue ciblée et acceptation de l'incrément. Ne pas recréer le GDD entier ni changer silencieusement le périmètre gelé.
4. Sauvegardes : version des règles et du contenu épinglée, migrations atomiques et testées; pas de réécriture rétroactive; conserver la dernière version valide. L'ancien rejeu peut nécessiter un lecteur/moteur compatible; limite documentée si non supporté.
5. RAIDER : réutiliser les contrats et services existants quand qualifiés; pas de marketplace de plugins ni de microservices prématurés. Les tests NFR-16–18 rendent l'extensibilité observable.

## Restes bloquants
P01 budget/capacité/T0; P02/P03 preuves; choix du pack et date; profondeur du scope; exact appareils; conformité juridique et droits; tests humains; D01/C01 avant G1. PD-22 ratifie l'orientation, pas toutes les hypothèses. Le gel technique et les estimations attendent ces éléments. Aucun code produit avant G2.
