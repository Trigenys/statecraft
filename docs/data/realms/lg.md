# LG — Legislature & Government v0.2
## Concepts
- **Assembly** (LG) — Institution délibérante. Identité : worldId + assemblyId. Attributs : jurisdictionRef, kind.
- **Session** (LG) — Séance, ordre du jour et procédure. Identité : worldId + sessionId. Attributs : opensAt, status, quorumRef.
- **Bill** (LG) — Texte et versions délibératives. Identité : worldId + billId + version. Attributs : status, submittedAt.
- **Amendment** (LG) — Proposition de modification traçable. Identité : worldId + amendmentId. Attributs : status, proposedAt.
- **Vote** (LG) — Expression d'un votant admissible sur objet versionné. Identité : worldId + voteId. Attributs : choice, castAt.
- **EnactedAct** (LG) — Acte adopté et applicable, distinct du projet. Identité : worldId + actId + version. Attributs : adoptedAt, effectiveAt, status.
- **GovernmentComposition** (LG) — Décision de formation et composition versionnée. Identité : worldId + formationId + version. Attributs : status, effectiveAt.
- **VoteSubject** (LG) — Objet de vote versionné: texte, amendement, confiance, nomination ou autre procédure. Identité : worldId + subjectId + version. Attributs : kind, status, ruleVersionRef.
## Associations
- Jurisdiction (1) — situe — Assembly (0..N). Institution compétente.
- Assembly (1) — convoque — Session (0..N). Quorum et calendrier.
- Session (0..N) — délibère — Bill (0..N). Un texte peut être examiné dans plusieurs séances; chaque examen est contextualisé par version et ordre du jour.
- Bill (1) — modifie — Amendment (0..N). Version cible explicite.
- Session (1) — recueille — Vote (0..N). Vote admissible et objet versionné.
- Mandate (1) — autorise — Vote (0..N). Mandat valable au moment du vote; unicité par objet/acteur, non par simple mandat.
- Bill (0..1) — objet — Vote (0..N). Vote sur projet si applicable; autres objets (amendement/confiance/nomination) via objet de vote explicite.
- Bill (1) — devient — EnactedAct (0..N). Acte versionné après adoption/entrée en vigueur.
- GovernmentComposition (0..N) — référence — Mandate (0..N). Composition ne confère pas d'autorité.
- EnactedAct (1) — exécute — ExecutionPlan (0..N). Acte applicable avant plan autorisé.
- EnactedAct (1) — autorise — Appropriation (0..N). Crédit distinct de trésorerie.
- VoteSubject (1) — soumet — Vote (0..N). Chaque vote a exactement un objet versionné.
- Bill (0..1) — texte — VoteSubject (0..N). Type d'objet et source compatibles.
- Amendment (0..1) — amendement — VoteSubject (0..N). Type d'objet et source compatibles.
- GovernmentComposition (0..1) — confiance ou nomination — VoteSubject (0..N). Source et procédure applicables.
## Dispositions initiales
- LG.Assembly: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Session: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Bill: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Amendment: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.Vote: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.EnactedAct: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- LG.GovernmentComposition: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
