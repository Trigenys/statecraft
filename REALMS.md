# Statecraft — REALMS v0.2
P05 · #13 · CANDIDAT POUR REVUE · 2026-12-08
Baseline P04 : e1ad9b6781efdcaeffdfd83319d268052d514e31, features.json blob cad2fc5fa97f23258f77fb1db0230e3fd4c4dca0. 20 contextes initiaux conservés et explicitement disposés, plus UX transverse. Ce sont des frontières métier candidates, pas des microservices. Aucun propriétaire humain affecté par défaut. P04 non accepté; P05 anticipé, aucun passage G1. Les labels de concepts sont un inventaire de responsabilités, pas un nombre de tables ni un MCD.

## Principes
- Propriétaire métier unique par fait autoritatif. Un consommateur lit une projection ou soumet une intention, jamais un changement direct du modèle d'un autre realm.
- CL détient l'habilitation et les mandats; EP certifie le scrutin; LG possède la procédure et les actes; PF détient les écritures. CN ne fabrique pas ces faits.
- GT fournit un pack de références réelles datées; chaque realm possède ensuite ses états simulés. Le choix du pays pilote et des acteurs reste ouvert.
- CA possède les individus nommés et leurs relations; PD possède les populations et ménages représentatifs, avec lien d'identité/pondération à établir D01/D02 pour éviter le double comptage. MO possède l'information et sa provenance, pas l'opinion réelle des acteurs.
- Contrats READ = projection pure (flèche producteur→lecteur); COMMAND = demande source→propriétaire; EVENT = notification de fait commis source→consommateur. Les vues peuvent être combinées par UX; aucune mutation par une vue. Pas d'appel mutateur récursif. Ordre des phases, isolation, atomicité interdomaines, idempotence et compensation à qualifier en D01/D05/A02. Les contrats sont candidats, pas des schémas API figés.

## WT — World & Time
Type : supporting. Responsable logique : module WT (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Contexte de partie, horloge logique, graine et plan des échéances.

**Concepts détenus :** WorldId, ScenarioVersionRef, Tick, ScheduledEvent, RandomStreamKey.

**Invariant :** Aucun événement dû perdu ni exécuté deux fois; ordre canonique et temps monotone.

**Hors frontière :** Ne décide ni scrutin, ni dépense, ni récit.

**Disposition :** Orchestrateur des phases; exécution headless.

Fonctionnalités (4) : SC-F-W01, SC-F-W02, SC-F-W03, SC-F-W04.

## GT — Geography & Territories
Type : supporting. Responsable logique : module GT (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Catalogue des pays, contenu de référence et découpage territorial.

**Concepts détenus :** CountryPackManifest, Territory, BoundaryVersion, ConstituencyRef, ReferenceDataset.

**Invariant :** Pack daté et versionné, références territoriales valides; données réelles séparées des états simulés.

**Hors frontière :** Ne possède pas règles électorales ni données démographiques courantes.

**Disposition :** Carte, sélection et briefing composé de projections.

Fonctionnalités (5) : SC-F-G01, SC-F-G02, SC-F-G03, SC-F-G04, SC-F-G05.

## PD — Population & Demographics
Type : core. Responsable logique : module PD (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Effectifs, cohortes, ménages représentatifs et préférences électorales simulées.

**Concepts détenus :** Cohort, Household, DemographicFlow, Preference, OpinionObservation.

**Invariant :** Totaux conservés par flux; opinion bornée et liée à une information accessible.

**Hors frontière :** Ne possède ni résultat de scrutin ni solde comptable ni média.

**Disposition :** Population de référence agrégée, pas de personnes réelles ciblées.

Fonctionnalités (4) : SC-F-E05, SC-F-A01, SC-F-A02, SC-F-A03.

## CA — Character & Agent
Type : core. Responsable logique : module CA (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Identité des personnages nommés, objectifs, aptitudes, disponibilité, mémoire et relations.

**Concepts détenus :** Character, Goal, Skill, Relationship, Memory, AgentIntent.

**Invariant :** Identité persistante; souvenir daté et sourcé; décision limitée par connaissance et disponibilité.

**Hors frontière :** Ne confère aucun mandat; ne crée ni loi ni résultat légal.

**Disposition :** NPC autonomes; intention distincte d'action exécutée.

Fonctionnalités (6) : SC-F-C01, SC-F-C02, SC-F-C03, SC-F-C04, SC-F-C05, SC-F-C06.

## CL — Constitutional & Legal
Type : core. Responsable logique : module CL (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Régime applicable, habilitations, offices, mandats et incompatibilités.

**Concepts détenus :** RuleVersion, OfficeDefinition, Mandate, Jurisdiction, AuthorityDecision.

**Invariant :** Toute compétence a une source et un intervalle; aucune habilitation après expiration.

**Hors frontière :** Ne possède pas élections, votes parlementaires ni jugements.

**Disposition :** Autorité unique de référence pour validation juridique.

Fonctionnalités (4) : SC-F-I01, SC-F-I02, SC-F-I03, SC-F-I04.

## EP — Elections & Parties
Type : core. Responsable logique : module EP (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Organisations partisanes, adhésions, investitures, inscriptions et scrutins.

**Concepts détenus :** Party, Membership, Nomination, Candidacy, Election, Ballot, CertifiedResult.

**Invariant :** Une candidature suit la voie légale applicable; scrutin clos et certifié immuable; sièges conformes au pack.

**Hors frontière :** Ne confère pas directement de mandat; ne possède pas opinion courante.

**Disposition :** Séparer sous-modèles partis et élections dès D01; pas de ciblage réel.

Fonctionnalités (12) : SC-F-P01, SC-F-P02, SC-F-P03, SC-F-P04, SC-F-P05, SC-F-P06, SC-F-P07, SC-F-P08, SC-F-P09, SC-F-P10, SC-F-P11, SC-F-P12.

## LG — Legislature & Government
Type : core. Responsable logique : module LG (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Conseils, assemblées, délibérations, lois, composition gouvernementale et décisions exécutives.

**Concepts détenus :** Assembly, Session, Bill, Amendment, Vote, EnactedAct, GovernmentComposition.

**Invariant :** Procédure et majorité conformes; texte rejeté sans effet; aucun double office implicite.

**Hors frontière :** Ne modifie ni constitution autoritative ni comptes; composition référence mandats CL.

**Disposition :** Parlement et exécutif sous-modèles distincts.

Fonctionnalités (5) : SC-F-L01, SC-F-L02, SC-F-L03, SC-F-L04, SC-F-L05.

## PA — Public Administration
Type : supporting. Responsable logique : module PA (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Agenda, dossiers, capacité administrative, délégation et suivi opérationnel.

**Concepts détenus :** Agenda, Task, Delegation, Case, ExecutionPlan, TaskOutcome.

**Invariant :** Responsable et échéance uniques par tâche; refus et report traçables; pas d'exécution hors compétence.

**Hors frontière :** Ne crée pas de crédit budgétaire ni de livraison d'actif fictive.

**Disposition :** Orchestration des missions, pas de gestion universelle des ressources.

Fonctionnalités (4) : SC-F-D01, SC-F-D02, SC-F-D03, SC-F-D04.

## JA — Justice & Accountability
Type : core. Responsable logique : module JA (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Recours, audits, jugements et remèdes institutionnels.

**Concepts détenus :** CaseFile, EvidenceRef, AuditFinding, Judgment, Remedy.

**Invariant :** Jugement motivé par procédure et version; preuve intacte; aucune réécriture rétroactive.

**Hors frontière :** Ne réécrit pas les résultats, mandats, écritures ou actes des autres realms.

**Disposition :** Remède exécutable par l'autorité propriétaire selon le pack.

Fonctionnalités (3) : SC-F-J01, SC-F-J02, SC-F-J03.

## PF — Public Finance & Taxation
Type : core. Responsable logique : module PF (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Grand livre de simulation, comptes publics et privés de règlement, budgets, fiscalité, dette publique et engagement.

**Concepts détenus :** Account, JournalEntry, Posting, Appropriation, Commitment, TaxAssessment, PublicDebt.

**Invariant :** Écritures équilibrées par devise, crédit disponible, idempotence; corrections par contrepassation.

**Hors frontière :** Ne décide pas d'éligibilité légale, de production ni de contrat bancaire; contrat distinct du mouvement d'argent.

**Disposition :** Un seul registre monétaire autoritatif pour éviter doubles soldes; sous-domaine comptable générique à revoir D01.

Fonctionnalités (5) : SC-F-F01, SC-F-F02, SC-F-F03, SC-F-F04, SC-F-F05.

## MM — Macroeconomics & Markets
Type : core. Responsable logique : module MM (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Offres et demandes agrégées, prix, allocations de marché, indicateurs macro et effets locaux.

**Concepts détenus :** Market, Order, ClearingResult, PriceObservation, EconomicIndicator, PolicyImpact.

**Invariant :** Quantités cohérentes; agrégats réconciliables; unités et période explicites.

**Hors frontière :** Ne possède ni travailleurs individuels ni écritures monétaires ni stock entreprise.

**Disposition :** Modèle simplifié avant marchés complets.

Fonctionnalités (3) : SC-F-E01, SC-F-E02, SC-F-E03.

## EE — Enterprises & Employment
Type : core. Responsable logique : module EE (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Unités productives, stocks, capacités, production et contrats d'emploi.

**Concepts détenus :** Enterprise, Inventory, ProductionBatch, EmploymentContract, WageObligation.

**Invariant :** Stocks non négatifs; intrants consommés; obligations liées à capacité et période.

**Hors frontière :** Ne possède pas personnes/cohortes ni soldes de règlement.

**Disposition :** Emploi référence ménage/character; éviter double comptage.

Fonctionnalités (1) : SC-F-E04.

## BM — Banking & Monetary
Type : extension. Responsable logique : module BM (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Contrats financiers et paramètres du régime monétaire.

**Concepts détenus :** Bank, CreditContract, DepositLiabilityRef, MonetaryPolicy, SettlementInstruction.

**Invariant :** Passifs et actifs réconciliés au grand livre; émission conforme au régime.

**Hors frontière :** Ne maintient pas un second registre des soldes ni dette publique en parallèle.

**Disposition :** Extension, choix de modèle centralisé ou bilans sectoriels en D01/R03.

Fonctionnalités (1) : SC-F-E06.

## IP — Infrastructure & Public Services
Type : core. Responsable logique : module IP (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Équipements, capacité de service, besoins mesurés et projets physiques.

**Concepts détenus :** PublicAsset, ServiceCapacity, DemandEstimate, InfrastructureProject, DeliveryMilestone.

**Invariant :** Actif livré seulement après preuves d'exécution; capacité bornée; pas de dépenses propres.

**Hors frontière :** Ne possède pas les écritures ni l'agenda administratif.

**Disposition :** Service physique et qualité; PA gère dossiers et missions.

Fonctionnalités (3) : SC-F-T01, SC-F-T02, SC-F-T03.

## MO — Media & Opinion
Type : core. Responsable logique : module MO (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Publications, observations, sources, accès à l'information et incertitude.

**Concepts détenus :** Publication, InformationClaim, SourceRef, AccessGrant, ReportProjection.

**Invariant :** Date et provenance; accès selon connaissance, absence de fuite d'informations cachées.

**Hors frontière :** Ne possède pas vérité autoritative des autres domaines ni opinion effective de PD ou CA.

**Disposition :** Nom historique conservé; sous-titre proposé Médias & information; opinion PD/CA.

Fonctionnalités (2) : SC-F-M01, SC-F-M02.

## SO — Social Organizations
Type : core. Responsable logique : module SO (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Associations, syndicats, intérêts collectifs et demandes organisationnelles.

**Concepts détenus :** Organization, MembershipRef, CollectiveDemand, OrganizationDecision.

**Invariant :** Initiative attribuée à une organisation; coûts et capacité traçables.

**Hors frontière :** Ne possède pas parti électoral ni individu, ni opinion des cohortes.

**Disposition :** Organisations non partisanes; EP possède les partis.

Fonctionnalités (2) : SC-F-O01, SC-F-O02.

## DT — Diplomacy & Trade
Type : extension. Responsable logique : module DT (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Relations interétatiques, traités, échanges transfrontaliers et organisations internationales.

**Concepts détenus :** StateRelation, Treaty, Ratification, CrossBorderContract, InternationalOrganization.

**Invariant :** Accord en vigueur selon ratifications; flux physiques et financiers rapprochés.

**Hors frontière :** Ne possède pas droit national, grand livre, stocks entreprise ni marché intérieur.

**Disposition :** Les autres pays jouables ne signifient pas simulation simultanée.

Fonctionnalités (4) : SC-F-E07, SC-F-H01, SC-F-H02, SC-F-H03.

## EC — Environment & Crisis
Type : core. Responsable logique : module EC (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Incidents physiques exogènes, dangers et état des crises.

**Concepts détenus :** Incident, Hazard, CrisisState, ResponseNeed.

**Invariant :** Occurrence datée, cause ou graine sourcée; aucun incident inventé par le narrateur.

**Hors frontière :** Ne détruit pas directement un actif IP ou un compte PF; effet appliqué par propriétaire.

**Disposition :** Incident local minimal puis crises avancées.

Fonctionnalités (2) : SC-F-X01, SC-F-X02.

## CN — Career & Narrative
Type : core. Responsable logique : module CN (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Ambitions du joueur, arcs narratifs, sélection de scènes et chronique de faits connus.

**Concepts détenus :** CareerGoal, StoryletTemplate, SceneInstance, ChoiceProposal, ChronicleEntry.

**Invariant :** Scène éligible liée à des faits; choix délégué à son domaine; aucune divulgation du futur ou mutation métier arbitraire.

**Hors frontière :** Ne possède pas identité, mandat, opinion, finances ou résultat d'élection.

**Disposition :** Directeur narratif et carrière sous-modèles distincts.

Fonctionnalités (9) : SC-F-K01, SC-F-K02, SC-F-K03, SC-F-K04, SC-F-K05, SC-F-K06, SC-F-K07, SC-F-K08, SC-F-K09.

## SP — Multiplayer & Persistence
Type : technical. Responsable logique : module SP (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Enveloppes de sauvegarde, version, intégrité, reprise, orchestration de session.

**Concepts détenus :** SaveEnvelope, SnapshotRef, MigrationRecord, SessionRef, ReplayManifest.

**Invariant :** Sauvegarde cohérente au point de coupe; validation avant remplacement; version compatible.

**Hors frontière :** Ne devient pas source métier de chaque entité; aucune règle politique dans le codec.

**Disposition :** Conserver comme groupe technique; multijoueur séparé si extension qualifiée.

Fonctionnalités (7) : SC-F-S01, SC-F-S02, SC-F-S03, SC-F-S04, SC-F-S05, SC-F-S06, SC-F-S07.

## UX — Transversal UX
Type : transversal. Responsable logique : module UX (rôle métier proposé, responsable humain à attribuer).

**Responsabilité :** Navigation, localisation, accessibilité et composition des vues.

**Concepts détenus :** ViewState, Locale, PresentationPreference.

**Invariant :** Aucune mutation directe de domaine; mêmes commandes et règles PC/mobile.

**Hors frontière :** Ne possède aucun fait métier; ne contourne pas autorité.

**Disposition :** Hors inventaire des 20 realms initiaux.

Fonctionnalités (3) : SC-F-U01, SC-F-U02, SC-F-U03.

## Interactions et boucles
- **INIT** : Lecture de références immuables au démarrage. Aucun retour modifiant la source de référence.
- **TIME** : WT distribue une phase ou échéance; réponse enregistrée et événements mis en file. Pas de récursion dans le même tick.
- **AUTH** : Lecture pure sur version de règles/mandat, horodatée. Revérification avant commit; aucun rappel synchrone vers appelant.
- **IDENT** : Projection d'identité/disponibilité lue; réservation et validation à arbitrer D01. Pas de mutation de CA par consommateur.
- **POL** : Boucle opinions → scrutin → mandat → décisions → effets → opinions. Scrutin fige sa photographie; effets réinjectés uniquement après commit et à une phase ultérieure, jamais dans le scrutin clos.
- **GOV** : Boucle acte → crédit → tâche → demande de paiement → livraison → besoin. Commandes indépendantes validées, aucun appel mutateur imbriqué. Corrélation par actId/commitmentId/taskId; échec durable et reprise explicite.
- **ECON** : Boucle offres/demandes → allocation → règlement → confirmation → nouvelles offres. Réservation avant paiement, état de règlement et compensation à définir D01/D05; flux monétaires uniques, pas de règlement récursif.
- **SOC** : Initiatives, observations et mémoire → nouveaux objectifs. Une initiative produit un fait daté, une réponse à la phase suivante; exposition et consentement selon jeu.
- **CRISIS** : Incident exogène → effets propriétaires → besoin/récit. CN ne peut réinjecter un incident; séparation des flux aléatoires.
- **LEGAL** : Recours lit preuves figées → jugement exécutoire → nouveau fait/remède propriétaire. Pas de réécriture du passé; délais et compétence à préciser.
- **INTL** : Contrats et ratifications → obligations et effets propriétaires. Livraison et paiement distincts, rapprochement en phase ultérieure.
- **NARR** : Faits → scène → choix → intention propriétaire → résultat → scène ultérieure. Cadence et expiration bornées, pas de résultat écrit par CN.
- **SAVE** : Capture à frontière de phase et restauration atomique. Restore n'est pas une boucle runtime régulière; aucune restauration déclenchée par capture.
- **UI** : Lecture de vues ou commande d'entrée; rendu ne déclenche jamais une mutation en boucle.

Composantes fortement connexes détectées dans le graphe commandes/événements : BM ↔ CA ↔ CL ↔ CN ↔ EE ↔ EP ↔ IP ↔ LG ↔ MM ↔ PA ↔ PD ↔ PF. Les cycles métier sont nécessaires, contrairement aux cycles de prérequis fonctionnels. Chaque contrat a un groupe d'ordonnancement proposé. Cela ne prouve pas l'absence de deadlock ou de boucle infinie : D01 doit décomposer les flux et A02/D05 qualifier les phases et garanties. Le graphe agrégé des dépendances de livraison (70 liens) ne doit pas servir de graphe de dépendances de crates/services.

## Parcours de référence à détailler D01
- **J01 — Nouvelle partie :** QualifiedPack → LegalReferenceBundle → PopulationReference → ElectoralGeography → AssetReferenceData. Échec : Pack incomplet → refus avant activation; pas de world partiel.
- **J02 — Candidature et scrutin local :** EligibilityDecision → CandidateIdentity → ProcessElectionDeadline → ElectorateSnapshot → ElectionResultCertified → MandateActivated. Échec : Dossier refusé ou résultat non élu → aucun mandat; voie de reprise CN.
- **J03 — Projet municipal :** AuthorityDecision → BudgetActEnacted → ExecutableActEnacted → RequestBudgetCommitment → CommitmentRecorded → RequestAuthorizedPayment → AuthorizedPaymentPosted → DeliveryVerified → ServiceCapacityChanged. Échec : Rejet de vote ou crédit insuffisant → aucune dépense; réception requise pour capacité.
- **J04 — Boucle opinion et élections :** LocalEconomicImpactPublished → InformationExposedToCohort → ElectorateSnapshot → ElectionResultCertified. Échec : Photo électorale immuable; nouvelles opinions affectent un scrutin futur.
- **J05 — Délégation et mémoire :** ActorAvailability → DelegationAuthority → AgentInitiativeProposed → TaskOutcomeRecorded → ActorInteractionAvailable. Échec : Absence ou refus → tâche ouverte/reportée; mémoire du résultat accessible uniquement.
- **J06 — Narration conditionnelle :** CollectiveDemandVisible → PlayerKnowledgeView → SelectEligibleScene → SubmitPlayerChoice → RequestSceneTask → TaskOutcomeVisible. Échec : Scène expirée ou action non autorisée → refus; aucune mutation par le récit.
- **J07 — Incident autonome :** EvaluateIncident → IncidentOccurred → ResponseNeedPublished → PublicIncidentVisible → ServiceNeedIdentified. Échec : Incident sans scène possible; effets d'actif décidés par IP.
- **J08 — Recours et correction :** ApplicableLaw → LegislativeEvidence → LedgerEvidence → ActReviewDecided → FinancialRemedyOrdered. Échec : Jugement non exécutoire → aucune correction; historique conservé.
- **J09 — Marché et règlement :** SupplyOfferPublished → HouseholdDemandPublished → MarketAllocationResolved → HouseholdAllocationResolved → SettleEnterpriseObligation → EnterpriseSettlementPosted. Échec : Échec de paiement → allocation non confirmée; protocole réserve/compensation D01/D05.
- **J10 — Sauvegarde et reprise :** SnapshotCut → RestoreValidatedWorld. Échec : Version ou checksum invalide → refus sans écraser dernière sauvegarde valide.

## Points de décision
1. Scinder EP (partis/scrutins), LG (assemblées/exécutif), CN (carrière/narration) et PF (grand livre générique/finances publiques) seulement si event storming révèle des frontières nécessaires; conserver les IDs de features ou tracer les changements.
2. Verrouiller le modèle de liaison personnages/ménages/cohortes, identité et agrégation; préciser les frontières emploi/population/entreprises et règlements de marché. Aucun solde redondant banque/entreprise/ménage.
3. Préciser procédure de nomination et de certification, sémantique du rejet et effets judiciaires par country pack; pas de généralisation du banc Valmont.
4. Catalogue P04 reste incomplet sur campagne électorale, expérience de départ, variantes de parti et contenu national; revoir avec P06 et P07. Les contrats ne font pas office de preuve de couverture métier.
5. P03, playtests, pays pilote, budget et scope non ratifiés. Pas de MCD/MLD/MPD ni de code produit à ce stade.

P07 : l'accord utilisateur du 08/12 valide le socle de design; EP reçoit SC-F-P12, sans création d'un realm. Les contrats de campagne à détailler D01 restent ouverts. Le blob P04 indiqué est historique, complété par cette révision.
