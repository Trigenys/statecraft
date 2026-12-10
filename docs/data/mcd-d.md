# MCD-D — Monde et intégration
Brouillon conceptuel, source cdae9b03854fdab2f3eb320610468779f3927234. Realms WT, GT, PA, SP. temps, packs, références, échéances, réservation, sauvegardes et vues

## Concepts propriétaires
- **WorldSession** (WT) — Partie persistante et frontière temporelle. Identité : worldId. Attributs conceptuels : logicalTime, phase, seed, engineVersion.
- **WorldCountry** (WT) — Instance nationale dans le monde; un pays actif pilote, plusieurs en extension. Identité : worldId + countryInstanceId. Attributs conceptuels : scenarioDate, status.
- **ScheduledEvent** (WT) — Échéance durable vers commande propriétaire. Identité : worldId + scheduleId. Attributs conceptuels : dueTime, phase, priority, status, causationRef.
- **CommandReceipt** (WT) — Résultat idempotent et corrélé d'une commande. Identité : worldId + commandId. Attributs conceptuels : payloadFingerprint, status, reason, committedAt.
- **DomainFact** (WT) — Référence stable de fait métier significatif; source propriétaire. Identité : worldId + factId. Attributs conceptuels : sourceRealm, sourceRef, occurredAt, recordedAt, ruleVersion.
- **CausalLink** (WT) — Association causale entre faits; causes multiples. Identité : worldId + causeRef + effectRef + relationKind. Attributs conceptuels : relationKind, evidenceRef, ruleVersion.
- **CountryPackManifest** (GT) — Version de contenu qualifiée, distincte du monde simulé. Identité : packId + version. Attributs conceptuels : scenarioDate, status, manifestHash.
- **Territory** (GT) — Territoire de référence et hiérarchie administrative. Identité : packId + version + territoryId. Attributs conceptuels : name, kind, validInterval.
- **BoundaryVersion** (GT) — Limites et validité du découpage. Identité : packId + version + boundaryId. Attributs conceptuels : validInterval, sourceRef.
- **Constituency** (GT) — Circonscription versionnée. Identité : packId + version + constituencyId. Attributs conceptuels : kind, validInterval.
- **ReferenceDataset** (GT) — Jeu de données de référence, provenance et licence. Identité : datasetId + version. Attributs conceptuels : asOf, sourceRef, license, quality.
- **Agenda** (PA) — Agenda d'un acteur, capacité de planification. Identité : worldId + agendaId. Attributs conceptuels : window, capacity.
- **Task** (PA) — Mission ou dossier exécutable. Identité : worldId + taskId. Attributs conceptuels : status, dueAt, authorityRef.
- **Delegation** (PA) — Offre de mission et décision du destinataire. Identité : worldId + offerId. Attributs conceptuels : offeredAt, expiresAt, status.
- **Case** (PA) — Dossier administratif et suivi. Identité : worldId + caseId. Attributs conceptuels : kind, status, openedAt.
- **ExecutionPlan** (PA) — Plan d'exécution de décision. Identité : worldId + planId. Attributs conceptuels : version, status.
- **TaskOutcome** (PA) — Résultat vérifié et preuve. Identité : worldId + outcomeId. Attributs conceptuels : status, completedAt, proofRef.
- **AgendaReservation** (PA) — Créneau réservé atomiquement avec affectation. Identité : worldId + reservationId. Attributs conceptuels : interval, status.
- **SaveEnvelope** (SP) — Génération validée, versions et watermark. Identité : worldId + saveId. Attributs conceptuels : integrity, watermark, status.
- **SnapshotComponent** (SP) — Composant de capture à point cohérent. Identité : worldId + saveId + componentId. Attributs conceptuels : realm, version, integrity.
- **MigrationRecord** (SP) — Migration validée et provenance. Identité : worldId + migrationId. Attributs conceptuels : fromVersion, toVersion, status.
- **SessionRef** (SP) — Session de jeu ou synchronisation. Identité : worldId + sessionId. Attributs conceptuels : status, mode.
- **ReplayManifest** (SP) — Versions, état initial et référence commandes pour rejeu. Identité : worldId + replayId. Attributs conceptuels : engineVersion, contentVersion, seed.

## Associations internes
- WorldSession (1) — contient — WorldCountry (1..N). Un pays actif en tranche; extension multi-pays distincte.
- CountryPackManifest (1) — initialise — WorldCountry (0..N). Version de pack épinglée, aucun changement silencieux.
- CountryPackManifest (1) — définit — Territory (1..N). Références pack immuables par version.
- Territory (0..1) — parent administratif — Territory (0..N). Pas de cycle; parent dans même pack/version.
- Territory (1) — délimite — BoundaryVersion (0..N). Intervalles applicables et provenance.
- CountryPackManifest (1) — définit — Constituency (0..N). Circonscription versionnée.
- Territory (0..N) — compose — Constituency (0..N). Association de périmètre, pas égalité territoire/circonscription.
- CountryPackManifest (0..N) — s'appuie sur — ReferenceDataset (1..N). Version et licence; relation de provenance.
- WorldSession (1) — planifie — ScheduledEvent (0..N). Échéance unique par occurrence.
- WorldSession (1) — enregistre — CommandReceipt (0..N). Exact retry ou conflit; aucun double effet.
- WorldSession (1) — produit — DomainFact (0..N). Source propriétaire et version de règle; conservation sélective.
- DomainFact (1) — cause — CausalLink (0..N). Un lien pointe exactement une cause.
- DomainFact (1) — effet — CausalLink (0..N). Un lien pointe exactement un effet; pas de causalité future rétroactive.
- Agenda (1) — réserve — AgendaReservation (0..N). Intervalles non chevauchants pour acteur.
- Task (0..1) — occupe — AgendaReservation (0..N). Réservation peut être activité de campagne plutôt que tâche.
- Task (1) — propose — Delegation (0..N). Une affectation active à la fois.
- Case (0..1) — instruit — Task (0..N). Dossier distinct de tâche.
- ExecutionPlan (0..1) — décompose — Task (0..N). Tâches autonomes possibles.
- Task (1) — constate — TaskOutcome (0..N). Résultats historisés et preuve.
- WorldSession (1) — capture — SaveEnvelope (0..N). Génération validée et point de coupe.
- SaveEnvelope (1) — contient — SnapshotComponent (1..N). Composants au même watermark.
- SaveEnvelope (1) — migre — MigrationRecord (0..N). Ancienne génération préservée; nouvelle référence.
- WorldSession (1) — ouvre — SessionRef (0..N). Session de jeu, pas source d'autorité.
- WorldSession (1) — rejoue — ReplayManifest (0..N). Versions, commandes, état initial.
- ReplayManifest (0..1) — référence — SaveEnvelope (0..N). Rejeu et sauvegarde distincts.

## Références externes (ne pas répliquer les entités)
- WorldCountry (1) — contient — Cohort (0..N). Effectifs par instance nationale.
- Territory (1) — localise — Cohort (0..N). Territoire du pack référencé par WorldCountry.
- DomainFact (0..1) — objet fait — ActorObservation (0..N). Exclusivité ou référence probante combinée à préciser.
- WorldCountry (1) — applique — RuleVersion (1..N). Versions historisées par règle.
- WorldCountry (1) — institue — OfficeDefinition (0..N). Office distinct du titulaire.
- WorldCountry (1) — définit — Jurisdiction (0..N). Compétences liées au pays.
- Territory (0..N) — périmètre — Jurisdiction (0..N). Couverture selon pack et validité.
- WorldCountry (1) — reconnaît — Party (0..N). Statut selon procédure.
- Constituency (1) — délimite — Election (0..N). Version et périmètre figés.
- AgendaReservation (0..1) — réserve — CampaignActivity (0..1). Référence PA; activité exécutée exige réservation si applicable.
- Character (1) — possède — Agenda (0..N). Capacité réservée par PA.
- Character (1) — destinataire — Delegation (0..N). Acceptation et disponibilité requises.
- EnactedAct (1) — exécute — ExecutionPlan (0..N). Acte applicable avant plan autorisé.
- Task (0..1) — référence — Commitment (0..N). PF propriétaire, PA rapproche.
- WorldCountry (1) — mesure — EconomicIndicator (0..N). Provenance et agrégat versionnés.
- DomainFact (0..N) — explique — PolicyImpact (0..N). Causes multiples et hypothèses distinguées.
- WorldCountry (1) — applique — MonetaryPolicy (0..N). Version et intervalle.
- WorldCountry (1) — État source — StateRelation (0..N). Relation orientée entre États distincts.
- WorldCountry (1) — État cible — StateRelation (0..N). Pas de relation à soi-même.
- WorldCountry (1) — décide — Ratification (0..N). Autorité et procédure qualifiées.
- Treaty (0..N) — parties — WorldCountry (0..N). Signataires, adhésion et temporalité à préciser.
- InternationalOrganization (0..N) — membres — WorldCountry (0..N). Statuts et validité.
- CommandReceipt (0..1) — résout soumission — ChoiceProposal (0..1). Reçu distinct de résultat futur.
- DomainFact (1) — documente — ChronicleEntry (0..N). Source significative, aucune branche cachée.

Voir mcd-global.md, mcd-model.json et règles communes. Cardinalités non ratifiées.
