# P01 — Périmètre et frontières
2026-12-07 · v0.1 · Proposition · Gate G0

## Contraintes déjà exprimées
RPG politique plutôt que simulateur de vie privée ; PC et Android ; conception produit et données avant extension du moteur ; étude de l'art, liste de fonctionnalités, realms, MCD/MLD/MPD, architecture backend/frontend, art direction et QA. Le travail de simulation existant reste R&D. GitHub fait foi, Studio expose la projection. Réutiliser les capacités existantes selon RAIDER après vérification ; pas d'achat ou de nouveau service sans décision.

## Enveloppe proposée (P04–P07 fixeront le catalogue)
Tranche verticale : une république fictive, un rôle politique principal et poursuite après défaite, trois partis proposés, opposition, élection, parlement, constitution simplifiée, gouvernement, budget, six politiques candidates, population et économie minimales réactives, une crise, agenda, rapports explicatifs, sauvegarde locale. Une boucle cohérente plutôt qu'un inventaire d'actions. Windows/Linux en premier pour qualification, Android pour compatibilité initiale. Durée de jeu proposée 15–30 minutes ; simulation répétable 10 ans = test technique distinct.
MVP : étendre uniquement le catalogue ratifié : carrière, élections et institutions, finances, marchés et population, régions/services, récit causal et UI adaptée FR/EN. Les 5 régions, 50 personnages, 10k agents et 30 politiques des études initiales sont des hypothèses dimensionnantes, non engagements.
Extensions : autres régimes et pays, diplomatie/trade détaillés, banque, justice approfondie, modding, éditeur, cloud, multiplayer, mode éducatif. Priorité P1/P2 à confirmer selon catalogue et résultats. Le modèle constitutionnel doit être conçu pour évoluer sans promettre toutes les variantes au MVP.
Exclusions : vie familiale/romance, métiers sans rapport politique, 3D ouverte, LLM obligatoire, cloud obligatoire, ciblage politique réel. Ne pas promettre simulation prédictive du monde réel ; contenu fictif et hypothèses transparentes.

## État de la preuve
Asteria (PR #4) : contrôle multi-rôles, budget initial synthétique, 3 législateurs, commandes de loi et dépense, horloge limitée, sauvegardes fichiers. Ce banc d'essai ne valide ni identité joueur, ni électorat, ni gameplay de carrière, ni UI, ni base relationnelle. Les hashes et tests sont recevables uniquement pour leur fixture ; aucun gate produit accepté.
Stack Rust/Godot/SQLite candidate jusqu'à A01 et R01/R02 ; pas de décision technique définitive dans P01.

## Contraintes et arbitrages non ratifiés
- Budget projet : plafond XAF de préproduction et enveloppe annuelle à renseigner, incluant assets, tests, distribution, outils et services. Coût additionnel autorisé par ce dossier : 0 XAF. Ne pas assimiler coûts partagés Trigenys au budget propre.
- Capacité : deux contributeurs envisagés ; 40 h/semaine agrégées de la roadmap = hypothèse non confirmée. Mesurer capacité nette après SchoolOS/Virtual Learn/autres activités ; ne pas doubler les heures disponibles. Distinguer travail humain, agent, CI et relecture.
- Date T0 et lancement : non fixés. 3040 h-personnes et 15% réserve = scénario historique de planification, non prévision empirique.
- Commercial : premium offline à tester ; prix, boutiques, âge cible, marchés géographiques, marque/titre à vérifier. Aucune publication ou collecte de données utilisateur autorisée par P01.
- Responsabilités : cofondateurs ratifient budget/scope ; rôles product, technique, game design et art à attribuer selon disponibilité.


## Réconciliation PD-22 / P07 (08/12/2026)
La vision de première tranche à république fictive seule ci-dessus est historique : carte du monde réel, un pack pilote qualifié, commune, entrée politique puis scrutin et suite. Voir GDD v0.2 et docs/product/acceptance-plan.md. Asteria/Valmont = fixtures. Accord de design utilisateur, non visa budget/capacité, pays, profondeur ou gate.
