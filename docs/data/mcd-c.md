# MCD-C — Société
Brouillon conceptuel, source cdae9b03854fdab2f3eb320610468779f3927234. Realms PD, CA, SO, MO, CN, EC. cohortes et identités, mémoire orientée, modificateurs, information, causes multiples, scènes

## Concepts propriétaires
- **Cohort** (PD) — Population agrégée incluant les nommés. Identité : worldId + cohortId. Attributs conceptuels : total, territoryRef, category.
- **Household** (PD) — Représentation de ménage anonyme, poids résiduel. Identité : worldId + householdId. Attributs conceptuels : weight, compositionRef.
- **DemographicFlow** (PD) — Naissance, décès ou mobilité; rapprochement des cohortes. Identité : worldId + flowId. Attributs conceptuels : kind, count, effectiveAt.
- **CohortMembership** (PD) — Appartenance temporelle d'un nommé à une cohorte. Identité : worldId + characterId + membershipPeriodId. Attributs conceptuels : validInterval.
- **OpinionObservation** (PD) — Observation d'une information par un groupe synthétique. Identité : worldId + observationId. Attributs conceptuels : observedAt, claimRef, sourceRef.
- **Character** (CA) — Personnage fictif stable, indépendamment des rôles. Identité : worldId + characterId. Attributs conceptuels : origin, traits, lifeStatus.
- **Goal** (CA) — Objectif propre d'un acteur. Identité : worldId + goalId. Attributs conceptuels : kind, status, priority.
- **Relationship** (CA) — Relation orientée entre deux personnages. Identité : worldId + observerId + subjectId. Attributs conceptuels : baseProfile, createdAt.
- **Memory** (CA) — Souvenir significatif d'un acteur, distinct de sa contribution active. Identité : worldId + memoryId. Attributs conceptuels : observedAt, sourceRef, significance.
- **AgentIntent** (CA) — Intention autonome non équivalente à une action réussie. Identité : worldId + intentId. Attributs conceptuels : status, expiresAt, actionRef.
- **RelationshipModifier** (CA) — Contribution dimensionnelle issue d'une observation et règle. Identité : worldId + modifierId. Attributs conceptuels : dimension, amplitude, createdAt, persistencePolicy, ruleVersion.
- **ActorObservation** (CA) — Exposition datée d'un acteur à une assertion ou fait accessible. Identité : worldId + observationId. Attributs conceptuels : observedAt, sourceRef, visibility.
- **Publication** (MO) — Publication datée et attribuée. Identité : worldId + publicationId. Attributs conceptuels : publishedAt, visibility.
- **InformationClaim** (MO) — Assertion pouvant être incertaine ou fausse. Identité : worldId + claimId. Attributs conceptuels : kind, confidence, sourceRef.
- **AccessGrant** (MO) — Droit de consulter une information protégée. Identité : worldId + grantId. Attributs conceptuels : validInterval, scope.
- **Organization** (SO) — Organisation collective non partisane. Identité : worldId + organizationId. Attributs conceptuels : kind, status.
- **CollectiveDemand** (SO) — Demande attribuée et échéance. Identité : worldId + demandId. Attributs conceptuels : status, expiresAt.
- **OrganizationDecision** (SO) — Décision interne et action collective. Identité : worldId + decisionId. Attributs conceptuels : kind, status, decidedAt.
- **OrganizationMembership** (SO) — Adhésion temporelle à association. Identité : worldId + organizationId + characterId + periodId. Attributs conceptuels : validInterval, status.
- **Incident** (EC) — Occurrence exogène sourcée. Identité : worldId + incidentId. Attributs conceptuels : kind, severity, occurredAt.
- **Hazard** (EC) — Danger et modèle de survenance. Identité : worldId + hazardId + version. Attributs conceptuels : modelVersion, exposureRef.
- **CrisisState** (EC) — Évolution d'une crise. Identité : worldId + crisisId. Attributs conceptuels : status, period.
- **ResponseNeed** (EC) — Besoin de réponse identifié. Identité : worldId + needId. Attributs conceptuels : kind, quantity, unit, deadline.
- **CareerGoal** (CN) — Ambition modifiable du personnage joueur. Identité : worldId + goalId. Attributs conceptuels : status, kind.
- **StoryletTemplate** (CN) — Scène déclarative versionnée. Identité : packId + version + storyletId. Attributs conceptuels : preconditions, visibility, options.
- **SceneInstance** (CN) — Occurrence de scène et statut. Identité : worldId + sceneId. Attributs conceptuels : expiresAt, status, templateRef.
- **ChoiceProposal** (CN) — Choix et intention adressée au propriétaire. Identité : worldId + choiceId. Attributs conceptuels : status, commandRef.
- **ChronicleEntry** (CN) — Entrée connue et significative, dérivée ou conservée selon politique. Identité : worldId + entryId. Attributs conceptuels : observedAt, factRef.

## Associations internes
- Cohort (1) — représente résiduel — Household (0..N). Pondération anonyme; nommés exclus du résiduel.
- Character (1) — appartenance — CohortMembership (0..N). Au plus une appartenance active selon modèle retenu.
- Cohort (1) — regroupe — CohortMembership (0..N). Nommés inclus dans total, résiduel non négatif.
- Cohort (0..1) — origine — DemographicFlow (0..N). Naissance peut ne pas avoir origine.
- Cohort (0..1) — destination — DemographicFlow (0..N). Décès peut ne pas avoir destination.
- Cohort (1) — observe — OpinionObservation (0..N). Exposition distincte de fait.
- Character (1) — poursuit — Goal (0..N). Objectifs autonomes.
- Character (1) — observateur — Relationship (0..N). Direction indépendante; paire unique.
- Character (1) — sujet — Relationship (0..N). Pas d'auto-relation; même monde.
- Relationship (1) — accumule — RelationshipModifier (0..N). Déduplication observation/règle/dimension.
- ActorObservation (1) — justifie — RelationshipModifier (0..N). Observation connue avant effet.
- Character (1) — se souvient — Memory (0..N). Mémoire durable distincte du modificateur actif.
- ActorObservation (1) — fonde — Memory (0..N). Source accessible, provenance.
- Character (1) — observe — ActorObservation (0..N). Exposition datée, pas omniscience.
- Character (1) — propose — AgentIntent (0..N). Intention distincte de résultat.
- InformationClaim (0..1) — objet assertion — ActorObservation (0..N). Alternative fait direct; exactement une source selon règle.
- Publication (1) — contient — InformationClaim (1..N). Assertions attribuées; publication non preuve automatique.
- InformationClaim (1) — autorise — AccessGrant (0..N). Scope et intervalle; lecteur qualifié.
- InformationClaim (1) — expose — OpinionObservation (0..N). Groupe n'actualise que selon observation.
- Organization (1) — admet — OrganizationMembership (0..N). Association non partisane.
- Character (1) — participe — OrganizationMembership (0..N). Mandats et groupes distincts.
- Organization (1) — décide — OrganizationDecision (0..N). Autonomie.
- Organization (1) — soumet — CollectiveDemand (0..N). Demande et statut.
- Hazard (0..1) — survient — Incident (0..N). Occurrence exogène et flux indépendant.
- Incident (0..N) — contribue — CrisisState (0..N). Une crise peut agréger plusieurs incidents.
- CrisisState (0..1) — nécessite — ResponseNeed (0..N). Besoins indépendants de récit.
- Incident (0..1) — déclenche — ResponseNeed (0..N). Référence crise ou incident selon cause.
- Character (1) — ambition — CareerGoal (0..N). Objectif joueur, non mandat.
- StoryletTemplate (1) — instancie — SceneInstance (0..N). Version épinglée.
- SceneInstance (0..N) — participants — Character (0..N). Disponibilité et connaissance.
- SceneInstance (1) — propose — ChoiceProposal (0..N). Option et intention, pas résultat métier.
- Character (1) — connaît — ChronicleEntry (0..N). Filtrage par observation et droits.

## Références externes (ne pas répliquer les entités)
- WorldCountry (1) — contient — Cohort (0..N). Effectifs par instance nationale.
- Territory (1) — localise — Cohort (0..N). Territoire du pack référencé par WorldCountry.
- RuleVersion (1) — pondère — RelationshipModifier (0..N). Politique et version de calcul.
- DomainFact (0..1) — objet fait — ActorObservation (0..N). Exclusivité ou référence probante combinée à préciser.
- Character (1) — titulaire — Mandate (0..N). Identité stable; incompatibilités à vérifier.
- Character (1) — adhère — Membership (0..N). Exclusivité selon pack, pas universelle.
- Character (1) — sollicite — Nomination (0..N). Période et statut.
- Character (1) — se présente — Candidacy (0..N). Voie autorisée.
- Character (1) — possède — Agenda (0..N). Capacité réservée par PA.
- Character (1) — destinataire — Delegation (0..N). Acceptation et disponibilité requises.
- Character (1) — déclare — InterestDisclosure (0..N). Règle et accès applicables.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- Character (0..1) — emploie nommé — EmploymentContract (0..N). Exclusivité de représentation à qualifier.
- Incident (0..N) — affecte — PublicAsset (0..N). IP décide effet réel, pas EC directement.
- CommandReceipt (0..1) — résout soumission — ChoiceProposal (0..1). Reçu distinct de résultat futur.
- DomainFact (1) — documente — ChronicleEntry (0..N). Source significative, aucune branche cachée.

Voir mcd-global.md, mcd-model.json et règles communes. Cardinalités non ratifiées.
