# WT — World & Time
MCD candidat, propriétaire logique WT.

- **WorldSession** (WT) — Partie persistante et frontière temporelle. Identité : worldId. Attributs conceptuels : logicalTime, phase, seed, engineVersion.
- **WorldCountry** (WT) — Instance nationale dans le monde; un pays actif pilote, plusieurs en extension. Identité : worldId + countryInstanceId. Attributs conceptuels : scenarioDate, status.
- **ScheduledEvent** (WT) — Échéance durable vers commande propriétaire. Identité : worldId + scheduleId. Attributs conceptuels : dueTime, phase, priority, status, causationRef.
- **CommandReceipt** (WT) — Résultat idempotent et corrélé d'une commande. Identité : worldId + commandId. Attributs conceptuels : payloadFingerprint, status, reason, committedAt.
- **DomainFact** (WT) — Référence stable de fait métier significatif; source propriétaire. Identité : worldId + factId. Attributs conceptuels : sourceRealm, sourceRef, occurredAt, recordedAt, ruleVersion.
- **CausalLink** (WT) — Association causale entre faits; causes multiples. Identité : worldId + causeRef + effectRef + relationKind. Attributs conceptuels : relationKind, evidenceRef, ruleVersion.

## Associations
- WorldSession (1) — contient — WorldCountry (1..N). Un pays actif en tranche; extension multi-pays distincte.
- CountryPackManifest (1) — initialise — WorldCountry (0..N). Version de pack épinglée, aucun changement silencieux.
- WorldSession (1) — planifie — ScheduledEvent (0..N). Échéance unique par occurrence.
- WorldSession (1) — enregistre — CommandReceipt (0..N). Exact retry ou conflit; aucun double effet.
- WorldSession (1) — produit — DomainFact (0..N). Source propriétaire et version de règle; conservation sélective.
- DomainFact (1) — cause — CausalLink (0..N). Un lien pointe exactement une cause.
- DomainFact (1) — effet — CausalLink (0..N). Un lien pointe exactement un effet; pas de causalité future rétroactive.
- WorldCountry (1) — contient — Cohort (0..N). Effectifs par instance nationale.
- DomainFact (0..1) — objet fait — ActorObservation (0..N). Exclusivité ou référence probante combinée à préciser.
- WorldCountry (1) — applique — RuleVersion (1..N). Versions historisées par règle.
- WorldCountry (1) — institue — OfficeDefinition (0..N). Office distinct du titulaire.
- WorldCountry (1) — définit — Jurisdiction (0..N). Compétences liées au pays.
- WorldCountry (1) — reconnaît — Party (0..N). Statut selon procédure.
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
- WorldSession (1) — capture — SaveEnvelope (0..N). Génération validée et point de coupe.
- WorldSession (1) — ouvre — SessionRef (0..N). Session de jeu, pas source d'autorité.
- WorldSession (1) — rejoue — ReplayManifest (0..N). Versions, commandes, état initial.

## Concepts initiaux
- WT.WorldId: VALUE — Identité logique, pas une entité distincte.
- WT.ScenarioVersionRef: REFERENCE — Référence à contenu épinglé via WorldCountry.
- WT.Tick: VALUE — Temps logique et phase.
- WT.ScheduledEvent: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- WT.RandomStreamKey: VALUE — Identité/version de flux; état RNG à préciser D03.
