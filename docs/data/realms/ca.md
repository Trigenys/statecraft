# CA — Character & Agent
MCD candidat, propriétaire logique CA.

- **Character** (CA) — Personnage fictif stable, indépendamment des rôles. Identité : worldId + characterId. Attributs conceptuels : origin, traits, lifeStatus.
- **Goal** (CA) — Objectif propre d'un acteur. Identité : worldId + goalId. Attributs conceptuels : kind, status, priority.
- **Relationship** (CA) — Relation orientée entre deux personnages. Identité : worldId + observerId + subjectId. Attributs conceptuels : baseProfile, createdAt.
- **Memory** (CA) — Souvenir significatif d'un acteur, distinct de sa contribution active. Identité : worldId + memoryId. Attributs conceptuels : observedAt, sourceRef, significance.
- **AgentIntent** (CA) — Intention autonome non équivalente à une action réussie. Identité : worldId + intentId. Attributs conceptuels : status, expiresAt, actionRef.
- **RelationshipModifier** (CA) — Contribution dimensionnelle issue d'une observation et règle. Identité : worldId + modifierId. Attributs conceptuels : dimension, amplitude, createdAt, persistencePolicy, ruleVersion.
- **ActorObservation** (CA) — Exposition datée d'un acteur à une assertion ou fait accessible. Identité : worldId + observationId. Attributs conceptuels : observedAt, sourceRef, visibility.

## Associations
- Character (1) — appartenance — CohortMembership (0..N). Au plus une appartenance active selon modèle retenu.
- Character (1) — poursuit — Goal (0..N). Objectifs autonomes.
- Character (1) — observateur — Relationship (0..N). Direction indépendante; paire unique.
- Character (1) — sujet — Relationship (0..N). Pas d'auto-relation; même monde.
- Relationship (1) — accumule — RelationshipModifier (0..N). Déduplication observation/règle/dimension.
- ActorObservation (1) — justifie — RelationshipModifier (0..N). Observation connue avant effet.
- RuleVersion (1) — pondère — RelationshipModifier (0..N). Politique et version de calcul.
- Character (1) — se souvient — Memory (0..N). Mémoire durable distincte du modificateur actif.
- ActorObservation (1) — fonde — Memory (0..N). Source accessible, provenance.
- Character (1) — observe — ActorObservation (0..N). Exposition datée, pas omniscience.
- Character (1) — propose — AgentIntent (0..N). Intention distincte de résultat.
- InformationClaim (0..1) — objet assertion — ActorObservation (0..N). Alternative fait direct; exactement une source selon règle.
- DomainFact (0..1) — objet fait — ActorObservation (0..N). Exclusivité ou référence probante combinée à préciser.
- Character (1) — titulaire — Mandate (0..N). Identité stable; incompatibilités à vérifier.
- Character (1) — adhère — Membership (0..N). Exclusivité selon pack, pas universelle.
- Character (1) — sollicite — Nomination (0..N). Période et statut.
- Character (1) — se présente — Candidacy (0..N). Voie autorisée.
- Character (1) — possède — Agenda (0..N). Capacité réservée par PA.
- Character (1) — destinataire — Delegation (0..N). Acceptation et disponibilité requises.
- Character (1) — déclare — InterestDisclosure (0..N). Règle et accès applicables.
- Character (0..1) — emploie nommé — EmploymentContract (0..N). Exclusivité de représentation à qualifier.
- Character (1) — participe — OrganizationMembership (0..N). Mandats et groupes distincts.
- Character (1) — ambition — CareerGoal (0..N). Objectif joueur, non mandat.
- SceneInstance (0..N) — participants — Character (0..N). Disponibilité et connaissance.
- Character (1) — connaît — ChronicleEntry (0..N). Filtrage par observation et droits.

## Concepts initiaux
- CA.Character: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CA.Goal: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CA.Skill: VALUE — Compétences dans profil; pas d'identité autonome à ce stade.
- CA.Relationship: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CA.Memory: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CA.AgentIntent: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
