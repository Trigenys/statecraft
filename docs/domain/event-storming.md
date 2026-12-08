# D01 — Event Storming v0.1
Issue #16 · source main 8f60b3442c404be8428242b737962b8cc2c2637d · préparation anticipée, G1 non franchi. Socle de design PD-22 ratifié, exigences et qualification ouvertes. Pas de MCD/MLD/MPD ni de code produit. Les 52 capacités de tranche ont un cas principal; les 37 incréments/extensions ont une frontière candidate, pas un event storming détaillé. Les agrégats sont des hypothèses de cohérence, non des tables ou services. UX = groupe de présentation.

## Méthode
Actor → intention/commande → agrégat propriétaire → garde et invariant → événement commis → politique métier → projection. Les READ/QUERY_JOB/PRESENTATION ne produisent pas de fait métier. Aucun événement de succès sur refus. Un événement de refus métier peut être enregistré séparément lorsque le dossier change d'état. CommandId, worldId, expectedVersion, causation/correlation et version de règle; commandes rejouées exactement renvoient le reçu, payload divergent refusé. Pas d'appel mutateur récursif; politique mise en file à frontière définie, résultat propriétaire avant projection. Ordre des phases, isolation et compensation à qualifier.

## Agrégats candidats
### AG-GT01 — CountryPack (GT)
Catalogue, sources, version et statut de publication. Identité logique : packId + version. Invariant : Aucun pack non qualifié activé; références de règles et territoires valides. Pays et limites immuables par version; briefing est projection. Features : SC-F-G01, SC-F-G02, SC-F-G03, SC-F-G04, SC-F-G05.

### AG-WT01 — WorldSession (WT)
Identité, graine, temps, version et phase. Identité logique : worldId. Invariant : Temps logique monotone; version de contenu épinglée. Ne détient pas toutes les entités du monde; point de coupe coordonné. Features : SC-F-W01, SC-F-W02, SC-F-W04.

### AG-WT02 — ScheduledWork (WT)
Échéance, statut et corrélation. Identité logique : worldId + scheduleId. Invariant : Une occurrence ne s'exécute qu'une fois; annulation motivée. Déclenche une commande au propriétaire; pas une mutation directe. Features : SC-F-W03.

### AG-CA01 — Character (CA)
Identité, attributs, objectifs, aptitudes, disponibilité. Identité logique : worldId + characterId. Invariant : Identité stable; capacité temporelle non négative; aucun mandat intrinsèque. Mandat CL et compte PF référencés; disponibilité à coordonner avec PA. Features : SC-F-C01, SC-F-C02, SC-F-C03, SC-F-C04, SC-F-C06.

### AG-CA02 — RelationshipMemory (CA)
Relation orientée et observations datées. Identité logique : worldId + observerId + subjectId. Invariant : Provenance et visibilité requises; pas de modification de fait passé. Une relation orientée n'est pas nécessairement réciproque. Features : SC-F-C05.

### AG-CL01 — LegalRegime (CL)
Versions de règles, offices, juridictions. Identité logique : worldId + regimeVersion. Invariant : Une version applicable par règle et intervalle; aucune règle nationale inventée. Lecture d'autorité pure; preuve et version référencées. Features : SC-F-I01, SC-F-I02, SC-F-I04.

### AG-CL02 — Mandate (CL)
Titulaire, office, validité, suspension et cessation. Identité logique : worldId + mandateId. Invariant : Pas d'incompatibilité active; autorisation limitée à compétence et temps. Conflits entre mandats exigent contrôle atomique inter-agrégats. Features : SC-F-I03.

### AG-EP01 — Party (EP)
Identité, statut, organisation et décisions statutaires. Identité logique : worldId + partyId. Invariant : Reconnaissance et statuts applicables; finances PF. Ne détient pas compte ni mandat public. Features : SC-F-P01, SC-F-P03, SC-F-P06, SC-F-P07.

### AG-EP02 — Membership (EP)
Demande, admission et sortie du parti. Identité logique : worldId + membershipId. Invariant : Admission distincte de candidature; incompatibilité selon pack. Contrôle d'unicité d'adhésion applicable à l'échelle personnage/parti. Features : SC-F-P02.

### AG-EP03 — Candidacy (EP)
Voie, investiture, dossier, inscription et clôture de campagne. Identité logique : worldId + candidacyId. Invariant : Inscription selon pack et date; voie unique admissible; campagne bornée. Agenda PA et comptes PF référencés; campagne fictive. Features : SC-F-P04, SC-F-P05, SC-F-P08, SC-F-P12.

### AG-EP04 — Election (EP)
Calendrier, photographie électorale, résultat versionné. Identité logique : worldId + electionId. Invariant : Clôture avant dépouillement; résultat certifié immuable, correction nouvelle version. Mandat activé par CL, jamais par le score électoral. Features : SC-F-P09, SC-F-P10, SC-F-P11.

### AG-LG01 — AssemblySession (LG)
Composition de séance, ordre du jour, quorum. Identité logique : worldId + sessionId. Invariant : Mandats valides et quorum au moment du vote. Projection composition depuis CL; pas de pouvoir intrinsèque. Features : SC-F-L01.

### AG-LG02 — LegislativeAct (LG)
Texte versionné, amendements, votes et effet. Identité logique : worldId + actId. Invariant : Un votant admissible par version de vote; rejet sans effet légal. Acte adopté distinct d'acte applicable et de crédit. Features : SC-F-L02.

### AG-LG03 — GovernmentFormation (LG)
Décision d'installation, composition et confiance. Identité logique : worldId + formationId. Invariant : Procédure et majorité applicables; mandat CL requis. Composition ne confère pas d'habilitation. Features : SC-F-L03, SC-F-L04, SC-F-L05.

### AG-PA01 — PoliticalAgenda (PA)
Créneaux et réservations de temps. Identité logique : worldId + agendaId. Invariant : Pas de chevauchement ni surallocation; créneau libéré sur refus. Réservation multi-agents à concevoir D05; CA possède identité. Features : SC-F-D01.

### AG-PA02 — AdministrativeTask (PA)
Dossier, mission, délégation, exécution et résultat. Identité logique : worldId + taskId. Invariant : Délégation autorisée et acceptée; résultat vérifié; échéance explicite. Paiement PF et réception IP sont des faits distincts. Features : SC-F-D02, SC-F-D03, SC-F-D04.

### AG-PF01 — JournalTransaction (PF)
Écritures, postes, compte et références de règlement. Identité logique : worldId + transactionId. Invariant : Somme débits=crédits par devise; idempotence; aucune écriture partielle. Compte/règlement: D01/D05 devront définir frontière de cohérence et solde disponible. Features : SC-F-F01, SC-F-F03.

### AG-PF02 — BudgetAuthority (PF)
Crédits, engagements, obligations et consommation. Identité logique : worldId + appropriationId. Invariant : Engagé non payé + payé net dans autorisation; paiement lié à obligation unique. Contrat et livraison distincts; atomicité crédit/ledger à qualifier. Features : SC-F-F02, SC-F-F05.

### AG-PF03 — PublicDebt (PF)
Contrat de dette et échéancier. Identité logique : worldId + debtId. Invariant : Principal et flux rapprochés, échéances uniques. Extension MVP; service de dette enregistré dans ledger PF. Features : SC-F-F04.

### AG-PD01 — PopulationCohort (PD)
Effectifs, flux et préférences agrégées. Identité logique : worldId + cohortId. Invariant : Effectifs entiers non négatifs et conservation par flux. Identité CA reliée sans double comptage; pas de ciblage réel. Features : SC-F-A01, SC-F-A02, SC-F-A03.

### AG-PD02 — RepresentativeHousehold (PD)
Composition et obligations de consommation. Identité logique : worldId + householdId. Invariant : Revenus et flux rapprochés des comptes PF. MVP; échantillon pondéré à préciser R03. Features : SC-F-E05.

### AG-MM01 — LocalImpact (MM)
Impact local, modèle, unité, période et provenance. Identité logique : worldId + impactId. Invariant : Effet explicable depuis fait commis; pas de prédiction réelle. Ne modifie pas directement population, actifs ou ledger. Features : SC-F-E02.

### AG-MM02 — MarketClearing (MM)
Offres, demandes, allocations et indicateurs. Identité logique : worldId + clearingId. Invariant : Quantités cohérentes; règlement séparé, pas double comptage. MVP; protocole de réservation/compensation requis. Features : SC-F-E01, SC-F-E03.

### AG-EE01 — Enterprise (EE)
Stocks, production, emploi et obligations. Identité logique : worldId + enterpriseId. Invariant : Stocks non négatifs; consommation d'intrants; emploi rapproché. MVP; comptes PF. Features : SC-F-E04.

### AG-BM01 — CreditContract (BM)
Créance, passif et paramètres monétaires. Identité logique : worldId + creditId. Invariant : Contrat réconcilié avec ledger; émission autorisée. Extension; régime monétaire à qualifier. Features : SC-F-E06.

### AG-IP01 — PublicService (IP)
Actifs, capacité et besoins. Identité logique : worldId + serviceId. Invariant : Capacité bornée par actifs et état physique. Effet incident par IP, demandes administratives par PA. Features : SC-F-T01.

### AG-IP02 — InfrastructureProject (IP)
Autorisation, jalons, réception, portefeuille. Identité logique : worldId + projectId. Invariant : Réception vérifiée avant augmentation de capacité. Aucun paiement implicite; portefeuille = coordination de projets. Features : SC-F-T02, SC-F-T03.

### AG-MO01 — InformationClaim (MO)
Source, publication, exposition et visibilité. Identité logique : worldId + claimId. Invariant : Assertion distincte du fait; accès selon connaissance. Projection publique/privée séparée. Features : SC-F-M01, SC-F-M02.

### AG-SO01 — CollectiveOrganization (SO)
Décisions et demandes de l'organisation. Identité logique : worldId + organizationId. Invariant : Initiative autonome et demande attribuée. Pas de parti électoral; membres référencés. Features : SC-F-O01, SC-F-O02.

### AG-EC01 — Incident (EC)
Occurrence, gravité et besoins de réponse. Identité logique : worldId + incidentId. Invariant : Occurrence indépendante de CN; flux aléatoire identifié. IP décide les dégâts sur actifs. Features : SC-F-X01, SC-F-X02.

### AG-CN01 — CareerProfile (CN)
Ambition et jalons de carrière. Identité logique : worldId + characterId. Invariant : Aucun changement de mandat par récit; continuité après échec. Progression dérivée des faits CL/EP/LG. Features : SC-F-K01, SC-F-K02, SC-F-K05, SC-F-K07, SC-F-K09.

### AG-CN02 — NarrativeScene (CN)
Template versionné, participants, préconditions, choix. Identité logique : worldId + sceneId. Invariant : Scène éligible, visibilité, expiration, budget et cooldown. Dialogue génératif facultatif, jamais source d'effet métier. Features : SC-F-K03, SC-F-K04, SC-F-K08.

### AG-CN03 — KnownChronicle (CN)
Chronologie accessible et liens causaux. Identité logique : worldId + characterId + entryId. Invariant : Fait connu, provenance, aucune branche secrète ou future. Projection reconstructible, pas source du fait. Features : SC-F-K06.

### AG-JA01 — ReviewCase (JA)
Recours, preuves, jugement et remède. Identité logique : worldId + reviewId. Invariant : Procédure applicable; historique intact; remède exécutoire seulement. MVP/extension; propriétaire exécute correction. Features : SC-F-J01, SC-F-J02, SC-F-J03.

### AG-DT01 — TreatyRelation (DT)
Relations, accords, ratifications et obligations. Identité logique : worldId + relationId. Invariant : Ratification avant effet; flux rapprochés. Extension; sous-modèles à séparer D01 ultérieur. Features : SC-F-H01, SC-F-H02, SC-F-H03, SC-F-E07.

### AG-SP01 — SaveGeneration (SP)
Manifeste, watermark, checksum et version. Identité logique : worldId + saveId. Invariant : Capture cohérente, activation atomique; ancienne sauvegarde intacte. Persistance technique, pas propriété des entités. Features : SC-F-S01, SC-F-S02, SC-F-S03, SC-F-S04.

### AG-SP02 — ContentSession (SP)
Extension déclarative, session et concurrence. Identité logique : worldId + sessionId. Invariant : Schéma/capacités autorisés; ordre autoritatif. Extension; ne pas mélanger codec et gameplay. Features : SC-F-S05, SC-F-S06, SC-F-S07.

### AG-UX01 — PresentationState (UX)
Navigation, langue, aide et accessibilité. Identité logique : sessionId. Invariant : Aucun fait métier modifié directement. Projection locale; pas d'agrégat métier persistant obligatoire. Features : SC-F-U01, SC-F-U02, SC-F-U03.

## Cas principaux de tranche
### ES-01 — ListAvailableCountries (READ)
Acteur : Joueur; propriétaire : AG-GT01; feature : SC-F-G01; test : SC-AT-G01.
Garde : Catalogue versionné. Effet : Projeter les statuts disponibles et indisponibles. Événement : aucun fait métier. Projection : CountrySelectionView. Refus : Pack absent: indisponible, pas d'activation.

### ES-02 — QualifyCountryPack (COMMAND)
Acteur : Auteur contenu; propriétaire : AG-GT01; feature : SC-F-G02; test : SC-AT-G02.
Garde : Sources, date, références et tests complets. Effet : Enregistrer la version et décision de qualification. Événement : CountryPackQualified. Projection : PackQualificationReport. Refus : Source critique manquante: refuser publication.

### ES-03 — ReadCountryBriefing (READ)
Acteur : Joueur; propriétaire : AG-GT01; feature : SC-F-G03; test : SC-AT-G03.
Garde : Pack accessible. Effet : Composer rapports avec dates et provenance. Événement : aucun fait métier. Projection : CountryBriefingView. Refus : Donnée indisponible: marquer inconnue.

### ES-04 — ReadTerritorialMap (READ)
Acteur : Joueur; propriétaire : AG-GT01; feature : SC-F-G04; test : SC-AT-G04.
Garde : Pack versionné. Effet : Projeter limites et circonscriptions. Événement : aucun fait métier. Projection : TerritoryView. Refus : Territoire inconnu: refus de sélection.

### ES-05 — CreateWorld (COMMAND)
Acteur : Joueur; propriétaire : AG-WT01; feature : SC-F-W01; test : SC-AT-W01.
Garde : Pack qualifié, graine, version et identifiant unique. Effet : Initialiser état cohérent ou annuler. Événement : WorldCreated. Projection : WorldSetupView. Refus : Pack incompatible: aucune partie partielle.

### ES-06 — AdvanceWorldClock (COMMAND)
Acteur : Joueur; propriétaire : AG-WT01; feature : SC-F-W02; test : SC-AT-W02.
Garde : Partie active, phase précédente terminée. Effet : Avancer horloge logique selon échéances et priorités. Événement : WorldPhaseAdvanced. Projection : TimeView. Refus : Échéance bloquante: ne pas sauter.

### ES-07 — ScheduleWork (COMMAND)
Acteur : Propriétaire domaine; propriétaire : AG-WT02; feature : SC-F-W03; test : SC-AT-W03.
Garde : Échéance future, corrélation valide. Effet : Enregistrer occurrence unique. Événement : WorkScheduled. Projection : PendingWorkView. Refus : Doublon: reçu idempotent ou conflit.

### ES-08 — ReplayWorld (QUERY_JOB)
Acteur : QA; propriétaire : AG-WT01; feature : SC-F-W04; test : SC-AT-W04.
Garde : Versions, état et commandes disponibles. Effet : Comparer état et événements canoniques, sans modifier partie source. Événement : aucun fait métier. Projection : ReplayReport. Refus : Version absente: incompatibilité explicite.

### ES-09 — CreateCharacter (COMMAND)
Acteur : Joueur; propriétaire : AG-CA01; feature : SC-F-C01; test : SC-AT-C01.
Garde : Identité libre dans monde actif. Effet : Créer individu sans mandat non autorisé. Événement : CharacterCreated. Projection : CharacterView. Refus : Identité invalide: refus.

### ES-10 — ChooseOrigin (COMMAND)
Acteur : Joueur; propriétaire : AG-CA01; feature : SC-F-C02; test : SC-AT-C02.
Garde : Personnage initialisable et origine permise. Effet : Fixer aptitudes et ressources référencées. Événement : CharacterOriginChosen. Projection : OriginView. Refus : Budget personnel non autorisé: pas de crédit fictif.

### ES-11 — ConfigureDifficulty (COMMAND)
Acteur : Joueur; propriétaire : AG-CA01; feature : SC-F-C03; test : SC-AT-C03.
Garde : Réglages admis par version. Effet : Modifier aide et conditions initiales autorisées. Événement : DifficultyConfigured. Projection : DifficultyView. Refus : Aucune modification de droit.

### ES-12 — AdvanceCharacterAgenda (COMMAND)
Acteur : Moteur agents; propriétaire : AG-CA01; feature : SC-F-C04; test : SC-AT-C04.
Garde : Phase agents, acteur actif, connaissance et capacité. Effet : Émettre intention, sans exécuter commande d'un autre realm. Événement : AgentIntentProposed. Projection : VisibleInitiativeView. Refus : Intention inadmissible: aucun effet.

### ES-13 — RecordObservedInteraction (COMMAND)
Acteur : Moteur agents; propriétaire : AG-CA02; feature : SC-F-C05; test : SC-AT-C05.
Garde : Fait commis et observation accessible. Effet : Ajouter mémoire orientée avec provenance. Événement : MemoryRecorded. Projection : KnownRelationshipView. Refus : Fait secret: non exposé.

### ES-14 — InstallRegimeVersion (COMMAND)
Acteur : Moteur règles; propriétaire : AG-CL01; feature : SC-F-I01; test : SC-AT-I01.
Garde : Référence qualifiée et intervalle valide. Effet : Installer règles du monde sans muter pack d'origine. Événement : RegimeVersionInstalled. Projection : LegalRegimeView. Refus : Version ambiguë: bloquer initialisation.

### ES-15 — EvaluateAuthority (READ)
Acteur : Propriétaire domaine; propriétaire : AG-CL01; feature : SC-F-I02; test : SC-AT-I02.
Garde : Actor, mandat, action, juridiction, version, date. Effet : Retourner décision et motifs; revérifier au commit. Événement : aucun fait métier. Projection : AuthorityDecision. Refus : Mandat expiré: refus.

### ES-16 — ActivateMandate (COMMAND)
Acteur : Autorité du pack; propriétaire : AG-CL02; feature : SC-F-I03; test : SC-AT-I03.
Garde : Résultat ou nomination recevable, procédure, incompatibilités. Effet : Activer titulaire et compétences à date effective. Événement : MandateActivated. Projection : MandateView. Refus : Installation refusée: aucun pouvoir.

### ES-17 — ReadPartyDirectory (READ)
Acteur : Joueur; propriétaire : AG-EP01; feature : SC-F-P01; test : SC-AT-P01.
Garde : Pack et état politique chargés. Effet : Projeter formations et statuts visibles. Événement : aucun fait métier. Projection : PartyDirectoryView. Refus : Formations indisponibles signalées.

### ES-18 — RequestPartyAdmission (COMMAND)
Acteur : Citoyen; propriétaire : AG-EP02; feature : SC-F-P02; test : SC-AT-P02.
Garde : Statuts et dossier admissibles. Effet : Créer demande, décision autonome ultérieure. Événement : PartyAdmissionRequested. Projection : MembershipView. Refus : Refus: proposer voie alternative.

### ES-19 — ReadIndependentRoute (READ)
Acteur : Citoyen; propriétaire : AG-EP03; feature : SC-F-P04; test : SC-AT-P04.
Garde : Scrutin et pack valides. Effet : Projeter voie et motifs disponibilité. Événement : aucun fait métier. Projection : CandidacyRouteView. Refus : Voie interdite distincte de contenu absent.

### ES-20 — SubmitNomination (COMMAND)
Acteur : Membre; propriétaire : AG-EP03; feature : SC-F-P05; test : SC-AT-P05.
Garde : Adhésion active, période et règles internes. Effet : Enregistrer candidature interne; décision séparée. Événement : NominationSubmitted. Projection : NominationView. Refus : Investiture refusée: pas d'inscription automatique.

### ES-21 — RegisterCandidacy (COMMAND)
Acteur : Candidat; propriétaire : AG-EP03; feature : SC-F-P08; test : SC-AT-P08.
Garde : Voie recevable, dossier, période et autorité validés. Effet : Enregistrer inscription versionnée. Événement : CandidacyRegistered. Projection : CandidacyView. Refus : Dossier incomplet: correction si délai.

### ES-22 — ScheduleElection (COMMAND)
Acteur : Autorité électorale; propriétaire : AG-EP04; feature : SC-F-P09; test : SC-AT-P09.
Garde : Office, circonscription, calendrier pack. Effet : Fixer échéances et procédure. Événement : ElectionScheduled. Projection : ElectionCalendarView. Refus : Règle manquante: scrutin non jouable.

### ES-23 — CertifyElectionResult (COMMAND)
Acteur : Autorité électorale; propriétaire : AG-EP04; feature : SC-F-P10; test : SC-AT-P10.
Garde : Scrutin clos, photographie, dépouillement et procédure. Effet : Certifier version de résultat sans créer mandat. Événement : ElectionResultCertified. Projection : PublicElectionResult. Refus : Contestation: attendre décision; résultat historique conservé.

### ES-24 — RecordCampaignActivity (COMMAND)
Acteur : Candidat fictif; propriétaire : AG-EP03; feature : SC-F-P12; test : SC-AT-P12.
Garde : Candidat inscrit, fenêtre ouverte, créneau et financement si nécessaire. Effet : Enregistrer activité fictive et engagement daté. Événement : CampaignActivityRecorded. Projection : CampaignAgendaView. Refus : Hors fenêtre ou fonds non autorisés: aucun effet.

### ES-25 — OpenAssemblySession (COMMAND)
Acteur : Conseil; propriétaire : AG-LG01; feature : SC-F-L01; test : SC-AT-L01.
Garde : Composition issue de CL, convocation valide. Effet : Ouvrir séance, ordre du jour, quorum. Événement : AssemblySessionOpened. Projection : CouncilView. Refus : Quorum absent: pas de vote.

### ES-26 — SubmitLegislativeAct (COMMAND)
Acteur : Élu; propriétaire : AG-LG02; feature : SC-F-L02; test : SC-AT-L02.
Garde : Compétence, texte versionné, procédure. Effet : Créer acte candidat et ouvrir délibération. Événement : BillSubmitted. Projection : ActView. Refus : Texte irrecevable: pas d'effet.

### ES-27 — DecideLocalExecutive (COMMAND)
Acteur : Autorité du pack; propriétaire : AG-LG03; feature : SC-F-L03; test : SC-AT-L03.
Garde : Procédure locale et décision recevables. Effet : Enregistrer décision et transmettre à CL. Événement : OfficeAppointmentDecided. Projection : GovernmentFormationView. Refus : Pas de compétence avant installation.

### ES-28 — ReserveAgendaSlot (COMMAND)
Acteur : Joueur; propriétaire : AG-PA01; feature : SC-F-D01; test : SC-AT-D01.
Garde : Créneau disponible et tâche admissible. Effet : Réserver capacité unique. Événement : AgendaSlotReserved. Projection : AgendaView. Refus : Conflit: refuser ou proposer report.

### ES-29 — OfferDelegation (COMMAND)
Acteur : Élu; propriétaire : AG-PA02; feature : SC-F-D02; test : SC-AT-D02.
Garde : Tâche délégable, acteur disponible. Effet : Proposer mission, attendre acceptation. Événement : DelegationOffered. Projection : TaskView. Refus : Refus: tâche reste ouverte.

### ES-30 — RecordTaskOutcome (COMMAND)
Acteur : Agent public; propriétaire : AG-PA02; feature : SC-F-D03; test : SC-AT-D03.
Garde : Mission attribuée et preuve de résultat. Effet : Clore ou bloquer selon résultat. Événement : TaskOutcomeRecorded. Projection : ExecutionView. Refus : Preuve absente: aucun résultat confirmé.

### ES-31 — PostJournalTransaction (COMMAND)
Acteur : Comptable; propriétaire : AG-PF01; feature : SC-F-F01; test : SC-AT-F01.
Garde : Écritures équilibrées, compte et obligation admissibles. Effet : Comptabiliser atomiquement et enregistrer reçu. Événement : JournalTransactionPosted. Projection : LedgerView. Refus : Déséquilibre ou doublon contradictoire: refus.

### ES-32 — ReserveBudgetCommitment (COMMAND)
Acteur : Ordonnateur; propriétaire : AG-PF02; feature : SC-F-F02; test : SC-AT-F02.
Garde : Crédit, mandat, montant et obligation valides. Effet : Réserver crédit sans paiement. Événement : CommitmentRecorded. Projection : BudgetView. Refus : Crédit insuffisant: aucun engagement.

### ES-33 — CollectTax (COMMAND)
Acteur : Administration; propriétaire : AG-PF01; feature : SC-F-F03; test : SC-AT-F03.
Garde : Assiette, échéance et règle applicables. Effet : Régler obligation via journal équilibré. Événement : TaxCollected. Projection : RevenueView. Refus : Défaut de paiement: obligation reste due.

### ES-34 — CalculateLocalImpact (COMMAND)
Acteur : Moteur économie; propriétaire : AG-MM01; feature : SC-F-E02; test : SC-AT-E02.
Garde : Fait commis, modèle et unités versionnés. Effet : Calculer effet local traçable. Événement : LocalEconomicImpactPublished. Projection : ImpactView. Refus : Hypothèse manquante: résultat non calculable.

### ES-35 — GenerateCohorts (COMMAND)
Acteur : Moteur population; propriétaire : AG-PD01; feature : SC-F-A01; test : SC-AT-A01.
Garde : Agrégats sourcés et règles de pondération. Effet : Initialiser cohortes et rapprochement. Événement : PopulationInitialized. Projection : PopulationView. Refus : Totaux incohérents: bloquer.

### ES-36 — ApplyObservedOpinionChange (COMMAND)
Acteur : Moteur population; propriétaire : AG-PD01; feature : SC-F-A02; test : SC-AT-A02.
Garde : Observation accessible et règle d'effet. Effet : Modifier préférence bornée et provenance. Événement : CohortOpinionUpdated. Projection : OpinionAggregateView. Refus : Aucune exposition: aucun changement.

### ES-37 — SubmitCollectiveDemand (COMMAND)
Acteur : Organisation; propriétaire : AG-SO01; feature : SC-F-O01; test : SC-AT-O01.
Garde : Organisation active et décision interne. Effet : Enregistrer demande autonome. Événement : CollectiveDemandSubmitted. Projection : DemandView. Refus : Irrecevable: trace et refus.

### ES-38 — ReadAccessibleReports (READ)
Acteur : Joueur; propriétaire : AG-MO01; feature : SC-F-M01; test : SC-AT-M01.
Garde : Connaissance et scope autorisés. Effet : Afficher source, date et degré d'incertitude. Événement : aucun fait métier. Projection : PlayerKnowledgeView. Refus : Claim secret ou périmé: filtrer ou signaler.

### ES-39 — ReadPublicServiceStatus (READ)
Acteur : Joueur; propriétaire : AG-IP01; feature : SC-F-T01; test : SC-AT-T01.
Garde : Territoire et autorité de lecture. Effet : Projeter capacité, demande et état. Événement : aucun fait métier. Projection : ServiceView. Refus : Service absent: indiquer indisponibilité.

### ES-40 — VerifyProjectDelivery (COMMAND)
Acteur : Administration; propriétaire : AG-IP02; feature : SC-F-T02; test : SC-AT-T02.
Garde : Projet autorisé, jalon et preuve vérifiés. Effet : Enregistrer réception puis capacité autorisée. Événement : InfrastructureCommissioned. Projection : ProjectView. Refus : Réception refusée: aucune capacité nouvelle.

### ES-41 — SetCareerGoal (COMMAND)
Acteur : Joueur; propriétaire : AG-CN01; feature : SC-F-K01; test : SC-AT-K01.
Garde : Personnage jouable actif. Effet : Enregistrer ambition révisable. Événement : CareerGoalChanged. Projection : CareerView. Refus : Objectif hors scope: refus expliqué.

### ES-42 — ReconcileCareerMilestone (COMMAND)
Acteur : Moteur carrière; propriétaire : AG-CN01; feature : SC-F-K02; test : SC-AT-K02.
Garde : Fait de mandat ou scrutin accessible. Effet : Enregistrer étape et alternatives. Événement : CareerMilestoneRecorded. Projection : CareerView. Refus : Perte du mandat: aucun reset.

### ES-43 — SubmitNarrativeChoice (COMMAND)
Acteur : Joueur; propriétaire : AG-CN02; feature : SC-F-K03; test : SC-AT-K03.
Garde : Scène présentée, choix encore admissible. Effet : Enregistrer intention et adresser au propriétaire. Événement : NarrativeChoiceSubmitted. Projection : SceneView. Refus : Garde périmée: refus, scène réévaluée.

### ES-44 — SelectEligibleStorylet (COMMAND)
Acteur : Directeur narratif; propriétaire : AG-CN02; feature : SC-F-K04; test : SC-AT-K04.
Garde : Faits commis connus, participants, expiration et cadence. Effet : Choisir scène admissible ou aucun événement. Événement : ScenePresented. Projection : SceneView. Refus : Aucune scène: calme.

### ES-45 — ChooseRecoveryPath (COMMAND)
Acteur : Joueur; propriétaire : AG-CN01; feature : SC-F-K05; test : SC-AT-K05.
Garde : Revers constaté et option autorisée. Effet : Enregistrer choix de suite, soumettre action au propriétaire. Événement : RecoveryPathChosen. Projection : RecoveryView. Refus : Option non disponible: alternative ou attente.

### ES-46 — AppendKnownChronicleEntry (COMMAND)
Acteur : Moteur chronique; propriétaire : AG-CN03; feature : SC-F-K06; test : SC-AT-K06.
Garde : Fait connu et lien source valides. Effet : Ajouter entrée reconstructible. Événement : ChronicleEntryRecorded. Projection : ChronicleView. Refus : Secret ou futur: filtrer.

### ES-47 — EvaluateLocalIncident (COMMAND)
Acteur : Moteur incidents; propriétaire : AG-EC01; feature : SC-F-X01; test : SC-AT-X01.
Garde : Phase incidents, flux aléatoire et situation. Effet : Créer occurrence selon règle; IP traite impact. Événement : IncidentOccurred. Projection : IncidentView. Refus : Pas d'occurrence: aucun incident forcé.

### ES-48 — PublishSaveGeneration (COMMAND)
Acteur : Joueur; propriétaire : AG-SP01; feature : SC-F-S01; test : SC-AT-S01.
Garde : Point de coupe, intégrité, version et écriture complète. Effet : Activer nouvelle génération atomiquement. Événement : SaveGenerationPublished. Projection : SaveView. Refus : Interruption: conserver précédente.

### ES-49 — ImportValidatedSave (COMMAND)
Acteur : Joueur; propriétaire : AG-SP01; feature : SC-F-S02; test : SC-AT-S02.
Garde : Manifeste, intégrité, version et migration valides. Effet : Restaurer ensemble ou refuser. Événement : SaveImported. Projection : ImportReport. Refus : Incompatible: aucune substitution.

### ES-50 — StartOfflineSession (QUERY_JOB)
Acteur : Joueur; propriétaire : AG-SP01; feature : SC-F-S03; test : SC-AT-S03.
Garde : Installation complète, réseau indisponible. Effet : Accéder à toutes capacités solo incluses. Événement : aucun fait métier. Projection : OfflineSessionReport. Refus : Dépendance réseau bloquante: échec test.

### ES-51 — NavigatePlayerView (READ)
Acteur : Joueur; propriétaire : AG-UX01; feature : SC-F-U01; test : SC-AT-U01.
Garde : Projection et actions autorisées. Effet : Afficher vues adaptées clavier/tactile. Événement : aucun fait métier. Projection : AccessibleView. Refus : Action non admissible: motif.

### ES-52 — SetPresentationLocale (PRESENTATION)
Acteur : Joueur; propriétaire : AG-UX01; feature : SC-F-U02; test : SC-AT-U02.
Garde : Locale supportée. Effet : Changer textes et formats, état métier intact. Événement : aucun fait métier. Projection : LocalizedView. Refus : Traduction absente: fallback documenté.

## Transitions complémentaires
- LC-01 DecidePartyAdmission (AG-EP02) : REQUESTED → MEMBER ou REFUSED; Décision statutaire valide; refus motivé; PartyAdmissionDecided.
- LC-02 DecideNomination (AG-EP03) : SUBMITTED (sous-état investiture) → ACCEPTED ou REFUSED; Autorité interne et période applicables; pas d'inscription automatique; NominationDecided.
- LC-03 CloseCampaign (AG-EP03) : REGISTERED, campagne ouverte → REGISTERED, campagne close; Échéance atteinte; nouvelles activités refusées; CampaignClosed.
- LC-04 OpenElection (AG-EP04) : SCHEDULED → OPEN; Date, procédure et bureaux applicables; ElectionOpened.
- LC-05 CloseElection (AG-EP04) : OPEN → CLOSED; Échéance et photographie électorale figée; pas de vote après clôture; ElectionClosed.
- LC-06 CountElection (AG-EP04) : CLOSED → COUNTED; Votes simulés recevables et mode de scrutin versionné; ElectionCounted.
- LC-07 EndMandate (AG-CL02) : ACTIVE ou SUSPENDED → ENDED; Terme ou cessation autorisée; pouvoirs retirés à date effective; MandateEnded.
- LC-08 AmendAct (AG-LG02) : DELIBERATION → DELIBERATION; Amendement admissible, version suivante; BillAmended.
- LC-09 DecideVote (AG-LG02) : DELIBERATION → ADOPTED ou REJECTED; Quorum, majorité, votes admissibles; pas d'effet si rejet; LegislativeVoteDecided.
- LC-10 EnactAct (AG-LG02) : ADOPTED → EFFECTIVE; Promulgation et date d'effet; ActEnacted.
- LC-11 RecordAuthorizedPayment (AG-PF02) : RESERVED ou PARTLY_PAID → PARTLY_PAID ou SETTLED; Obligation, crédit et écriture équilibrée; refus atomique; AuthorizedPaymentPosted.
- LC-12 RejectFinancialRequest (AG-PF02) : REQUESTED → REJECTED; Motif durable, état financier inchangé; FinancialRequestRejected.
- LC-13 DecideDelegation (AG-PA02) : OFFERED → ASSIGNED ou OPEN; Réponse autonome et réservation valide; DelegationDecided.
- LC-14 StartTask (AG-PA02) : ASSIGNED → RUNNING; Date et compétence valides; TaskStarted.
- LC-15 ExpireTask (AG-PA02) : OPEN ou OFFERED → EXPIRED; Échéance atteinte; aucune résolution implicite; TaskExpired.
- LC-16 AuthorizeProject (AG-IP02) : PROPOSED → AUTHORIZED; Acte effectif et financement applicable; ProjectAuthorized.
- LC-17 StartProject (AG-IP02) : AUTHORIZED → EXECUTING; Ordre d'exécution valide; ProjectStarted.
- LC-18 DelayProject (AG-IP02) : EXECUTING → DELAYED; Obstacle constaté et traçable; ProjectDelayed.
- LC-19 ResolveSceneChoice (AG-CN02) : CHOICE_PENDING → RESOLVED; Résultat propriétaire reçu; succès ou refus; SceneResolved.
- LC-20 ExpireScene (AG-CN02) : CANDIDATE ou PRESENTED → EXPIRED; Échéance ou refus sans commande; SceneExpired.
- LC-21 CaptureSave (AG-SP01) : REQUESTED → CAPTURED; Point de coupe cohérent; SaveCaptured.
- LC-22 ValidateSave (AG-SP01) : CAPTURED → VALIDATED; Intégrité et compatibilité; SaveValidated.
Les sous-états campagne/investiture demandent une machine détaillée; les 10 machines P06 restent la baseline. Les transitions énumérées sont des spécifications candidates, pas des gardes exécutables.

## Parcours et politiques
### DF-01 — Entrée dans le monde
CountryPackQualified → WorldCreated → RegimeVersionInstalled → PopulationInitialized → CharacterCreated → CharacterOriginChosen → DifficultyConfigured → CareerGoalChanged.
Politique : Initialisation coordonnée, publication uniquement après validation de tous les sous-états. Alternative : Pack incomplet: zéro monde activé; reprendre à la carte. Références : ES-02, ES-05, ES-14, ES-35, ES-09, ES-10, ES-11, ES-41. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-02 — Adhésion et candidature
PartyAdmissionRequested → PartyAdmissionDecided → NominationSubmitted → NominationDecided → CandidacyRegistered.
Politique : Admission avant investiture, voie alternative indépendante selon pack. Alternative : Refus: dossier reste historique, aucune inscription implicite. Références : ES-18, ES-20, ES-21. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-03 — Campagne et scrutin
ElectionScheduled → CandidacyRegistered → CampaignActivityRecorded → CampaignClosed → ElectionOpened → ElectionClosed → ElectionCounted → ElectionResultCertified.
Politique : Agenda et crédit validés; clôture avant dépouillement et certification. Alternative : Activité hors délai: refus; scrutin clos immuable. Références : ES-22, ES-21, ES-24, ES-23. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-04 — Installation et perte de mandat
ElectionResultCertified → MandateActivated → CareerMilestoneRecorded → MandateEnded → RecoveryPathChosen.
Politique : CL vérifie installation; expiration retire compétence avant commande suivante. Alternative : Défaite: aucun mandat; identité et historique conservés. Références : ES-23, ES-16, ES-42, ES-45. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-05 — Conseil et acte applicable
AssemblySessionOpened → BillSubmitted → BillAmended → LegislativeVoteDecided → ActEnacted → OfficeAppointmentDecided.
Politique : Amendement versionné, quorum et majorité; installation par CL. Alternative : Rejet: aucun ActEnacted, aucun crédit ouvert. Références : ES-25, ES-26, ES-27. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-06 — Projet et règlement
ActEnacted → CommitmentRecorded → DelegationOffered → DelegationDecided → TaskOutcomeRecorded → AuthorizedPaymentPosted → InfrastructureCommissioned → LocalEconomicImpactPublished.
Politique : Règlement et réception indépendants, ordre selon obligation; IP modifie capacité seulement après preuve. Alternative : Crédit refusé ou livraison non vérifiée: dossier bloqué, pas de capacité fictive. Références : ES-26, ES-32, ES-29, ES-30, ES-31, ES-40, ES-34. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-07 — Agenda et mémoire
AgendaSlotReserved → DelegationOffered → DelegationDecided → TaskOutcomeRecorded → MemoryRecorded.
Politique : Acceptation et créneau, souvenir uniquement si observation autorisée. Alternative : Refus collaborateur: tâche ouverte, créneau libéré. Références : ES-28, ES-29, ES-30, ES-13. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-08 — Scène et initiative autonome
AgentIntentProposed → CollectiveDemandSubmitted → ScenePresented → NarrativeChoiceSubmitted → SceneResolved → MemoryRecorded → ChronicleEntryRecorded.
Politique : CN lit faits accessibles, adresse intention au propriétaire, résultat précède résolution. Alternative : Option expirée ou secrète: refus, calme possible. Références : ES-12, ES-37, ES-44, ES-43, ES-13, ES-46. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-09 — Incident et opinion
IncidentOccurred → LocalEconomicImpactPublished → CohortOpinionUpdated → ScenePresented.
Politique : Impact physique IP avant calcul; exposition avant opinion; scène optionnelle. Alternative : Aucune scène disponible: monde évolue quand même. Références : ES-47, ES-34, ES-36, ES-44. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-10 — Sauvegarde et reprise
SaveCaptured → SaveValidated → SaveGenerationPublished → SaveImported.
Politique : Watermark unique, intégrité, restauration cohérente, replay sans mutation source. Alternative : Interruption/corruption: précédente intacte. Références : ES-48, ES-49, ES-08. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-11 — Recettes fiscales
TaxCollected → JournalTransactionPosted.
Politique : Un seul mouvement ledger pour obligation fiscale; événement composite après commit. Alternative : Défaut: dette fiscale reste due; aucun solde négatif implicite. Références : ES-33, ES-31. Ce chemin est un scénario de conception, pas une trace exécutée.

### DF-12 — Réorientation après revers
CareerMilestoneRecorded → RecoveryPathChosen → CareerGoalChanged.
Politique : Échec ne réinitialise ni identité ni monde; nouveau choix selon compétence. Alternative : Fonction inaccessible: alternative ou attente. Références : ES-42, ES-45, ES-41. Ce chemin est un scénario de conception, pas une trace exécutée.

## Hotspots
- **HS-01 (GT/CL/EP, avant RELEASE)** : Quel pays, date, office et procédure électorale ? Pack pilote et sources juridiques à ratifier; aucune fixture ne qualifie le droit réel.
- **HS-02 (CA/PD, avant D02)** : Comment représenter un personnage nommé dans une population pondérée ? Définir identité, cohorte, poids et conservation; pas de double comptage.
- **HS-03 (PF/PA/IP, avant D03/D05)** : Quelle unité atomique entre crédit, règlement, obligation et livraison ? Invariants et protocole de réservation/commit/compensation; compte autoritatif unique.
- **HS-04 (CA/PA, avant D03/D05)** : Comment réserver temps et délégation simultanément ? Identifier réservation unique, concurrence, refus et expiration; ne pas dupliquer capacité.
- **HS-05 (WT/ALL, avant D03/A02)** : Ordre exact des phases et limites des chaînes d'événements ? Définir phase/tick, ordre stable, event watermark, budget borné et reprise; ne pas appeler récursivement.
- **HS-06 (CN/MO/CA, avant D02/A02)** : Que sait chaque acteur et à quelle date ? Séparer fait, claim, observation et autorisation; projection de chronique filtrée.
- **HS-07 (CL/LG/EP, avant D02/D05)** : Mandats incompatibles et contestation de résultat ? Contraintes temporelles inter-entités, versions de résultat, remède propriétaire.
- **HS-08 (SP/WT, avant D03/D05)** : Quelles données persistées, reconstruites ou archivées ? Point de coupe canonique; distinguer ledger, historique métier et journal technique; version/compatibilité.
- **HS-09 (PF/EP/CA, avant D02)** : Argent de campagne dès slice ou temps seul ? Comptes personnels, partisans et publics distincts si montants utilisés; choisir profondeur avant schéma.
- **HS-10 (PRODUCT, avant G1)** : Budget/capacité, périmètre, recherche et art direction ? P01–03 et P07/C01 non formellement acceptés, aucun passage G1.

## Contrats P05 à compléter
Les événements et commandes D01 ne sont pas tous des contrats inter-realms déjà présents dans les 83 liens P05. Distinguer action interne et publication inter-domaines; réconcilier noms/payloads, notamment campagne, agenda, clôture, initialisation, mandat et résultat financier. Ne pas traiter les séquences ci-dessus comme des transactions distribuées déjà résolues. Le contexte P05 reste candidat; aucun gel d'architecture. Les 16 parcours P06 demeurent la référence, 12 flux détaillés ici couvrent la tranche; fondation de parti, audit et économie complète restent incréments. Les points HS-02/06/07/09 empêchent de figer D02; résoudre au prochain incrément D01.
