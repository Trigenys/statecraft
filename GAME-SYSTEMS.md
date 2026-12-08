# P06 — Game Systems Design v0.2
Issue #14. Règles candidates; source machine-readable game-rules.json. Ni spécification juridique d'un pays, ni architecture finale, ni code produit. Toutes élections et comportements ici fictifs. L'état canonique appartient aux realms P05.

## Horloge et ressources
Fenêtres d'agenda, phases agents/incidents, échéances métier, publication de faits, exposition d'information, sélection narrative. Ordre candidat : traiter échéances arrivées et effets propriétaires → décisions autonomes → engagements et résultats → projections et observations → scènes éligibles → commandes joueur à leur date valide. Aucun effet récursif arbitraire dans une phase; D01/A02 doivent préciser causalité, priorités simultanées et points de coupe.
Temps = capacité de créneaux; aptitude = accès aux options et qualité d'information, non pouvoir légal; disponibilité = contrainte locale; réputation = relations/souvenirs/contextes, pas monnaie magique. Argent personnel, partisan et public distincts. Autorité est une habilitation, non ressource consommable. Les engagements réservés ne sont pas des paiements. Pas de transferts gratuits, pas de perte de pouvoir juridique provoquée uniquement par une statistique. La difficulté ajuste aide, disponibilité initiale et complexité présentée, pas le droit.

## Registre des règles
### SC-GR-01 — Démarrage et country pack
Un seul pack qualifié et compatible; date, version et provenance figées à la création. Carte monde disponible même si seul le pilote est jouable; verrou de contenu distinct de l'interdiction juridique. La publication d'un nouveau pack est indépendante des parties existantes; aucun changement silencieux de leur version. Un pack de pays supplémentaire ne suppose pas une simulation simultanée des États.

**Échec / alternative :** Pack invalide: refuser avant création; aucun état partiel.

Realms : GT, WT. Features : SC-F-G01, SC-F-G02, SC-F-G03, SC-F-G04, SC-F-W01, SC-F-G05.

### SC-GR-02 — Identité et origine
Personnage sans mandat par défaut. Origines apportent avantages et contraintes distincts; identité stable; ressources personnelles, partisanes et publiques séparées. Trois réglages indépendants: situation de départ, complexité, assistance.

**Échec / alternative :** Aucune origine ne confère une fonction ni ne dispense d'une condition légale.

Realms : CA. Features : SC-F-C01, SC-F-C02, SC-F-C03.

### SC-GR-03 — Voies d'entrée
Adhésion, investiture, reconnaissance du parti et inscription au scrutin sont quatre procédures différentes. Voie indépendante seulement si pack le permet. Création de parti visible si disponible; sinon motif juridique ou contenu absent. Les sections, congrès et élections internes utilisent les statuts versionnés du parti; les factions ont leurs propres objectifs et fonctions. Les alliances supposent une décision de chaque organisation participante. Recettes et dépenses partisanes passent par les comptes distincts de PF.

**Échec / alternative :** Refus ou délai: dossier corrigible, autre voie admissible, activité politique ou prochaine échéance.

Realms : EP, CL. Features : SC-F-P01, SC-F-P02, SC-F-P03, SC-F-P04, SC-F-P05, SC-F-P08, SC-F-P06, SC-F-P07.

### SC-GR-04 — Campagne jouable
Après inscription et avant clôture, gérer un agenda de réunions publiques, débats fictifs, programme et obligations de campagne. Choix consomment temps ou ressources de campagne; autres candidats simulent leurs activités indépendamment. Les promesses sont des engagements narratifs datés, pas des lois. Aucun conseil de ciblage d'électeurs réels.

**Échec / alternative :** Action hors période ou financement non autorisé: refus sans dépenser; une campagne incomplète peut se terminer par une défaite. Capacité distincte à ajouter à P04.

Realms : EP, CA, PA. Features : SC-F-P08, SC-F-P09, SC-F-P10, SC-F-D01, SC-F-C04, SC-F-P12.

### SC-GR-05 — Scrutin et certification
Figer électorat et règles applicables au point de clôture; résultats calculés à partir des votes simulés puis certification selon procédure. Abstention, blancs, nuls et sièges selon pack. Pas de bonus du narrateur. Les scrutins régionaux et nationaux réutilisent le cycle de certification avec la procédure, la circonscription et la période propres à chaque office; pas de promotion automatique depuis une commune.

**Échec / alternative :** Résultat non certifié ne donne pas mandat; contestation ou report selon règle; perdant conserve identité.

Realms : EP, PD, CL. Features : SC-F-P09, SC-F-P10, SC-F-I03, SC-F-P11.

### SC-GR-06 — Mandat et fonctions
Les fonctions peuvent coexister seulement si compatibles. Mandat possède période, territoire et compétence; maire ou exécutif accessible uniquement par procédure du pack. Élu n'est pas nécessairement exécutif. Les nominations et remaniements nationaux suivent les compétences de l'autorité nommante, les incompatibilités et les procédures du régime; une composition annoncée ne remplace pas l'installation des mandats.

**Échec / alternative :** Fin du mandat retire pouvoirs au moment applicable; dossier et historique persistent.

Realms : CL, LG, CN. Features : SC-F-I01, SC-F-I02, SC-F-I03, SC-F-L01, SC-F-L03, SC-F-K02, SC-F-L04.

### SC-GR-07 — Délibération
Texte versionné, proposition recevable, amendement, vote puis adoption et entrée en vigueur distincts. NPC choisissent pour/contre/abstention selon leurs états; aucune compétence sociale ne remplace majorité ou autorité.

**Échec / alternative :** Rejet: aucun acte exécutoire; négocier un autre texte ou attendre la prochaine séance.

Realms : LG, CL. Features : SC-F-L01, SC-F-L02, SC-F-L05.

### SC-GR-08 — Budget et ressources
Comptes par propriétaire et devise. Appropriation autorise plafond; engagement réserve crédit; paiement rapproche obligation et engagement; livraison est un fait distinct. Écritures équilibrées. Aucun transfert entre argent personnel, parti et État sans opération admissible. Un marché public est attribué uniquement selon la procédure applicable; contrat, engagement, obligation, réception et paiement portent des références distinctes. Un contrat signé n'est ni un paiement ni une livraison.

**Échec / alternative :** Dépassement, fonds ou autorité absents: refuser atomiquement; annulation et remboursement par opérations explicites.

Realms : PF, LG, CL. Features : SC-F-F01, SC-F-F02, SC-F-F03, SC-F-F04, SC-F-F05.

### SC-GR-09 — Agenda et délégation
Tâches avec durée, échéance, responsable, disponibilité, préconditions et statut. Réserver créneau; collaborateur peut refuser; délégation ne transfère pas pouvoir non délégable. Ignorer une demande n'équivaut pas à la résoudre. Les services administratifs traitent des dossiers selon capacité, ressources et ordre de priorité explicable; les délais non tenus sont visibles et les dossiers restent ouverts ou expirent selon règle.

**Échec / alternative :** Conflit de créneau: proposer report ou autre agent admissible; expiration avec trace.

Realms : PA, CA, CL. Features : SC-F-D01, SC-F-D02, SC-F-D03, SC-F-D04.

### SC-GR-10 — Projets et services
Décision adoptée, financement autorisé, exécution et réception constituent des jalons séparés. Capacité change seulement après livraison vérifiée ou effet physique. Service = fonction capacité, demande et état, pas vote. Un portefeuille de projets partage les contraintes de budget et de capacité de réalisation; prioriser un projet ne crée pas de ressources supplémentaires et un report conserve les obligations existantes.

**Échec / alternative :** Retard, incident ou livraison refusée: tâche ouverte, effet négatif possible, pas de capacité fictive.

Realms : IP, PA, PF. Features : SC-F-T01, SC-F-T02, SC-F-D03, SC-F-F02, SC-F-T03.

### SC-GR-11 — Économie et opinion
Effets locaux portent unité, territoire, période et provenance. Population évolue par flux conservés; opinions répondent aux observations accessibles, pas à une popularité universelle. Les faits de référence ne sont pas des prédictions. Les flux de naissance, décès et mobilité sont agrégés par territoire et période; origine et destination sont rapprochées pour éviter création ou disparition de population par migration interne.

**Échec / alternative :** Pas de données fiables: afficher hypothèse/incertitude; ne pas inventer mesure réelle.

Realms : MM, PD, MO. Features : SC-F-E02, SC-F-A01, SC-F-A02, SC-F-M01, SC-F-A03.

### SC-GR-12 — Autonomie et mémoire
Chaque acteur nommé a objectifs, relations, disponibilité, connaissances, mémoire datée et intentions. Initiative validée par propriétaire; réactions liées au contexte. Aucun score d'amitié unique ne détermine tous les actes. Les organisations peuvent soumettre une demande, organiser une action collective ou négocier dans la simulation selon leur capacité et leurs décisions propres; aucune action du joueur ne commande directement leur adhésion.

**Échec / alternative :** Absence de connaissance ou compétence: intention inéligible; refus et changement de rôle conservés.

Realms : CA, SO, PA. Features : SC-F-C04, SC-F-C05, SC-F-C06, SC-F-O01, SC-F-D01, SC-F-O02.

### SC-GR-13 — Information et perspectives
Séparer fait canonique, observation, estimation, allégation et rumeur. Visibilité selon fonction et connaissance. Rapports contradictoires possibles, avec source/date; leur vérité n'est pas garantie par l'affichage.

**Échec / alternative :** Information privée non accessible: ne pas exposer dans narration, chronique ou interface normale.

Realms : MO, CA, PD. Features : SC-F-M01, SC-F-M02, SC-F-C05.

### SC-GR-14 — Directeur narratif
Filtrer storylets par faits commis, acteurs disponibles, connaissance, expiration; ordonner pertinence/urgence/variété, cadence bornée, calme possible. Variantes de texte sans mutation des faits. Incident produit par EC, vote par EP/LG. Un dialogue génératif facultatif ne modifie aucun fait ni garde métier. Ses entrées sont les informations accessibles à l'acteur et ses sorties restent des formulations; si indisponible ou invalide, utiliser les textes déclaratifs hors ligne.

**Échec / alternative :** Aucune scène admissible: continuer la simulation. Une option disparue au commit est refusée et expliquée.

Realms : CN, WT, CA. Features : SC-F-K03, SC-F-K04, SC-F-X01, SC-F-K08.

### SC-GR-15 — Choix, conséquences et échec
Actions contextualisées, silence/refus/report lorsqu'admissibles. Distinguer conséquence immédiate, obligation future et effet indirect. Historique ne révèle pas les branches inconnues. Refus n'est pas un game over.

**Échec / alternative :** Échec de nomination, vote ou projet ouvre une alternative autorisée; pas de récompense automatique à chaque choix.

Realms : CN, CA, PA. Features : SC-F-K03, SC-F-K05, SC-F-K06.

### SC-GR-16 — Carrière et ambition
Ambition modifiable; réussite locale, rôle partisan, opposition ou exercice national. Progression par conditions et opportunités, pas niveaux obligatoires. L'influence informelle ne donne pas de pouvoir légal.

**Échec / alternative :** Perte de mandat, démission ou exclusion: continuité, actions adaptées; retraite volontaire permet bilan sans imposer victoire présidentielle.

Realms : CN, CL, EP. Features : SC-F-K01, SC-F-K02, SC-F-K07, SC-F-K09.

### SC-GR-17 — Crises et temps
Horloge logique indépendante, pauses de lecture, événements urgents proposés sans sauter échéances; incident et impact distincts. Flux aléatoires séparés; rythme ajustable sans changer lois ni votes.

**Échec / alternative :** Incident sans scène possible; répétition bornée par règles de simulation, non par manipulation des faits.

Realms : EC, WT, IP. Features : SC-F-X01, SC-F-X02, SC-F-W02, SC-F-W03.

### SC-GR-18 — Sauvegarde et chronologie
Sauvegarder à point cohérent avec version du pack, état, échéances et connaissance. Rejeu même état, version, commandes et graine. Solo accessible hors ligne. Extensions différées : synchronisation avec conflit explicite et choix de résolution, jamais d'écrasement silencieux; éditeur et extensions déclaratives validés par schéma/version/capacités, sans code arbitraire; session multijoueur avec mandats distincts et ordre autoritatif des commandes, conflit/refus tracé. Modèles de synchronisation et de concurrence non spécifiés définitivement.

**Échec / alternative :** Incompatibilité/corruption: refus ou migration validée; préserver dernière sauvegarde valide.

Realms : SP, WT, CN. Features : SC-F-S01, SC-F-S02, SC-F-S03, SC-F-W04, SC-F-K06, SC-F-S04, SC-F-S05, SC-F-S06, SC-F-S07.

### SC-GR-19 — Expérience et progression utilisateur
Carte, agenda, scène, conseil, budget et chronologie accessibles PC/mobile, FR/EN, détails à la demande. Aide explique règle et motifs sans dévoiler secrets. Le mode éducatif facultatif expose objectifs et débrief, contexte et hypothèses; il n'assimile pas les résultats simulés à une prédiction ni à une recommandation politique réelle.

**Échec / alternative :** Action indisponible affiche motif; aucune interface ne contourne compétence.

Realms : UX, CN. Features : SC-F-U01, SC-F-U02, SC-F-G03, SC-F-K06, SC-F-U03.

### SC-GR-20 — Extensions économiques et internationales
Modèles de marché et bilans à qualifier séparément; quantités et règlements cohérents, accords ratifiés avant effet. Aucun chiffre d'équilibrage hérité des jeux concurrents.

**Échec / alternative :** Échec d'allocation/règlement: réservation libérée ou compensation traçable; pas de duplication.

Realms : MM, EE, BM, DT, PD, PF. Features : SC-F-E01, SC-F-E03, SC-F-E04, SC-F-E05, SC-F-E06, SC-F-E07, SC-F-H01, SC-F-H02, SC-F-H03.

### SC-GR-21 — Contrôle et responsabilité
Recours et audit utilisent preuve datée et procédure du pack. Jugement exécutoire produit remède; source propriétaire applique correction prospective ou écriture compensatoire.

**Échec / alternative :** Jugement non exécutoire: aucun effet automatique. Historique initial préservé.

Realms : JA, CL, LG, PF. Features : SC-F-J01, SC-F-J02, SC-F-J03, SC-F-I04.

## États et transitions
### SM-01 — Affiliation (EP)
Initial : NONE. États : NONE, REQUESTED, MEMBER, REFUSED, EXITED.
- NONE → REQUESTED : Demande admissible.
- REQUESTED → MEMBER : Admission statutaire.
- REQUESTED → REFUSED : Refus motivé.
- REFUSED → REQUESTED : Nouvelle demande permise.
- MEMBER → EXITED : Démission ou exclusion selon statuts.
- EXITED → REQUESTED : Nouvelle voie admissible.

### SM-02 — Candidature (EP)
Initial : DRAFT. États : DRAFT, SUBMITTED, REGISTERED, REJECTED, WITHDRAWN, CLOSED.
- DRAFT → SUBMITTED : Dossier avant échéance.
- SUBMITTED → REGISTERED : Conditions et voie validées.
- SUBMITTED → REJECTED : Condition manquante.
- REJECTED → DRAFT : Correction encore permise.
- REGISTERED → WITHDRAWN : Retrait autorisé.
- REGISTERED → CLOSED : Clôture du scrutin.

### SM-03 — Scrutin (EP)
Initial : SCHEDULED. États : SCHEDULED, OPEN, CLOSED, COUNTED, CERTIFIED, DISPUTED, CANCELLED.
- SCHEDULED → OPEN : Date et procédure.
- OPEN → CLOSED : Clôture.
- CLOSED → COUNTED : Dépouillement.
- COUNTED → CERTIFIED : Certification applicable.
- COUNTED → DISPUTED : Contestation recevable.
- DISPUTED → COUNTED : Nouveau dépouillement autorisé.
- DISPUTED → CANCELLED : Annulation autorisée.
- CERTIFIED → DISPUTED : Recours applicable sans effacer résultat initial.

### SM-04 — Mandat (CL)
Initial : PENDING. États : PENDING, ACTIVE, SUSPENDED, ENDED.
- PENDING → ACTIVE : Installation légale.
- PENDING → ENDED : Installation impossible.
- ACTIVE → SUSPENDED : Suspension autorisée.
- SUSPENDED → ACTIVE : Levée applicable.
- ACTIVE → ENDED : Terme ou cessation légale.
- SUSPENDED → ENDED : Cessation légale.

### SM-05 — Acte délibératif (LG)
Initial : DRAFT. États : DRAFT, SUBMITTED, DELIBERATION, ADOPTED, REJECTED, EFFECTIVE, WITHDRAWN.
- DRAFT → SUBMITTED : Recevabilité.
- SUBMITTED → DELIBERATION : Inscription à ordre du jour.
- DELIBERATION → DELIBERATION : Amendement versionné.
- DELIBERATION → ADOPTED : Majorité requise.
- DELIBERATION → REJECTED : Seuil non atteint.
- DELIBERATION → WITHDRAWN : Retrait permis.
- ADOPTED → EFFECTIVE : Promulgation et date applicables.

### SM-06 — Engagement budgétaire (PF)
Initial : REQUESTED. États : REQUESTED, RESERVED, REJECTED, PARTLY_PAID, SETTLED, CANCELLED.
- REQUESTED → RESERVED : Crédit et autorité.
- REQUESTED → REJECTED : Refus atomique.
- RESERVED → PARTLY_PAID : Paiement partiel.
- PARTLY_PAID → PARTLY_PAID : Paiement partiel valide.
- RESERVED → SETTLED : Règlement total.
- PARTLY_PAID → SETTLED : Solde réglé.
- RESERVED → CANCELLED : Libération autorisée.
- PARTLY_PAID → CANCELLED : Annulation du reliquat uniquement.

### SM-07 — Tâche et délégation (PA)
Initial : OPEN. États : OPEN, OFFERED, ASSIGNED, RUNNING, BLOCKED, DONE, EXPIRED, CANCELLED.
- OPEN → OFFERED : Proposition.
- OFFERED → OPEN : Refus du collaborateur.
- OFFERED → ASSIGNED : Acceptation et créneau.
- ASSIGNED → RUNNING : Début autorisé.
- RUNNING → BLOCKED : Obstacle.
- BLOCKED → RUNNING : Reprise.
- RUNNING → DONE : Résultat vérifié.
- OPEN → EXPIRED : Échéance.
- OFFERED → EXPIRED : Échéance.
- ASSIGNED → CANCELLED : Annulation autorisée.
- BLOCKED → CANCELLED : Annulation autorisée.

### SM-08 — Projet physique (IP)
Initial : PROPOSED. États : PROPOSED, AUTHORIZED, EXECUTING, DELAYED, RECEIVED, REJECTED, CANCELLED.
- PROPOSED → AUTHORIZED : Acte et financement.
- PROPOSED → REJECTED : Refus.
- AUTHORIZED → EXECUTING : Ordre de service.
- EXECUTING → DELAYED : Obstacle.
- DELAYED → EXECUTING : Reprise.
- EXECUTING → RECEIVED : Livraison vérifiée.
- EXECUTING → CANCELLED : Arrêt légal.
- DELAYED → CANCELLED : Arrêt légal.

### SM-09 — Scène narrative (CN)
Initial : CANDIDATE. États : CANDIDATE, PRESENTED, CHOICE_PENDING, RESOLVED, EXPIRED, WITHDRAWN.
- CANDIDATE → PRESENTED : Préconditions et budget narratif.
- CANDIDATE → EXPIRED : Échéance.
- PRESENTED → CHOICE_PENDING : Choix soumis au propriétaire.
- PRESENTED → EXPIRED : Échéance ou refus sans commande.
- CHOICE_PENDING → RESOLVED : Résultat métier reçu, succès ou refus.
- PRESENTED → WITHDRAWN : Précondition disparue.

### SM-10 — Sauvegarde (SP)
Initial : REQUESTED. États : REQUESTED, CAPTURED, VALIDATED, PUBLISHED, REJECTED.
- REQUESTED → CAPTURED : Point de coupe cohérent.
- CAPTURED → VALIDATED : Intégrité et compatibilité.
- CAPTURED → REJECTED : Validation échouée.
- VALIDATED → PUBLISHED : Publication atomique.
- VALIDATED → REJECTED : Écriture échouée.

Une transition absente est interdite dans ce modèle candidat; les transitions légales dépendantes du pays restent à compléter. D01 doit préciser gardes, commandes, événements, idempotence, concurrence et corrections. Ces graphes ne prouvent pas la faisabilité des gardes.

## Parcours bout en bout
### SC-GJ-01 — Première partie
Carte → pack validé → briefing → personnage → ambition.
Alternative : Pack verrouillé ou incompatible. Conséquence : Retour carte sans création partielle.
Règles : SC-GR-01, SC-GR-02, SC-GR-19.

### SC-GJ-02 — Adhésion à un parti
Choisir formation → solliciter admission → accepter activité interne.
Alternative : Admission refusée. Conséquence : Autre parti, indépendant si permis, ou nouvelle demande.
Règles : SC-GR-02, SC-GR-03, SC-GR-12.

### SC-GJ-03 — Fonder un parti
Consulter disponibilité → constituer dossier → reconnaissance → activité.
Alternative : Reconnaissance non acquise ou fonctionnalité absente. Conséquence : Aucun parti actif prématuré; choisir voie disponible.
Règles : SC-GR-03, SC-GR-08, SC-GR-16.

### SC-GJ-04 — Candidature et campagne
Dossier → inscription → agenda de campagne → clôture → certification.
Alternative : Refus de dossier ou échéance manquée. Conséquence : Correction si délai; prochaine élection; aucune dépense illicite.
Règles : SC-GR-03, SC-GR-04, SC-GR-05, SC-GR-09.

### SC-GJ-05 — Première victoire
Résultat certifié → installation → conseil → compétences.
Alternative : Résultat contesté ou installation refusée. Conséquence : Attente procédure; pas de pouvoir prématuré.
Règles : SC-GR-05, SC-GR-06, SC-GR-16.

### SC-GJ-06 — Première défaite
Résultat non élu → bilan → activité partisane ou civique → prochaine possibilité.
Alternative : Exclusion du parti après scrutin. Conséquence : Reprise hors parti si admissible, sans reset.
Règles : SC-GR-05, SC-GR-06, SC-GR-15, SC-GR-16.

### SC-GJ-07 — Coalition et délibération
Proposition → amendement → votes autonomes → adoption.
Alternative : Majorité non atteinte. Conséquence : Projet rejeté sans acte; nouvelle proposition distincte.
Règles : SC-GR-06, SC-GR-07, SC-GR-12.

### SC-GJ-08 — Projet municipal
Acte → crédit → engagement → tâche → paiement → réception → effet local.
Alternative : Crédit insuffisant ou livraison refusée. Conséquence : Aucune dépense non autorisée, aucune capacité fictive; dossier bloqué ou reprise.
Règles : SC-GR-07, SC-GR-08, SC-GR-09, SC-GR-10, SC-GR-11.

### SC-GJ-09 — Agenda en tension
Deux tâches concurrentes → délégation → acceptation → résultat et souvenir.
Alternative : Collaborateur refuse ou créneau indisponible. Conséquence : Report, autre personne ou expiration tracée.
Règles : SC-GR-09, SC-GR-12, SC-GR-15.

### SC-GJ-10 — Retour d'un ancien allié
Souvenir → initiative → scène éligible → décision → mémoire mise à jour.
Alternative : Acteur absent ou information inconnue. Conséquence : Autre scène ou calme, aucune révélation arbitraire.
Règles : SC-GR-12, SC-GR-13, SC-GR-14, SC-GR-15.

### SC-GJ-11 — Crise sans script
Incident autonome → effet physique → demande → scène si pertinente → réponse.
Alternative : Aucune scène disponible. Conséquence : Incident et état continuent indépendamment.
Règles : SC-GR-10, SC-GR-14, SC-GR-17.

### SC-GJ-12 — Contrôle des comptes
Audit → preuve → jugement → correction propriétaire.
Alternative : Recours irrecevable ou jugement non exécutoire. Conséquence : Pas de correction; preuve conservée.
Règles : SC-GR-08, SC-GR-13, SC-GR-21.

### SC-GJ-13 — Reprise d'une sauvegarde
Capture cohérente → interruption → reprise → mêmes échéances et mémoire.
Alternative : Fichier corrompu ou version inconnue. Conséquence : Refus; dernière sauvegarde valide préservée.
Règles : SC-GR-01, SC-GR-12, SC-GR-18.

### SC-GJ-14 — Réorientation de carrière
Fin de mandat → nouvelle ambition → responsabilité interne → autre candidature.
Alternative : Fonction inaccessible ou incompatibilité. Conséquence : Activité alternative; aucun pouvoir sans mandat.
Règles : SC-GR-06, SC-GR-15, SC-GR-16.

### SC-GJ-15 — Économie réactive MVP
Offres/demandes → allocation → règlement → livraison → indicateurs.
Alternative : Paiement refusé. Conséquence : Pas de livraison confirmée; réservation libérée ou reprise.
Règles : SC-GR-08, SC-GR-11, SC-GR-20.

### SC-GJ-16 — Scène contradictoire
Deux rapports divergents → consulter sources → choix → résultat propriétaire.
Alternative : Rapport secret ou périmé. Conséquence : Ne pas dévoiler; proposer information accessible ou report.
Règles : SC-GR-12, SC-GR-13, SC-GR-14, SC-GR-15.

## Paramètres et limites
- PAR-01 Temps disponible par fenêtre : 3 créneaux / semaine simulée [FIXTURE] — Agenda; tester 2/3/4; pas échelle universelle
- PAR-02 Cadence narrative : max 1 scène principale / fenêtre [FIXTURE] — Tester calme, 1, 2; LAB03 mensuel non généralisé
- PAR-03 Cooldown personnage : 2 fenêtres [FIXTURE] — Tester 1/2/4, exception urgente motivée
- PAR-04 Durée demande ordinaire : 3 fenêtres [FIXTURE] — Urgence et échéance légale distinctes
- PAR-05 Aptitude : 0–100 [HYPOTHESIS] — Échelle UI candidate; aucun bonus garanti sur votes
- PAR-06 Budget Valmont : 6 unités fictives [FIXTURE] — Ne pas utiliser comme valeur nationale
- PAR-07 Conseil Valmont : 3 votants, majorité 2 [FIXTURE] — Uniquement LAB01; remplacer par procédure pack
- PAR-08 Temps playtest slice : 15–30 minutes [TARGET] — Mesure Q01, pas durée constatée; ancien 30–60 à arbitrer
- PAR-09 Taille agents MVP : 10 000 agents représentatifs [TARGET] — R03/Q03; appareil et workload à fixer
- PAR-10 Nombre de pays : 1 pilote puis objectif 1/continent habité [HYPOTHESIS] — 6 pays si Amériques distinctes, aucun pack qualifié
- PAR-11 Économie locale : montants entiers par unité monétaire minimale [HYPOTHESIS] — D03/D05 doivent qualifier devise, précision, agrégats
- PAR-12 Initialisation de carrière : citoyen sans mandat [PROPOSAL] — Origines et difficulté indépendantes; mode mandat initial à arbitrer
Les valeurs des fixtures ne sont jamais des paramètres empiriques de pays. R03/F01/Q01 doivent expérimenter et justifier valeurs et seuils. Pas d'affirmation que le jeu est amusant.

## Écarts et décisions avant P07
- **P06-GAP-01 — Campagne électorale explicite** (BLOCKING_SLICE) : Catalogue réconcilié : SC-F-P12 attribuée à EP; clôture de campagne préalable au scrutin. Test et règles du country pack à qualifier, pas de campagne réelle.
- **P06-GAP-02 — Distinguer mandat local délibérant et exécutif** (BLOCKING_SLICE) : Affiner scénarios d'autorité et chemins alternatifs; pas de maire garanti après victoire.
- **P06-GAP-03 — Création de parti au lancement** (SCOPE_DECISION) : P04 place création en MVP; utilisateur veut option selon pack. Décider présence slice ou verrou explicite de contenu; aucun droit réel inventé.
- **P06-GAP-04 — Comptes personnels et de campagne distincts** (BLOCKING_SLICE) : P04 finance parti MVP; minima de règlement campagne nécessaires si argent utilisé en slice. D01 décomposer; alternative slice temps seul.
- **P06-GAP-05 — Cadence et éligibilité narrative** (BLOCKING_SLICE) : LAB03 simplifié; préciser urgences, invalidation entre affichage et commit, attente sans blocage et répétition.
- **P06-GAP-06 — Country pack, contenu et droits** (BLOCKING_RELEASE) : Choisir pilote/date, sources exhaustives, acteurs/partis réels ou fictifs; validation pays obligatoire, aucune règle nationale acquise.
- **P06-GAP-07 — Tranche de 51 capacités** (SCOPE_DECISION) : Découper depth minimal vs complet; 51 candidats trop larges pour prétendre au 15–30 min; revoir parcours critique, capacité et coûts.
- **P06-GAP-08 — Qualification humaine** (BLOCKING_ACCEPTANCE) : Labs testent règles seulement; Q01 et F01 à exécuter. Ne pas considérer le plaisir prouvé.
SC-F-P12 est intégré au catalogue de design par réconciliation P07; sa qualification reste ouverte. Les 89 features du socle ont désormais au moins un lien de règle; cette couverture structurelle ne remplace pas les spécifications approfondies des extensions ni leurs tests. P04/P05 restent sources candidates et non écrasées. Aucun MCD/MLD ni développement produit engagé.
