# D01 — Consolidation transversale v0.2
10/12/2026 · #16 · complément au modèle initial. Tous les 89 features possèdent désormais un cas principal. Aucun ajout au périmètre produit. Les 37 cas additionnels ci-dessous détaillent le MVP et les extensions sans les rendre obligatoires dans la tranche. Accord utilisateur sur l'accumulation relationnelle; paramètres et modèle détaillé restent candidats.

## Cas complémentaires
### ES-53 — PublishQualifiedPackVersion (MVP, AG-GT01)
Acteur : Auteur contenu. Feature : SC-F-G05; test : SC-AT-G05.
Garde : Pack qualifié; manifeste compatible; identité et version inédites.
Effet : Publier une version sélectionnable, conserver toutes versions référencées.
Événement : CountryPackPublished. Projection : Catalogue actualisé sans mutation de parties.
Alternative/refus : Version incompatible: non publiée, anciennes parties intactes.

### ES-54 — ReevaluateCharacterCareer (MVP, AG-CA01)
Acteur : Moteur agents. Feature : SC-F-C06; test : SC-AT-C06.
Garde : Fin de mandat effective; observation et options disponibles.
Effet : Évaluer rôles admissibles, objectifs, mémoire et relations cumulatives; soumettre intention au propriétaire.
Événement : CharacterCareerIntentRecorded. Projection : Carrière et initiatives connues.
Alternative/refus : Aucune option: poursuivre activité actuelle; pas de départ forcé.

### ES-55 — ReviewConstitutionalRevision (EXTENSION, AG-CL01)
Acteur : Autorité constituante. Feature : SC-F-I04; test : SC-AT-I04.
Garde : Acte de révision soumis; procédure spéciale et contrôle applicables.
Effet : Installer nouvelle version effective après toutes conditions, garder ancienne version.
Événement : ConstitutionalRuleVersionEffective. Projection : Chronologie juridique.
Alternative/refus : Seuil ou contrôle manquant: aucune nouvelle règle.

### ES-56 — DecidePartyRecognition (MVP, AG-EP01)
Acteur : Fondateur fictif. Feature : SC-F-P03; test : SC-AT-P03.
Garde : Dossier déposé; procédure et autorité de reconnaissance prévues.
Effet : Enregistrer décision et statut; créer parti actif seulement après reconnaissance.
Événement : PartyRecognitionDecided. Projection : Dossier et statut légal.
Alternative/refus : Refus ou dossier incomplet: aucune activité réservée au parti reconnu.

### ES-57 — DecideInternalPartyBallot (MVP, AG-EP01)
Acteur : Organe partisan. Feature : SC-F-P06; test : SC-AT-P06.
Garde : Statuts versionnés; membres admissibles; échéance et quorum.
Effet : Résoudre vote, versionner fonction et résultat interne.
Événement : InternalPartyDecisionRecorded. Projection : Organisation et fonctions internes.
Alternative/refus : Quorum absent: ajourner selon statuts.

### ES-58 — DecidePartyAlliance (MVP, AG-EP01)
Acteur : Organe partisan. Feature : SC-F-P07; test : SC-AT-P07.
Garde : Parties existantes; organes compétents; propositions acceptées par chacune.
Effet : Enregistrer accord et engagements; dépenses distinctes soumises à PF.
Événement : PartyAllianceDecided. Projection : Accords et obligations accessibles.
Alternative/refus : Une partie refuse: pas d'accord bilatéral; aucune écriture.

### ES-59 — ScheduleHigherLevelElection (MVP, AG-EP04)
Acteur : Autorité électorale. Feature : SC-F-P11; test : SC-AT-P11.
Garde : Office et circonscription qualifiés; règle de scrutin disponible.
Effet : Créer calendrier régional/national, réutiliser clôture et certification EP.
Événement : HigherLevelElectionScheduled. Projection : Calendrier et éligibilité.
Alternative/refus : Pack incomplet: scrutin indisponible.

### ES-60 — DecideNationalGovernmentFormation (MVP, AG-LG03)
Acteur : Autorité de nomination. Feature : SC-F-L04; test : SC-AT-L04.
Garde : Procédure et compétences valides; composition proposée.
Effet : Enregistrer décision d'installation et envoyer dossiers de mandat à CL.
Événement : NationalGovernmentFormationDecided. Projection : Composition annoncée vs effective.
Alternative/refus : Incompatibilité: refus ou correction; aucun mandat automatique.

### ES-61 — ResolveConfidenceProcedure (MVP, AG-LG03)
Acteur : Assemblée. Feature : SC-F-L05; test : SC-AT-L05.
Garde : Procédure prévue au régime; quorum, majorité et votes recevables.
Effet : Résoudre confiance ou censure; demander effets au propriétaire compétent.
Événement : ConfidenceProcedureResolved. Projection : Résultat et suites constitutionnelles.
Alternative/refus : Procédure absente ou vote invalide: pas de changement de gouvernement.

### ES-62 — ProcessAdministrativeCase (MVP, AG-PA02)
Acteur : Administration. Feature : SC-F-D04; test : SC-AT-D04.
Garde : Dossier recevable; capacité et agent habilité.
Effet : Réserver capacité, instruire, tracer réponse ou délai.
Événement : AdministrativeCaseProcessed. Projection : File de dossiers et délais.
Alternative/refus : Capacité insuffisante: attente motivée, pas de dossier fictivement clos.

### ES-63 — DecideJudicialReview (MVP, AG-JA01)
Acteur : Juridiction compétente. Feature : SC-F-J01; test : SC-AT-J01.
Garde : Recours recevable; preuve accessible; règle et procédure applicables.
Effet : Enregistrer jugement et caractère exécutoire; produire remède propriétaire.
Événement : JudicialReviewDecided. Projection : Jugement et droits de recours.
Alternative/refus : Irrecevabilité: refus motivé; aucune correction automatique.

### ES-64 — RecordAuditFinding (MVP, AG-JA01)
Acteur : Auditeur. Feature : SC-F-J02; test : SC-AT-J02.
Garde : Mandat d'audit; accès aux pièces versionnées; période.
Effet : Consigner constat, preuve, réponse contradictoire et suivi.
Événement : AuditFindingRecorded. Projection : Rapport et suivi.
Alternative/refus : Preuve insuffisante: constat non établi, pas de sanction présumée.

### ES-65 — ReviewInterestDisclosure (EXTENSION, AG-JA01)
Acteur : Déclarant et contrôleur. Feature : SC-F-J03; test : SC-AT-J03.
Garde : Obligation déclarative prévue et autorité habilitée.
Effet : Enregistrer déclaration et conclusion procédurale sans réécrire les faits.
Événement : InterestDisclosureReviewed. Projection : Conclusion selon accès.
Alternative/refus : Aucune règle applicable: pas d'incompatibilité inventée.

### ES-66 — AuthorizePublicDebtObligation (MVP, AG-PF03)
Acteur : Trésor. Feature : SC-F-F04; test : SC-AT-F04.
Garde : Emprunt autorisé; contrat, devise et échéancier valides.
Effet : Créer dette contractuelle; règlement PF séparé, rapprochement principal/intérêts.
Événement : PublicDebtObligationAuthorized. Projection : Dette et échéances.
Alternative/refus : Plafond ou autorité absent: pas d'emprunt ni crédit.

### ES-67 — DecideProcurementAward (MVP, AG-PF02)
Acteur : Acheteur public. Feature : SC-F-F05; test : SC-AT-F05.
Garde : Projet et procédure autorisés; critères et offres recevables.
Effet : Enregistrer attribution, contrat, obligations et références d'engagement.
Événement : ProcurementAwardDecided. Projection : Attribution et suivi contractuel.
Alternative/refus : Offres invalides: procédure sans attribution, aucun paiement.

### ES-68 — ResolveMarketClearing (MVP, AG-MM02)
Acteur : Moteur marché. Feature : SC-F-E01; test : SC-AT-E01.
Garde : Offres/demandes versionnées; unités compatibles; période ouverte.
Effet : Calculer allocations bornées; réserver chez propriétaires avant règlement.
Événement : MarketClearingResolved. Projection : Allocations et prix.
Alternative/refus : Offre insuffisante: allocation partielle ou nulle; aucune livraison implicite.

### ES-69 — PublishMacroIndicatorPeriod (MVP, AG-MM02)
Acteur : Moteur économie. Feature : SC-F-E03; test : SC-AT-E03.
Garde : Période clôturée; flux rapprochés; modèle et unités connus.
Effet : Calculer agrégats et publier provenance/qualité.
Événement : MacroIndicatorPeriodPublished. Projection : Indicateurs et écarts expliqués.
Alternative/refus : Flux incohérents: marquer période non qualifiée.

### ES-70 — RecordProductionBatch (MVP, AG-EE01)
Acteur : Entreprise fictive. Feature : SC-F-E04; test : SC-AT-E04.
Garde : Capacité, intrants et obligations autorisés.
Effet : Consommer intrants, produire stocks, enregistrer obligations salariales; régler via PF.
Événement : ProductionBatchRecorded. Projection : Stocks et coûts rapprochés.
Alternative/refus : Intrants manquants: production partielle ou refus, pas de stock négatif.

### ES-71 — SubmitHouseholdConsumption (MVP, AG-PD02)
Acteur : Ménage représentatif. Feature : SC-F-E05; test : SC-AT-E05.
Garde : Revenu, budget et demande représentative admissibles.
Effet : Réserver allocation et soumettre obligation PF; confirmer consommation après règlement/livraison.
Événement : HouseholdConsumptionRequested. Projection : Budget et consommation.
Alternative/refus : Règlement refusé: libérer réservation, consommation non confirmée.

### ES-72 — ApproveCreditContract (EXTENSION, AG-BM01)
Acteur : Banque fictive. Feature : SC-F-E06; test : SC-AT-E06.
Garde : Régime monétaire qualifié; bilan et autorité conformes.
Effet : Créer contrat puis demander règlement PF; actifs/passifs rapprochés.
Événement : CreditContractApproved. Projection : Contrat et état de règlement.
Alternative/refus : Capacité ou autorité insuffisante: refus sans création monétaire.

### ES-73 — ActivateCrossBorderContract (EXTENSION, AG-DT01)
Acteur : Partenaire commercial. Feature : SC-F-E07; test : SC-AT-E07.
Garde : Accord et partenaires valides; unités/devises documentées.
Effet : Créer obligations de livraison et règlement; propriétaires EE/PF confirment séparément.
Événement : CrossBorderContractEffective. Projection : Contrat et rapprochement.
Alternative/refus : Livraison ou règlement échoue: état incomplet/compensation explicite.

### ES-74 — ApplyDemographicFlow (MVP, AG-PD01)
Acteur : Moteur démographie. Feature : SC-F-A03; test : SC-AT-A03.
Garde : Période et origine/destination valides; personnes présentes.
Effet : Appliquer naissances/décès/mobilité avec conservation et réconciliation nommés/résiduel.
Événement : DemographicFlowApplied. Projection : Effectifs et flux.
Alternative/refus : Flux impossible ou doublon: rejet, aucun double comptage.

### ES-75 — DecideCollectiveAction (MVP, AG-SO01)
Acteur : Organisation fictive. Feature : SC-F-O02; test : SC-AT-O02.
Garde : Décision interne, capacité et demande admissibles.
Effet : Enregistrer action et ressources; émettre demandes ou réponse de négociation.
Événement : CollectiveActionDecided. Projection : Actions et accords accessibles.
Alternative/refus : Refus interne ou capacité insuffisante: action non lancée.

### ES-76 — PublishSimulatedArticle (MVP, AG-MO01)
Acteur : Média fictif. Feature : SC-F-M02; test : SC-AT-M02.
Garde : Sources accessibles et assertions attribuées; date publication.
Effet : Publier perspective et assertions, distinguer fait, opinion, incertitude.
Événement : SimulatedArticlePublished. Projection : Rapport public, observation séparée.
Alternative/refus : Source protégée ou non vérifiée: filtrer ou signaler incertitude.

### ES-77 — ReprioritizeProjectPortfolio (MVP, AG-IP02)
Acteur : Gestionnaire projets. Feature : SC-F-T03; test : SC-AT-T03.
Garde : Projets autorisés; dépendances, capacité et crédit connus.
Effet : Enregistrer ordre et reports, revalider engagements via PF.
Événement : ProjectPortfolioReprioritized. Projection : Calendrier et contraintes.
Alternative/refus : Capacité indisponible: reporter; engagements existants non supprimés.

### ES-78 — RecordOutOfOfficeCareerActivity (MVP, AG-CN01)
Acteur : Joueur ou NPC. Feature : SC-F-K07; test : SC-AT-K07.
Garde : Personnage sans mandat; activité civile ou partisane admissible.
Effet : Enregistrer activité et intentions; relations CA et fonctions EP restent propriétaires.
Événement : CareerActivityRecorded. Projection : Trajectoire hors mandat.
Alternative/refus : Action publique réservée: refus, alternative autorisée.

### ES-79 — RenderGroundedDialogue (EXTENSION, AG-CN02)
Acteur : Joueur. Feature : SC-F-K08; test : SC-AT-K08.
Garde : Scène éligible; contexte filtré; modèle facultatif disponible.
Effet : Produire formulation non autoritative ou fallback déclaratif, sans effet métier.
Événement : aucun fait métier. Projection : Texte de scène.
Alternative/refus : Sortie invalide ou indisponible: fallback; aucune mutation.

### ES-80 — ReadCareerLegacy (EXTENSION, AG-CN01)
Acteur : Joueur. Feature : SC-F-K09; test : SC-AT-K09.
Garde : Chronologie accessible; période définie.
Effet : Composer bilan avec références de faits et limites de connaissance.
Événement : aucun fait métier. Projection : Bilan historique filtré.
Alternative/refus : Preuve absente: indiquer inconnue, pas de fait inventé.

### ES-81 — EvaluateExtendedCrisis (EXTENSION, AG-EC01)
Acteur : Moteur crises. Feature : SC-F-X02; test : SC-AT-X02.
Garde : Scénario de danger qualifié; exposition et période.
Effet : Enregistrer besoins et évolution; IP/PA/PF gèrent effets et ressources.
Événement : ExtendedCrisisEvaluated. Projection : État et besoins de réponse.
Alternative/refus : Données absentes: modèle non qualifié; pas d'effet arbitraire.

### ES-82 — EstablishStateRelation (EXTENSION, AG-DT01)
Acteur : Autorité diplomatique. Feature : SC-F-H01; test : SC-AT-H01.
Garde : Deux États simulés distincts; capacité diplomatique prévue.
Effet : Enregistrer relation orientée et obligations éventuelles; états autonomes.
Événement : StateRelationEstablished. Projection : Relations diplomatiques.
Alternative/refus : Autorité absente: aucune relation officielle créée.

### ES-83 — DecideTreatyRatification (EXTENSION, AG-DT01)
Acteur : Autorité de ratification. Feature : SC-F-H02; test : SC-AT-H02.
Garde : Texte versionné, signataires et procédures applicables.
Effet : Enregistrer ratification; entrée en vigueur seulement après conditions cumulatives.
Événement : TreatyRatificationDecided. Projection : Statut et date d'effet.
Alternative/refus : Ratification manquante: traité non effectif.

### ES-84 — ResolveInternationalOrganizationDecision (EXTENSION, AG-DT01)
Acteur : Organisation internationale. Feature : SC-F-H03; test : SC-AT-H03.
Garde : Membres et compétence valides; procédure et votes admissibles.
Effet : Enregistrer résolution et obligations selon statut.
Événement : InternationalOrganizationDecisionResolved. Projection : Résolution et suites.
Alternative/refus : Quorum/compétence absent: aucune résolution effective.

### ES-85 — ReconcileSaveSyncConflict (EXTENSION, AG-SP01)
Acteur : Joueur. Feature : SC-F-S04; test : SC-AT-S04.
Garde : Deux générations valides avec provenance et droits de session.
Effet : Comparer versions; choix explicite de branche ou migration; préserver originales.
Événement : SaveSyncConflictReconciled. Projection : Rapport de synchronisation.
Alternative/refus : Conflit non résolu: conserver les deux, aucun écrasement.

### ES-86 — ValidateScenarioDraft (EXTENSION, AG-SP02)
Acteur : Auteur. Feature : SC-F-S05; test : SC-AT-S05.
Garde : Schéma déclaré; références et règles versionnées.
Effet : Valider puis exporter un pack brouillon distinct de publication.
Événement : ScenarioDraftValidated. Projection : Rapport de validation.
Alternative/refus : Référence orpheline: refuser export qualifié.

### ES-87 — ValidateDeclarativeExtension (EXTENSION, AG-SP02)
Acteur : Auteur. Feature : SC-F-S06; test : SC-AT-S06.
Garde : Manifeste, version et capacités déclaratives autorisées.
Effet : Valider contenu et dépendances, isoler données incompatibles.
Événement : DeclarativeExtensionValidated. Projection : Rapport de compatibilité.
Alternative/refus : Capacité non reconnue ou code arbitraire: refuser chargement.

### ES-88 — SubmitInstitutionalSessionCommand (EXTENSION, AG-SP02)
Acteur : Joueur autorisé. Feature : SC-F-S07; test : SC-AT-S07.
Garde : Session active; acteur et mandat valides; version attendue.
Effet : Soumettre au propriétaire dans ordre autoritatif; reçu et refus explicites.
Événement : SessionCommandAccepted. Projection : Résultat de commande, pas succès métier garanti.
Alternative/refus : Conflit de version: reçu de refus, aucune duplication.

### ES-89 — ComposeEducationalDebrief (EXTENSION, AG-UX01)
Acteur : Enseignant. Feature : SC-F-U03; test : SC-AT-U03.
Garde : Scénario pédagogique autorisé; objectifs et faits disponibles.
Effet : Afficher débrief, limites et hypothèses sans modifier état métier.
Événement : aucun fait métier. Projection : Débrief pédagogique.
Alternative/refus : Preuve indisponible: signaler limite, aucune prédiction.

## Contrats
83 contrats P05 conservés, liés à des cas et accompagnés d'une disposition de refus. 8 propositions supplémentaires SC-X-084–091 isolées; aucun renommage de contrat publié. Voir domain-contracts-v02.csv. Leur schéma exact et les gardes consommateur restent à qualifier. Les reçus d'action ne sont pas des résultats métier ultérieurs.
- SC-X-021 : Availability CA is a base projection, PA owns reservations. Read is insufficient for concurrent acceptance; recheck and reserve in PA atomically.
- SC-X-036 : DeliveryVerified reports evidence; IP alone decides milestone reception and capacity. A failed payment is not a physical non-delivery.
- SC-X-039 : Local impact is a committed economic fact; exposure or observation is a separate guard before opinion update. No automatic global popularity modifier.
- SC-X-042 : Keep SC-X-042 as canonical published name AgentInitiativeProposed; ES-12 AgentIntentProposed is an internal event candidate. Publication requires intent admissibility, visibility and deduplication, not aliasing unconditionally.
- SC-X-046 : Task outcome supplies a fact reference only. CA consumes an authorized observation; apply cumulative directional modifiers once per observation/rule/dimension. No automatic NPC resignation.
- SC-X-069 : Choice is intent; PA returns correlated receipt, and task outcome remains separate. CN cannot mark a task done.
- SC-X-070 : Choice is intent; EP owns candidacy/party action. Correlated receipt resolves scene submission, not the later legal result.
- SC-X-071 : Choice is intent; LG owns procedure. Legal authority rechecked before action.
- SC-X-074 : Snapshot only at committed boundary; watermark and components from one logical cut, including pending work and required receipts.
- SC-X-075 : Validate isolated generation before activation; restore cannot partially replace current world.
- SC-X-082 : Payment posted is not receipt of asset. Correlate paymentRef/obligation, update PA reconciliation only.
- SC-X-083 : Rejected request yields reason and correlation; no financial mutation except receipt, allow correction as new command ID.

## Relations et causalité
- Directional relation (worldId,observerId,subjectId); observer != subject; both identities same world.
- Modifier unique by observation, observer, subject, ruleVersion, dimension; exact replay does not apply twice.
- Only accessible observed facts or attributed assertions contribute; hidden facts cannot directly change opinion.
- Temporary contributions expire/decay by logical time and versioned policy; durable memories are separate from active modifiers.
- Thresholds enable reconsideration; never schedule automatic departure from one ordinary refusal or one gauge alone.
- Persist sparse significant relations and source history; visible estimate separate from internal state; no N² materialization.
- Committed facts and versioned rules precede reactions.
- Multiple causes, delays, amplification, damping and no-effect paths permitted.
- Future phase queue retains unprocessed work; legal deadline handling remains a priority obligation.
- Narrative selection is not an authoritative cause of institutional results.
- No promise of mathematical chaos; same seed/state/commands/version replay.
14 conceptions de tests REL/CD référencées, non exécutées. Les 59 assertions historiques ne sont pas une preuve du moteur émergent.

## Parcours complémentaires
- DF-13 Foundation de parti : Recognition before internal activity; alliance requires each party's decision; money goes through PF. Échec : Refusal does not grant legal party status or funds.
- DF-14 Économie réelle simulée : Offers and demands → allocation → reserve → settle → delivery confirmation → aggregates. Obligations and quantities reconciled. Échec : Failure releases/retains reservation explicitly; no fabricated consumption or negative stock.
- DF-15 Contrôle, recours et correction : Read versioned evidence, establish finding or judgment, executable remedy at owner, append correction. Échec : No executive effect from audit alone; preserve historical evidence.
- DF-16 Renouvellement institutionnel : Certify election, evaluate appointment or confidence procedure, CL installs/ends mandate, agents reassess. Échec : No automatic role from result or relationship score.
- DF-17 Population et information : Reconcile demographic flow; organizations act; media publish claims; exposure then cumulative relation changes. Échec : No named-person double count; unknown information yields no direct modifier.
- DF-18 Dette et commande publique : Authorize obligation, award contract, allocate credit, track receipts and portfolio; PF posts payments. Échec : Award not delivery or payment; failed obligation remains explicit.
- DF-19 Relations internationales : Treaties and resolutions conditional on procedure; separate physical and financial effects. Échec : No effect before ratification or qualified settlement.
- DF-20 Évolution du contenu et session : Validate versions and content, preserve saves, authorize commands, filtered presentation and debrief. Échec : Incompatible extension or conflict fails closed; offline dialogue fallback.

## Préparation D02 en parallèle
- MCD-A Institutions (CL, EP, LG, JA): règles versionnées, offices/mandats temporels, candidature/campagne, décisions, recours. Références externes GT, CA, PF.
- MCD-B Économie (PF, MM, EE, BM, IP, DT): ledger unique, crédits/obligations, quantités, contrats, réception, devises. Références externes GT, PD, CL, PA.
- MCD-C Société (PD, CA, SO, MO, CN, EC): cohortes et identités, mémoire orientée, modificateurs, information, causes multiples, scènes. Références externes WT, GT, EP, IP.
- MCD-D Monde et intégration (WT, GT, PA, SP): temps, packs, références, échéances, réservation, sauvegardes et vues. Références externes CA, CL, PF.
Identité world-scoped, intervalles demi-ouverts, provenance, propriétaire unique, relation dirigée, référence externe sans copie de source autoritative. UX est transverse. Brouillons autorisés; global non gelé. Les 38 frontières candidates ne sont pas des tables.

## Points encore ouverts
- HS-01 pilot/date/legal evidence
- HS-09 time-only campaign vs funded campaign not ratified; optional obligation ref retained
- HS-10 scope/capacity and gates
- R03 numerical calibration and population weighting
- D05 atomicity, crash and actual concurrency
- A02 exact schema/phase and cross-realm delivery; new contracts not accepted
- P03 evidence, C01 and playtests remain open
Le critère D01 de zéro ambiguïté bloquante n'est pas acquis. Les 89 cas constituent une couverture de conception, pas qualification sémantique ou preuve de jeu. Aucun SQL, MLD, MPD ni code produit.
