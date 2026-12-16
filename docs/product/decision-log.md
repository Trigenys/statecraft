# P01 — Registre des décisions et validation
2026-12-07 · v0.1 · Issue #6

## Décisions exprimées / propositions / ouvertes
| ID | Sujet | État | Valeur ou arbitrage | Source / preuve |
|---|---|---|---|---|
| PD-01 | Nature du jeu | Exprimé | RPG politique, pas de simulateur de vie privée | échange de cadrage ; GDD |
| PD-02 | Plateformes | Exprimé | PC et Android | GDD/SRS, étude de marché initiale |
| PD-03 | Méthode d'ingénierie | Exprimé | features, realms, données, architecture, backend/frontend, art et qualification | roadmap v0.2 |
| PD-04 | R&D existante | Proposition inscrite | préserver les preuves ; pas d'acceptation produit | PR #4 ; roadmap |
| PD-05 | Segments | Proposé | U01/U02/U03 ; priorité U01 | brief ; P02 à réaliser |
| PD-06 | Tranche verticale | Proposé | une république fictive, boucle électorale et budgétaire complète | scope ; P04–P07 |
| PD-07 | Durée jouable | Ouvert | GDD 30–60 min vs Q01 15–30 min ; recommander 15–30 min test initial | GDD et BACKLOG ; ratifier P06/P07 |
| PD-08 | Modèle économique | Ouvert | premium offline hypothèse ; pas de prix fixé | P02 |
| PD-09 | Budget préproduction | Ouvert | plafond XAF à ratifier ; aucun coût additionnel engagé | cofondateurs |
| PD-10 | Capacité nette | Ouvert | deux personnes envisagées ; heures nettes non confirmées | roadmap v0.2 ; autres projets |
| PD-11 | T0 / objectifs calendaires | Ouvert | aucun engagement ; recalibrage après mesure | roadmap |
| PD-12 | Stack | Ouvert | Rust/Godot/SQLite candidats ; A01, R01/R02 | ADR-001 |
| PD-13 | Nom / marché / âge cible | Ouvert | Statecraft nom de travail ; analyse concurrence et droits | P02/G0–G1 |
| PD-14 | Source de vérité | Exprimé | GitHub main ; Studio lecture/synchronisation | manifeste .appfactory/roadmap.json |
| PD-15 | AppFactory Project board | Ouvert | distinguer sync roadmap Studio et Project Automation ; ne pas supposer que le board fonctionne | AppFactory #267 |

| PD-16 | Monde de jeu | Exprimé le 07/12 | Carte du monde réel, pays jouables selon contenu disponible ; un pays par continent proposé | échange produit du 07/12 ; country packs à qualifier |
| PD-17 | Début de carrière | Exprimé le 07/12 | Briefing national, choix d'affiliation ou création de parti si disponible, première élection locale selon difficulté et règles | échange produit du 07/12 |
| PD-18 | Identité et difficulté | Proposé | Citoyen sans mandat ; expérience, ressources et implantation modulées ; aucun changement arbitraire des conditions légales | docs/game-design/NEW_GAME_AND_POLITICAL_ENTRY.md |
| PD-19 | Périmètre géographique | Ouvert | Six continents habités si l'Amérique est divisée en Nord/Sud ; sélection finale des pays, date de référence, vrais ou fictifs acteurs à ratifier | P04/P05/P06 |
| PD-20 | Impact de périmètre | Ouvert | Le monde réel remplace la vision de produit à république fictive unique ; distinguer pays pilote de production et fixture Asteria ; reforecast obligatoire avant gel du MVP | GDD/SRS/ROADMAP/BACKLOG à réviser en P04–P07 |

| PD-21 | Narration interactive | Orientation approuvée par l'utilisateur | Inspiration Detroit, scènes conditionnelles et ramifications, simulation déterministe conservée ; priorité P0 proposée à ratifier P04/P07 | research/market/horizontal-gameplay-inspiration.md |

| PD-22 | Validation du socle et évolutivité | Accord utilisateur du 08/12/2026 | Valider le socle présenté P04–P06 et poursuivre P07; ajouts ultérieurs versionnés, simples lorsque compatibles. SC-F-P12 déjà décrit en P06 réconcilié. Ne vaut ni visa technique, ni accord budget/capacité, ni qualification juridique, ni gate. | Révision revue 44483774dfa08dc89106d7e58cfd2b497fc1cf27 ; issue #15 |

## Contrôle de cohérence
GDD 30–60 min vs backlog Q01 15–30 min (PD-07) ; la tranche verticale exige perte de mandat alors que le POC multi-rôles n'a pas d'élection. Les NFR restent cibles. Les 20 contextes et 56 FR sont préliminaires. Ne pas écraser GDD/SRS avant revue P06/P07. La qualification P01 ne se substitue ni au benchmark P02 ni à l'étude scientifique P03.
## Critères P01
- Documentés : proposition de valeur, trois profils hypothétiques et trois parcours ; frontières et non-objectifs ; contradictions identifiées.
- À revoir : cohérence de périmètre, hypothèses de marché et segmentation.
- À ratifier : plafond budget XAF, capacité nette et T0, rôles, approbation explicite du brief/scope. Aucun visa ni signature inventés.
## Visa
Product / cofondateur : en attente.
Technique / cofondateur : en attente.
Date, révision et preuves : à renseigner après revue.
Statut : DELIVERED pour rédaction candidate une fois PR soumise ; ACCEPTED non acquis.

## PD-23 — Direction artistique Statecraft

Accord utilisateur du 15/12/2026 : hybride premium, immersif et cinématographique 2D/2.5D (cartographie stratégique, portraits, scènes narratives, interface institutionnelle). Voir [Art Bible C01](../../research/art/c01/README.md). Ne vaut pas approbation des maquettes, choix technique définitif, budget, qualification ou gate.

## PD-24 — Carte réelle et direction cartographique

Accord utilisateur du 15/12/2026 : remplacer le rendu géométrique par un moteur cartographique fondé sur la géographie réelle, avec LOD et fonctionnement offline. Cameroun comme zone d'étude, non choix du pays pilote. Voir [MAP Engineering](../../research/cartography/README.md). Aucun visa technique/artistique ou budget implicite.
