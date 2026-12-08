# Statecraft — Roadmap contractuelle v0.3
Date de référence : 2026-12-08. Statut : proposition soumise à revue des cofondateurs. Remplace la roadmap préliminaire. Ne constitue ni un planning commercial ferme, ni une validation des exigences.

## 0. Contrat de pilotage
Produit : RPG politique et simulateur de gouvernance, PC/Android, solo offline. Pas de simulateur de vie privée. Carte du monde réel, un pays pilote qualifié et une commune pour la première tranche; Asteria/Valmont uniquement fixtures. Socle de design approuvé par l'utilisateur (PD-22); 89 fonctionnalités, 20 realms, 18 NFR cibles. Scope détaillé et pays ouverts. Rust/Godot/SQLite restent des candidats à qualifier. Les 56 FR, 15 NFR et 20 contextes de la baseline sont des entrées, pas des périmètres figés.
Capacité de planification indicative : 2 personnes, 20 heures productives par personne/semaine = 40 h/semaine. Disponibilité non confirmée. T0 = début effectif après revue du périmètre et de la capacité; les semaines sont relatives à T0. Estimations en heures-personnes, incluant revue/tests/documentation, hors temps machine non supervisé. Reforecast hebdomadaire sur capacité réelle et reste à faire; écarts >20% déclenchent arbitrage du scope ou calendrier.
Chaque lot a un ID, livrable versionné, dépendances, critères d'acceptation observables, estimation, statut et preuve. Voir BACKLOG.md. Les nombres de fonctionnalités/tables/realms sont des inventaires à justifier, pas des quotas artificiels. Les seuils de test sont des minima proposés, à ratifier au gate correspondant.
États : NOT_STARTED, IN_PROGRESS, DELIVERED, ACCEPTED, BLOCKED, DEFERRED. ACCEPTED seulement après preuve à la révision livrée et revue explicite; échec requis = BLOCKED. Une PR ouverte, un benchmark ou un fichier généré ne vaut pas acceptation. Suivre séparément discovery, design, implementation, verification, acceptance. Progression par lots acceptés sur total du jalon gelé; aucun pourcentage global fictif.
RAIDER reuse-first : inventaire des composants, décision Adopt/Adapt/Learn/Build avec coûts, licence, limites et preuves. Pas de nouveau service si une capacité qualifiée existe. AppFactory Project Automation pour synchro et gouvernance; son échec actuel est un blocage identifié, pas une autorisation de contourner CI.
Règle immédiate : suspendre l'extension du prototype produit sur PR #4 jusqu'à G2. R&D limitée aux hypothèses bloquantes, isolée et reliée à une décision. Ne pas supprimer les preuves existantes. L'Epic #5 désigne un objectif futur, non une livraison acceptée.

## 1. État de départ vérifié
- PR #2 (head 140e01bb9f859597bc80560833adb1227691fa1c avant cette révision) : GDD, SRS 56 FR/15 NFR, 20 contextes, ADR et registre de recherche à l'état préliminaire; audit Lutter. Aucun gate produit accepté.
- PR #4 (head 1f6d1cfffaca594f167b401d1988d5e6ddb7b254) : RD-01A–I, sept crates, console Asteria, mesures de référence et tests natifs personnels. POC/expérimentation uniquement. Pas de code produit accepté, ni architecture finale, ni schéma relationnel, ni jeu commercial. Les tests console 20/20 et les hashes multiplateformes sont des preuves locales à leur fixture.
- PR #2 intégrée à main lors de la consolidation roadmap; PR #4 expérimentale; CI organisation et Project Automation non résolues (#267 AppFactory); fournisseur personnel expérimental #271 AppFactory, quotas non qualifiés.
- Reclasser chaque expérience dans un registre de décisions: résultat, révision, conditions, réutilisation, écart à la cible et gate suivant.

## 2. Lots de travail et gates
| Gate | Semaine cible relative | Condition de passage | Responsable proposé |
|---|---|---|---|
| G0 Cadrage | S3 | P01-P03 acceptés, budget/ressources/scope et R&D reclassée | Product + technique |
| G1 Game design | S10 | P04-P07, D01, C01 acceptés; 100% features dans un realm + priorité + critères; boucle et règles versionnées | Product/game design |
| G2 Architecture et données | S26 | D02-D05, A01-A03, R01-R03, F01 acceptés; modèles et décisions cohérents, 0 contradiction bloquante | Technique |
| G3 Vertical slice | S49 | B01-B03, F01-F02, C01-C02, Q01 acceptés; scénario complet et tests utilisateurs | Technique + design |
| G4 Alpha MVP | S80 | B04-B06, F03, C03, Q02 acceptés; couverture fonctionnelle gelée | Équipe |
| G5 Beta/release candidate | S86 | Q03-Q04 acceptés; performance, accessibilité, sauvegarde, distribution | Équipe |
| G6 Release | S88 | Q05 accepté; go/no-go, support, licences, publication | Cofondateurs |

Gate G0/G1 ne demande pas le moteur final. Gate G2 peut inclure prototypes jetables pour tester les choix. Direction artistique, UX et recherche documentaire démarrent en parallèle dès G0; production d'assets finaux et fonctionnalités produit après décisions approuvées. Les gates ne sont pas un waterfall rigide : les retours des playtests déclenchent changements de design tracés, avec revalidation des dépendances.

### Réconciliation capacité / charge
| Gate | Lots supplémentaires | Charge du gate | Charge cumulée | Semaine cible (40 h/s, réserve 15%) |
|---|---|---:|---:|---:|
| G0 | P01, P02, P03 | 72 h | 72 h | 3 |
| G1 | P04, P05, P06, P07, D01, C01 | 248 h | 320 h | 10 |
| G2 | D02, D03, D04, D05, A01, A02, A03, R01, R02, R03, F01 | 560 h | 880 h | 26 |
| G3 | B01, B02, B03, F02, C02, Q01 | 800 h | 1680 h | 49 |
| G4 | B04, B05, B06, F03, C03, Q02 | 1100 h | 2780 h | 80 |
| G5 | Q03, Q04 | 200 h | 2980 h | 86 |
| G6 | Q05 | 60 h | 3040 h | 88 |

Ces cibles agrégées supposent une allocation flexible des deux personnes; les dépendances, compétences et indisponibilités peuvent les allonger. À 80 h/semaine au total, la même enveloppe donne 43,7 semaines (arrondi 44), sous réserve de capacité réellement parallèle. G0 doit confirmer la charge, le budget et la date de départ.

## 3. Workstreams et enveloppes
P Product & Game Design (P01-P07); D Domain & Data Engineering (D01-D05); A Architecture (A01-A03); R Scientific qualification (R01-R03); B Backend/simulation (B01-B06); F Frontend (F01-F03); C Creative/art (C01-C03); Q QA/release (Q01-Q05). 35 lots dans BACKLOG.md. Effort total initial 3040 h-personnes, soit 76.0 semaines à 40 h/semaine; soit 87,4 semaines avec 15% de réserve. Le tableau des gates utilise l'arrondi supérieur de la charge cumulée réservée / 40 h par semaine, et ne constitue pas un calendrier à date garantie.
Ordre critique : P01→P04→P05→D01→D02→D03→D04→D05→A02→B01→B02→B03→Q01. A01/R01-R03 et art/UX peuvent avancer en parallèle avec des contrats provisoires, mais ne franchissent pas les gates sans validation. F02 dépend des contrats d'intégration A03/B01, non de l'achèvement de toute l'économie. B04-B06 sont itératifs avec F03/C03.
Première tranche : un pack réel qualifié, entrée citoyenne, voie politique admissible, campagne fictive, élection locale, mandat ou reprise, un service/projet et une conséquence narrative et socio-économique explicable, sauvegarde. 52 capacités candidates regroupées en 6 incréments de profondeur minimale; voir acceptance-plan.md. Le choix du pays et la profondeur restent ouverts. Pas de diplomatie mondiale ni de multiplayer. MVP étendu après playtest et gel du catalogue; les anciennes hypothèses (5 régions, 50 personnages, 10k agents, 30 politiques) ne deviennent pas des exigences sans validation.
Les lots C/F livrent de vrais artefacts de design et d'UX, pas seulement des textes. Les lots D livrent MCD/MLD/MPD, SQL exécutable et tests; le modèle mémoire et la persistance ont des propriétaires explicites. Règles de simulation dans le domaine, contraintes SQL de défense en profondeur; triggers uniquement avec justification, vues/CTE selon usages et plans de requêtes. SQLite local et stockage relationnel optionnel serveur ne sont pas interchangeables; le choix est documenté. 

## 4. Définition de terminé commune
- Document versionné et lisible, références/ hypothèses/limites, critères traçables aux FR/NFR/feature IDs.
- Code : tests reproductibles, compilation/lint, aucun échec bloquant, preuves sur révision exacte; pas de dépendance non approuvée ni données sensibles.
- Modèles : intégrité conceptuelle/logique/physique, exemples et contre-exemples, tests de contraintes et transactions.
- Design : fichier éditable + export, états vides/erreur/chargement, accessibilité et revue de cohérence.
- Gate review : matrice preuves/critères, décisions signées par responsables désignés, risques ouverts, coût/restant/next. Aucun statut accepté automatique.

## 5. Contrôle du changement
Les exigences nouvelles reçoivent ID, bénéfice, coût, dépendances, impact sur données/UI/art/QA et décision de périmètre. Revue hebdomadaire du backlog; gate de passage révisé seulement avec approbation. Planifier selon capacité réelle, ne pas inventer d'heures disponibles. P04–P06 : socle de design approuvé par l'utilisateur, qualification des lots encore ouverte; P07 livré pour revue. Priorité : compléter G0 et démarrer D01/C01 en conception sans franchir G1. Les 3 040 h historiques restent indicatives et doivent être réestimées après arbitrage de scope; aucune nouvelle date engagée.


## 6. Concurrent Engineering (08/12/2026)
Six logical lanes are described in [CONCURRENT-ENGINEERING.md](CONCURRENT-ENGINEERING.md) and concurrent-workstreams.json. Existing qualification dependencies remain; early preparation is parallel, not an acceptance bypass. Issues #16 and #18–25 identify the lanes. CP01 is a sublot, not a new numbered roadmap lot. No change to estimates or task acceptance counts. See coordination rules before starting another session.
