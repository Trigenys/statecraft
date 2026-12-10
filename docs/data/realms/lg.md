# LG — Legislature & Government
MCD candidat, propriétaire logique LG.

- **Assembly** (LG) — Institution délibérante. Identité : worldId + assemblyId. Attributs conceptuels : jurisdictionRef, kind.
- **Session** (LG) — Séance, ordre du jour et procédure. Identité : worldId + sessionId. Attributs conceptuels : opensAt, status, quorumRef.
- **Bill** (LG) — Texte et versions délibératives. Identité : worldId + billId + version. Attributs conceptuels : status, submittedAt.
- **Amendment** (LG) — Proposition de modification traçable. Identité : worldId + amendmentId. Attributs conceptuels : status, proposedAt.
- **Vote** (LG) — Expression d'un votant admissible sur objet versionné. Identité : worldId + voteId. Attributs conceptuels : choice, castAt.
- **EnactedAct** (LG) — Acte adopté et applicable, distinct du projet. Identité : worldId + actId + version. Attributs conceptuels : adoptedAt, effectiveAt, status.
- **GovernmentComposition** (LG) — Décision de formation et composition versionnée. Identité : worldId + formationId + version. Attributs conceptuels : status, effectiveAt.

## Associations
- Jurisdiction (1) — situe — Assembly (0..N). Institution compétente.
- Assembly (1) — convoque — Session (0..N). Quorum et calendrier.
- Session (0..1) — délibère — Bill (0..N). Projet peut exister avant séance.
- Bill (1) — modifie — Amendment (0..N). Version cible explicite.
- Session (1) — recueille — Vote (0..N). Vote admissible et objet versionné.
- Mandate (1) — autorise — Vote (0..N). Élu habilité au moment pertinent.
- Bill (1) — objet — Vote (0..N). Pas de double vote par objet/votant/version.
- Bill (1) — devient — EnactedAct (0..N). Acte versionné après adoption/entrée en vigueur.
- GovernmentComposition (0..N) — référence — Mandate (0..N). Composition ne confère pas d'autorité.
- EnactedAct (1) — exécute — ExecutionPlan (0..N). Acte applicable avant plan autorisé.
- EnactedAct (1) — autorise — Appropriation (0..N). Crédit distinct de trésorerie.

## Concepts initiaux
- LG.Assembly: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Session: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Bill: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Amendment: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Vote: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.EnactedAct: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.GovernmentComposition: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
