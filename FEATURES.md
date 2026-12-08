# Statecraft — Catalogue fonctionnel v0.2
P04 · #12 · SOCLE DE DESIGN VALIDÉ PAR L'UTILISATEUR — QUALIFICATION OUVERTE · 2026-12-08
Sources: baseline SRS, décisions PD-16–21, étude documentaire P02 et LAB01–03. P01/P02/P03 non acceptés; préparation anticipée, pas de passage G1. Pays réels; acteurs fictifs proposés. Un pays pilote à choisir et qualifier. Six continents = objectif d'extension de catalogue, pas six packs garantis à la tranche. Asteria/Valmont = fixtures. Narration hybride approuvée comme orientation; P0 proposé pour storylets, pas pour LLM. Aucun budget ni calendrier approuvé.

## Périmètres candidats
- SLICE (52) : première boucle locale, carte/briefing, citoyen, affiliation/candidature, élection, exercice et conséquences, finances simplifiées, reprise.
- MVP (+22) : incréments de carrière et gouvernance. Inclut SLICE.
- EXTENSION (15) : capacités différées, priorité P1/P2 à arbitrer.
Chaque capacité est un candidat de niveau feature, pas une estimation ni une story atomique. Regroupement et réduction attendus avant G1. Réalisation minimale vs complète à préciser P06/P07. Dépendances = prérequis de livraison, pas appels runtime ni prérequis d'action; par exemple P08 exige la disponibilité des parcours d'inscription, pas l'adhésion ET l'indépendance du personnage. Boucle runtime opinions→scrutin→conseil→budget→effets→opinions, mais A02 n'attend pas l'économie complète pour être livré. 20 realms métier candidats + UX transverse. Critères dans features.json; traçabilité CSV.

## Geography & Territories
- **SC-F-G01 — Carte mondiale et disponibilité des pays** [SLICE] · Joueur · Choisir son terrain.
  - Given Catalogue chargé; When Ouvrir la carte; Then Les pays disponibles, non publiés et incompatibles sont distingués.
  - Dépendances : aucune; baseline : SC-FR-041.
- **SC-F-G02 — Country pack versionné** [SLICE] · Auteur · Jouer dans un contexte national cohérent.
  - Given Sources et date documentées; When Qualifier le pack; Then Les règles critiques et territoires ont une provenance; pack incomplet non jouable.
  - Dépendances : SC-F-G01; baseline : SC-FR-007, SC-FR-041.
- **SC-F-G03 — Briefing national** [SLICE] · Joueur · Comprendre les institutions et enjeux.
  - Given Pays choisi; When Consulter le dossier; Then Régime, offices, partis, indicateurs, calendrier et date sont consultables.
  - Dépendances : SC-F-G02; baseline : SC-FR-035.
- **SC-F-G04 — Territoires et circonscriptions** [SLICE] · Joueur · Identifier les mandats accessibles.
  - Given Pack chargé; When Explorer la carte; Then Hiérarchie administrative et circonscriptions valides visibles.
  - Dépendances : SC-F-G02; baseline : SC-FR-041.
- **SC-F-G05 — Packs de pays supplémentaires** [MVP] · Auteur · Varier les systèmes politiques.
  - Given Nouveau pack qualifié; When Publier; Then Le pays devient sélectionnable sans altérer les autres sauvegardes.
  - Dépendances : SC-F-G02; baseline : SC-FR-041.

## World & Time
- **SC-F-W01 — Nouvelle partie versionnée** [SLICE] · Joueur · Rejouer un monde identifiable.
  - Given Pack et graine fixés; When Créer la partie; Then Identité, date, version et état initial reproductibles.
  - Dépendances : SC-F-G02; baseline : SC-FR-001, SC-FR-003.
- **SC-F-W02 — Horloge, pause et avance** [SLICE] · Joueur · Maîtriser le rythme.
  - Given Partie active; When Avancer ou pauser; Then Les échéances dues sont traitées dans un ordre stable.
  - Dépendances : SC-F-W01; baseline : SC-FR-002.
- **SC-F-W03 — Événements et échéances différées** [SLICE] · Moteur · Conserver les effets dans le temps.
  - Given Événement futur enregistré; When Franchir son échéance; Then Traité une seule fois ou annulé avec motif.
  - Dépendances : SC-F-W02; baseline : SC-FR-005.
- **SC-F-W04 — Simulation sans interface et rejeu** [SLICE] · QA · Vérifier la cohérence.
  - Given Même version, état et commandes; When Rejouer; Then Hashes canoniques identiques sur plateformes qualifiées.
  - Dépendances : SC-F-W03; baseline : SC-FR-003, SC-FR-006.

## Character & Agent
- **SC-F-C01 — Création du personnage** [SLICE] · Joueur · Incarner une carrière.
  - Given Nouvelle partie; When Choisir identité et origine; Then Personnage persistant créé sans mandat non autorisé.
  - Dépendances : SC-F-W01, SC-F-G03; baseline : SC-FR-032.
- **SC-F-C02 — Origines, aptitudes et ressources** [SLICE] · Joueur · Diversifier les départs.
  - Given Origine choisie; When Initialiser les aptitudes; Then Atouts, limites et ressources lisibles.
  - Dépendances : SC-F-C01; baseline : SC-FR-025, SC-FR-032.
- **SC-F-C03 — Difficulté et accompagnement** [SLICE] · Joueur · Adapter la complexité.
  - Given Mode choisi; When Initialiser la partie; Then Assistance et ressources changent sans modifier l'éligibilité légale.
  - Dépendances : SC-F-C02; baseline : SC-FR-032, SC-FR-036.
- **SC-F-C04 — NPC persistants et objectifs** [SLICE] · Moteur · Rendre les autres acteurs autonomes.
  - Given NPC doté d'objectif; When Avancer le temps; Then Initiative possible sans commande du joueur.
  - Dépendances : SC-F-C01, SC-F-W02; baseline : SC-FR-025, SC-FR-028.
- **SC-F-C05 — Relations et mémoire politique** [SLICE] · Moteur · Donner du poids au passé.
  - Given Interaction enregistrée; When Rencontrer le NPC; Then Réaction dépendant du souvenir et de sa provenance.
  - Dépendances : SC-F-C04, SC-F-W03; baseline : SC-FR-026, SC-FR-027.
- **SC-F-C06 — Carrières autonomes des NPC** [MVP] · Moteur · Faire évoluer les rivaux.
  - Given Mandat NPC expiré; When Résoudre son changement de rôle; Then Identité et relations persistent; anciens pouvoirs retirés.
  - Dépendances : SC-F-C04, SC-F-C05, SC-F-I03; baseline : SC-FR-028, SC-FR-033.

## Constitutional & Legal
- **SC-F-I01 — Constitution et régime configurables** [SLICE] · Moteur · Respecter les systèmes nationaux.
  - Given Pack qualifié; When Charger les règles; Then Offices et procédures correspondent à la version du pack.
  - Dépendances : SC-F-G02; baseline : SC-FR-007.
- **SC-F-I02 — Autorité et compétence territoriale** [SLICE] · Moteur · Limiter le pouvoir du joueur.
  - Given Personnage non compétent; When Soumettre action; Then Refus motivé et état métier inchangé.
  - Dépendances : SC-F-I01, SC-F-C01; baseline : SC-FR-009.
- **SC-F-I03 — Mandats et incompatibilités** [SLICE] · Moteur · Encadrer les responsabilités.
  - Given Mandat actif ou expiré; When Vérifier compétence; Then Seules autorisations courantes s'appliquent.
  - Dépendances : SC-F-I02; baseline : SC-FR-008, SC-FR-009.
- **SC-F-I04 — Révision constitutionnelle** [EXTENSION] · Législateur · Transformer les institutions.
  - Given Projet admissible; When Suivre procédure spéciale; Then Seuils et contrôles respectés; version historisée.
  - Dépendances : SC-F-I01, SC-F-I03, SC-F-L02; baseline : SC-FR-011, SC-FR-013.

## Elections & Parties
- **SC-F-P01 — Découverte des partis** [SLICE] · Joueur · Choisir sa voie.
  - Given Formations chargées; When Comparer; Then Statuts, orientations, implantation et admission visibles.
  - Dépendances : SC-F-G03, SC-F-C01; baseline : SC-FR-033, SC-FR-034.
- **SC-F-P02 — Adhésion et admission** [SLICE] · Citoyen · Entrer dans une organisation.
  - Given Candidat admissible; When Demander adhésion; Then Acceptation ou refus motivé selon règles du parti.
  - Dépendances : SC-F-P01; baseline : SC-FR-033.
- **SC-F-P03 — Création et reconnaissance de parti** [MVP] · Fondateur · Créer une alternative.
  - Given Création permise et implémentée; When Déposer dossier; Then Reconnaissance seulement après procédure applicable.
  - Dépendances : SC-F-P01, SC-F-I01; baseline : SC-FR-033.
- **SC-F-P04 — Voie indépendante** [SLICE] · Citoyen · Offrir une voie hors parti.
  - Given Scrutin choisi; When Consulter cette voie; Then Disponibilité ou motif juridique/technique visible.
  - Dépendances : SC-F-I01, SC-F-C01; baseline : SC-FR-034.
- **SC-F-P05 — Investiture interne** [SLICE] · Militant · Obtenir une candidature.
  - Given Sélection ouverte; When Soumettre dossier; Then Investiture distincte de l'enregistrement électoral.
  - Dépendances : SC-F-P02, SC-F-I03; baseline : SC-FR-034.
- **SC-F-P06 — Sections, congrès et élections internes** [MVP] · Membre · Faire vivre les partis.
  - Given Échéance interne; When Résoudre décision statutaire; Then Fonctions et votes évoluent selon statuts.
  - Dépendances : SC-F-P02, SC-F-C04; baseline : SC-FR-028, SC-FR-033.
- **SC-F-P07 — Finances, factions et alliances partisanes** [MVP] · Dirigeant · Gérer une organisation.
  - Given Parti doté de comptes; When Former alliance ou engager dépense; Then Accord et écritures traçables; refus possibles.
  - Dépendances : SC-F-P06, SC-F-F01; baseline : SC-FR-014, SC-FR-028, SC-FR-033.
- **SC-F-P08 — Éligibilité et inscription électorale** [SLICE] · Candidat · Accéder légalement au scrutin.
  - Given Dossier par voie admissible; When Vérifier inscription; Then Validation ou refus motivé; une seule voie requise selon règles.
  - Dépendances : SC-F-P04, SC-F-P05, SC-F-I03, SC-F-G04; baseline : SC-FR-010, SC-FR-034.
- **SC-F-P09 — Calendrier et élections locales** [SLICE] · Moteur · Créer la première échéance.
  - Given Calendrier du pack fixé; When Atteindre échéance; Then Scrutin ouvert selon procédure.
  - Dépendances : SC-F-P08, SC-F-W03; baseline : SC-FR-010, SC-FR-034.
- **SC-F-P10 — Vote et attribution des sièges** [SLICE] · Électorat simulé · Résoudre le scrutin.
  - Given Scrutin clos; When Dépouiller; Then Résultats et sièges conformes au pack; directeur narratif sans contrôle.
  - Dépendances : SC-F-P09, SC-F-A01, SC-F-A02, SC-F-P12; baseline : SC-FR-010, SC-FR-027.
- **SC-F-P11 — Élections régionales et nationales** [MVP] · Moteur · Étendre la carrière.
  - Given Scrutin qualifié; When Résoudre élection; Then Sièges et mandats respectent le système.
  - Dépendances : SC-F-P10, SC-F-G04; baseline : SC-FR-010, SC-FR-034.

- **SC-F-P12 — Campagne électorale et engagements** [SLICE] · Candidat fictif · Vivre la période entre inscription et scrutin.
  - Given Candidat inscrit et fenêtre de campagne ouverte; When Planifier des activités fictives et gérer des engagements dans le temps autorisé; Then Activités et engagements sont tracés, coûts distincts si applicables, autres candidats autonomes; clôture interdit toute nouvelle activité; aucun ciblage réel.
  - Dépendances : SC-F-P08, SC-F-P09, SC-F-D01; baseline : SC-FR-034, SC-FR-036.

## Legislature & Government
- **SC-F-L01 — Composition et délibération du conseil** [SLICE] · Élu · Négocier avec des élus autonomes.
  - Given Conseil constitué; When Ouvrir séance; Then Vote, abstention et amendement selon règles.
  - Dépendances : SC-F-P10, SC-F-I03, SC-F-C04; baseline : SC-FR-011, SC-FR-012.
- **SC-F-L02 — Propositions, amendements et adoption** [SLICE] · Élu · Appliquer des décisions légitimes.
  - Given Texte admissible; When Voter et promulguer; Then Texte adopté historisé; rejet sans effet légal.
  - Dépendances : SC-F-L01, SC-F-I02; baseline : SC-FR-011.
- **SC-F-L03 — Installation de l'exécutif local** [SLICE] · Conseil · Exercer une fonction exécutive.
  - Given Procédure ouverte; When Élire ou désigner; Then Exécutif et compétences correspondent au pack.
  - Dépendances : SC-F-L01, SC-F-I03; baseline : SC-FR-012.
- **SC-F-L04 — Gouvernement et nominations nationales** [MVP] · Exécutif · Gouverner à plus grande échelle.
  - Given Nomination admissible; When Former ou remanier gouvernement; Then Fonctions et incompatibilités vérifiées.
  - Dépendances : SC-F-P11, SC-F-L03; baseline : SC-FR-012.
- **SC-F-L05 — Coalitions, confiance et contrôle** [MVP] · Parlementaire · Survivre à une majorité instable.
  - Given Procédure de confiance disponible; When Tenir vote; Then Conséquence prévue par régime appliquée.
  - Dépendances : SC-F-L04, SC-F-L02; baseline : SC-FR-011, SC-FR-012.

## Public Administration
- **SC-F-D01 — Agenda et demandes concurrentes** [SLICE] · Élu · Arbitrer son temps.
  - Given Demandes simultanées; When Planifier; Then Capacité temporelle respectée; demandes différées traçables.
  - Dépendances : SC-F-C04, SC-F-W03; baseline : SC-FR-036.
- **SC-F-D02 — Délégation aux collaborateurs** [SLICE] · Élu · Gérer sans tout faire soi-même.
  - Given Mission admissible; When Déléguer; Then Responsable, échéance et résultat tracés; refus possible.
  - Dépendances : SC-F-D01, SC-F-I03; baseline : SC-FR-036.
- **SC-F-D03 — Mise en œuvre et suivi** [SLICE] · Agent public · Relier vote et résultat.
  - Given Décision adoptée; When Exécuter étapes; Then Avancement et blocages visibles; aucune dépense non autorisée.
  - Dépendances : SC-F-L02, SC-F-D02; baseline : SC-FR-015, SC-FR-036.
- **SC-F-D04 — Services, effectifs et procédures** [MVP] · Administration · Assurer la continuité.
  - Given Service avec capacité et demande; When Traiter dossiers; Then Délais et qualité suivent des ressources traçables.
  - Dépendances : SC-F-D03, SC-F-T01; baseline : SC-FR-042.

## Justice & Accountability
- **SC-F-J01 — Recours et contrôle de légalité** [MVP] · Contrôleur · Contester une décision.
  - Given Décision contestable; When Déposer recours; Then Autorité tranche; suspension selon pack.
  - Dépendances : SC-F-I02, SC-F-L02; baseline : SC-FR-013.
- **SC-F-J02 — Audit et reddition des comptes** [MVP] · Contrôleur · Vérifier les actes.
  - Given Écritures et actes disponibles; When Auditer; Then Constats sourcés et voies de réponse enregistrés.
  - Dépendances : SC-F-F01, SC-F-D03; baseline : SC-FR-013, SC-FR-039.
- **SC-F-J03 — Déclarations et conflits d'intérêts approfondis** [EXTENSION] · Élu · Gérer les obligations éthiques.
  - Given Règle déclarative applicable; When Déclarer un intérêt; Then Incompatibilité et conséquence procédurale motivées.
  - Dépendances : SC-F-J02, SC-F-C02; baseline : SC-FR-039.

## Public Finance & Taxation
- **SC-F-F01 — Comptes et écritures équilibrées** [SLICE] · Comptable · Respecter les ressources.
  - Given Transaction admissible; When Comptabiliser; Then Débits et crédits équilibrés; opération atomique.
  - Dépendances : SC-F-W01; baseline : SC-FR-014.
- **SC-F-F02 — Budget et autorisations de dépense** [SLICE] · Élu · Arbitrer le financement.
  - Given Budget voté; When Engager dépense; Then Crédit et compétence vérifiés; aucun dépassement.
  - Dépendances : SC-F-F01, SC-F-L02, SC-F-I02; baseline : SC-FR-015, SC-FR-042.
- **SC-F-F03 — Recettes fiscales simplifiées** [SLICE] · Administration · Financer les services.
  - Given Assiette et règle valides; When Traiter échéance; Then Recette rapprochée du compte débiteur.
  - Dépendances : SC-F-F01, SC-F-W03; baseline : SC-FR-015.
- **SC-F-F04 — Dette et remboursements** [MVP] · Exécutif · Gérer le long terme.
  - Given Emprunt autorisé; When Lever puis rembourser dette; Then Principal, intérêts et échéances réconciliés.
  - Dépendances : SC-F-F02, SC-F-F03; baseline : SC-FR-016.
- **SC-F-F05 — Marchés publics et contrats** [MVP] · Acheteur public · Relier budget et exécution.
  - Given Projet financé; When Attribuer marché; Then Engagement et livraison selon étapes autorisées.
  - Dépendances : SC-F-F02, SC-F-D03; baseline : SC-FR-022.

## Macroeconomics & Markets
- **SC-F-E01 — Marchés de biens et travail** [MVP] · Moteur · Simuler les arbitrages économiques.
  - Given Offres et demandes représentées; When Résoudre marché; Then Quantités, paiements et emplois cohérents.
  - Dépendances : SC-F-F01, SC-F-W02; baseline : SC-FR-017.
- **SC-F-E02 — Effets socio-économiques locaux** [SLICE] · Moteur · Rendre les choix visibles.
  - Given Politique financée et exécutée; When Avancer son délai; Then Indicateurs évoluent selon règle et cause enregistrée.
  - Dépendances : SC-F-F02, SC-F-A01; baseline : SC-FR-020.
- **SC-F-E03 — Indicateurs macro et agrégats** [MVP] · Économiste · Comprendre l'économie nationale.
  - Given Période clôturée; When Calculer indicateurs; Then Unités, sources et agrégats réconciliés.
  - Dépendances : SC-F-E01, SC-F-E04, SC-F-E05; baseline : SC-FR-020.

## Enterprises & Employment
- **SC-F-E04 — Production, coûts et emploi** [MVP] · Entreprise simulée · Créer une économie autonome.
  - Given Entreprise avec ressources et demande; When Produire et rémunérer; Then Intrants, production, emploi et comptes cohérents.
  - Dépendances : SC-F-E01, SC-F-F01; baseline : SC-FR-019.

## Population & Demographics
- **SC-F-E05 — Revenu et consommation** [MVP] · Ménage simulé · Rendre les politiques concrètes.
  - Given Ménage doté de revenus; When Consommer ou épargner; Then Budget et flux réconciliés.
  - Dépendances : SC-F-E01, SC-F-F01, SC-F-A01; baseline : SC-FR-018.
- **SC-F-A01 — Population synthétique et groupes** [SLICE] · Moteur · Représenter les habitants.
  - Given Données agrégées sourcées; When Générer population; Then Totaux et cohortes réconciliés.
  - Dépendances : SC-F-G02, SC-F-W01; baseline : SC-FR-024.
- **SC-F-A02 — Opinions et préférences simulées** [SLICE] · Moteur · Différencier les réactions.
  - Given Événement connu d'un groupe; When Actualiser opinion; Then Effet contextualisé et borné; pas de réaction universelle.
  - Dépendances : SC-F-A01, SC-F-W03; baseline : SC-FR-027.
- **SC-F-A03 — Démographie et mobilité** [MVP] · Moteur · Faire évoluer les territoires.
  - Given Période échue; When Traiter mouvements; Then Population finale égale initiale plus flux nets.
  - Dépendances : SC-F-A01, SC-F-W02; baseline : SC-FR-024.

## Banking & Monetary
- **SC-F-E06 — Crédit, dépôts et politique monétaire** [EXTENSION] · Banque simulée · Approfondir la finance.
  - Given Régime monétaire qualifié; When Octroyer crédit; Then Bilans et contraintes du régime respectés.
  - Dépendances : SC-F-E03, SC-F-F01; baseline : SC-FR-021.

## Diplomacy & Trade
- **SC-F-E07 — Chaînes d'approvisionnement et commerce externe** [EXTENSION] · Entreprise et État · Simuler les dépendances.
  - Given Partenaire et contrat disponibles; When Échanger biens; Then Stocks, paiements et flux externes concordent.
  - Dépendances : SC-F-E04, SC-F-G05; baseline : SC-FR-023.
- **SC-F-H01 — Relations entre États** [EXTENSION] · Exécutif · Étendre la géopolitique.
  - Given Deux États simulés; When Établir relation; Then Chaque État conserve son état et ses intérêts.
  - Dépendances : SC-F-G05, SC-F-L04; baseline : SC-FR-044.
- **SC-F-H02 — Traités et ratification** [EXTENSION] · Diplomate · Négocier sous contraintes.
  - Given Texte et autorités compétentes; When Négocier puis ratifier; Then Accord en vigueur seulement après procédure.
  - Dépendances : SC-F-H01, SC-F-I01; baseline : SC-FR-045.
- **SC-F-H03 — Organisations internationales** [EXTENSION] · Délégué · Modéliser la coopération.
  - Given Organisation et membres définis; When Tenir décision; Then Compétences et procédure de vote respectées.
  - Dépendances : SC-F-H02; baseline : SC-FR-046.

## Social Organizations
- **SC-F-O01 — Représentation et demandes collectives** [SLICE] · Association fictive · Introduire des intérêts distincts.
  - Given Organisation avec objectif; When Émettre demande; Then Demande indépendante du choix du joueur.
  - Dépendances : SC-F-C04, SC-F-A01; baseline : SC-FR-029.
- **SC-F-O02 — Mobilisations et négociations** [MVP] · Organisation · Créer des tensions sociales.
  - Given Situation et capacité admissibles; When Engager action collective; Then Initiative, coût et réponse tracés.
  - Dépendances : SC-F-O01, SC-F-C05; baseline : SC-FR-029.

## Media & Opinion
- **SC-F-M01 — Rapports et information imparfaite** [SLICE] · Joueur · Décider sans omniscience.
  - Given Faits et observations de plusieurs sources; When Lire rapports; Then Source, date et certitude visibles; savoir privé inaccessible.
  - Dépendances : SC-F-C04, SC-F-G03; baseline : SC-FR-030, SC-FR-035.
- **SC-F-M02 — Couverture et réactions médiatiques** [MVP] · Média fictif · Créer une société qui commente les actes.
  - Given Événement public; When Publier article simulé; Then Récit ancré dans faits accessibles et perspective identifiable.
  - Dépendances : SC-F-M01, SC-F-O01; baseline : SC-FR-030.

## Infrastructure & Public Services
- **SC-F-T01 — Services publics et besoins locaux** [SLICE] · Élu local · Donner un enjeu concret au mandat.
  - Given Service dégradé; When Consulter situation; Then Capacité, besoins et autorité responsable visibles.
  - Dépendances : SC-F-G04, SC-F-A01; baseline : SC-FR-042.
- **SC-F-T02 — Projet local et livraison différée** [SLICE] · Administration · Matérialiser les décisions.
  - Given Projet autorisé et financé; When Avancer étapes; Then Coûts, délais, réalisation et service rapprochés.
  - Dépendances : SC-F-T01, SC-F-F02, SC-F-D03; baseline : SC-FR-043.
- **SC-F-T03 — Portefeuille d'infrastructures** [MVP] · Exécutif · Arbitrer les investissements.
  - Given Plusieurs projets approuvés; When Planifier portefeuille; Then Capacité et budget commun respectés.
  - Dépendances : SC-F-T02, SC-F-F05; baseline : SC-FR-043.

## Career & Narrative
- **SC-F-K01 — Ambition politique et trajectoire ouverte** [SLICE] · Joueur · Définir son propre succès.
  - Given Personnage créé; When Choisir ambition; Then Objectif modifiable sans promotion obligatoire.
  - Dépendances : SC-F-C01, SC-F-P01; baseline : SC-FR-033.
- **SC-F-K02 — Progression, perte de mandat et reprise** [SLICE] · Joueur · Continuer après un revers.
  - Given Élection perdue ou candidature refusée; When Reprendre partie; Then Identité et historique persistent; actions adaptées au rôle.
  - Dépendances : SC-F-P10, SC-F-I03, SC-F-K01; baseline : SC-FR-033, SC-FR-034, SC-FR-037.
- **SC-F-K03 — Scènes interactives et choix contextuels** [SLICE] · Joueur · Créer des dilemmes humains.
  - Given Scène éligible; When Choisir réponse; Then Options selon contexte et compétence; refus viable.
  - Dépendances : SC-F-C05, SC-F-D01, SC-F-M01; baseline : SC-FR-036, SC-FR-038.
- **SC-F-K04 — Directeur narratif et storylets** [SLICE] · Moteur · Éviter l'histoire imposée.
  - Given Faits et initiatives disponibles; When Sélectionner scène; Then Préconditions, disponibilité, cadence et expiration respectées; calme possible.
  - Dépendances : SC-F-K03, SC-F-W03; baseline : SC-FR-038.
- **SC-F-K05 — Échecs partiels et alternatives** [SLICE] · Joueur · Transformer les revers en gameplay.
  - Given Demande refusée ou projet rejeté; When Choisir suite; Then Monde continue; alternative autorisée proposée.
  - Dépendances : SC-F-K02, SC-F-K03; baseline : SC-FR-037, SC-FR-038.
- **SC-F-K06 — Chronique et ramifications connues** [SLICE] · Joueur · Comprendre son histoire.
  - Given Décision et résultat enregistrés; When Consulter chronique; Then Événements connus et liens causaux visibles sans dévoiler l'avenir.
  - Dépendances : SC-F-K03, SC-F-W03; baseline : SC-FR-035, SC-FR-038.
- **SC-F-K07 — Réputation et influence hors mandat** [MVP] · Joueur · Conserver une trajectoire ouverte.
  - Given Personnage sans mandat; When Poursuivre activité autorisée; Then Relations et fonctions partisanes accessibles sans pouvoirs publics.
  - Dépendances : SC-F-K02, SC-F-C05, SC-F-P06; baseline : SC-FR-033, SC-FR-040.
- **SC-F-K08 — Dialogue génératif optionnel** [EXTENSION] · Joueur · Varier les formulations.
  - Given Contexte autorisé disponible; When Générer réplique; Then Texte ancré dans faits accessibles; aucune mutation; fallback hors ligne.
  - Dépendances : SC-F-K03, SC-F-K04; baseline : SC-FR-031.
- **SC-F-K09 — Bilan historique de carrière** [EXTENSION] · Joueur · Valoriser l'héritage politique.
  - Given Plusieurs mandats historiques; When Consulter bilan; Then Réformes, résultats et controverses reliés aux preuves simulées.
  - Dépendances : SC-F-K06, SC-F-K07; baseline : SC-FR-040.

## Environment & Crisis
- **SC-F-X01 — Incidents locaux autonomes** [SLICE] · Moteur · Créer des imprévus cohérents.
  - Given Situation locale et graine fixées; When Traiter incident; Then Événement indépendant du directeur; service et demande actualisés.
  - Dépendances : SC-F-W03, SC-F-T01; baseline : SC-FR-038, SC-FR-047.
- **SC-F-X02 — Crises environnementales et humanitaires** [EXTENSION] · Exécutif · Tester les décisions de long terme.
  - Given Scénario documenté; When Coordonner réponse; Then Effets et contraintes de ressources traçables.
  - Dépendances : SC-F-X01, SC-F-E03; baseline : SC-FR-047.

## Multiplayer & Persistence
- **SC-F-S01 — Sauvegarde et reprise versionnées** [SLICE] · Joueur · Protéger la carrière.
  - Given Partie active; When Sauvegarder et relancer; Then État restauré compatible; corruption détectée.
  - Dépendances : SC-F-W01, SC-F-W04; baseline : SC-FR-004.
- **SC-F-S02 — Import et export de sauvegarde** [SLICE] · Joueur · Rester propriétaire de la partie.
  - Given Sauvegarde compatible ou invalide; When Importer; Then État valide restauré ou refus sans écrasement.
  - Dépendances : SC-F-S01; baseline : SC-FR-050.
- **SC-F-S03 — Solo hors ligne** [SLICE] · Joueur · Jouer sans réseau obligatoire.
  - Given Installation complète; When Couper réseau; Then Fonctions solo incluses accessibles.
  - Dépendances : SC-F-S01; baseline : SC-FR-048.
- **SC-F-S04 — Synchronisation optionnelle** [EXTENSION] · Joueur · Reprendre sur un autre appareil.
  - Given Deux appareils avec sauvegardes; When Synchroniser; Then Conflit explicite; aucune perte silencieuse.
  - Dépendances : SC-F-S02; baseline : SC-FR-052.
- **SC-F-S05 — Éditeur de scénarios** [EXTENSION] · Auteur · Créer des départs alternatifs.
  - Given Brouillon de scénario; When Valider et exporter; Then Schéma compatible; erreurs expliquées.
  - Dépendances : SC-F-G02, SC-F-W01; baseline : SC-FR-053.
- **SC-F-S06 — Extensions déclaratives isolées** [EXTENSION] · Auteur · Étendre sans fragiliser le jeu.
  - Given Extension déclarative; When Charger; Then Validation et capacités bornées; pas de code arbitraire.
  - Dépendances : SC-F-S05; baseline : SC-FR-054.
- **SC-F-S07 — Multijoueur institutionnel** [EXTENSION] · Joueurs · Partager un monde.
  - Given Session et mandats distincts; When Soumettre commandes concurrentes; Then Autorité et ordre déterminés; aucune duplication.
  - Dépendances : SC-F-S01, SC-F-I03; baseline : SC-FR-055.

## Transversal UX
- **SC-F-U01 — Interface PC et Android adaptée** [SLICE] · Joueur · Jouer sans interface miniature.
  - Given Écran qualifié sur deux formats; When Parcourir tâches essentielles; Then Toutes actions accessibles avec navigation adaptée.
  - Dépendances : SC-F-D01, SC-F-K03; baseline : SC-FR-049.
- **SC-F-U02 — Localisation FR/EN** [SLICE] · Joueur · Rendre le jeu accessible.
  - Given Langue sélectionnée; When Changer langue; Then Textes et formats traduits sans changer les règles.
  - Dépendances : SC-F-U01; baseline : SC-FR-051.
- **SC-F-U03 — Mode pédagogique** [EXTENSION] · Enseignant · Explorer les institutions.
  - Given Scénario pédagogique validé; When Lancer séance; Then Objectifs et débrief distincts d'une prédiction réelle.
  - Dépendances : SC-F-G03, SC-F-K06; baseline : SC-FR-056.

## Arbitrages bloquants
Pays pilote et date, partis/personnages, création de parti dès première version ou plus tard selon pack, profil initial et profondeur du mandat local, économie initiale, durée/critères playtest, budget et capacité. Les anciennes P0 macro, dette, marchés, ménages et entreprises restent MVP mais hors tranche; les P1 narration, médias de base, organisations et services locaux sont proposés dans la tranche. Réconcilier la priorité historique SRS et les changements proposés en P07; reforecast après gel du périmètre. Aucun moteur produit nouveau. Les labs ne prouvent pas le plaisir. NFR restent des cibles non qualifiées.
