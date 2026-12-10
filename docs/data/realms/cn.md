# CN — Career & Narrative
MCD candidat, propriétaire logique CN.

- **CareerGoal** (CN) — Ambition modifiable du personnage joueur. Identité : worldId + goalId. Attributs conceptuels : status, kind.
- **StoryletTemplate** (CN) — Scène déclarative versionnée. Identité : packId + version + storyletId. Attributs conceptuels : preconditions, visibility, options.
- **SceneInstance** (CN) — Occurrence de scène et statut. Identité : worldId + sceneId. Attributs conceptuels : expiresAt, status, templateRef.
- **ChoiceProposal** (CN) — Choix et intention adressée au propriétaire. Identité : worldId + choiceId. Attributs conceptuels : status, commandRef.
- **ChronicleEntry** (CN) — Entrée connue et significative, dérivée ou conservée selon politique. Identité : worldId + entryId. Attributs conceptuels : observedAt, factRef.

## Associations
- Character (1) — ambition — CareerGoal (0..N). Objectif joueur, non mandat.
- StoryletTemplate (1) — instancie — SceneInstance (0..N). Version épinglée.
- SceneInstance (0..N) — participants — Character (0..N). Disponibilité et connaissance.
- SceneInstance (1) — propose — ChoiceProposal (0..N). Option et intention, pas résultat métier.
- CommandReceipt (0..1) — résout soumission — ChoiceProposal (0..1). Reçu distinct de résultat futur.
- Character (1) — connaît — ChronicleEntry (0..N). Filtrage par observation et droits.
- DomainFact (1) — documente — ChronicleEntry (0..N). Source significative, aucune branche cachée.

## Concepts initiaux
- CN.CareerGoal: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CN.StoryletTemplate: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CN.SceneInstance: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CN.ChoiceProposal: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CN.ChronicleEntry: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
