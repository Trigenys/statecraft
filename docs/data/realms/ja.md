# JA — Justice & Accountability
MCD candidat, propriétaire logique JA.

- **CaseFile** (JA) — Dossier de recours ou contrôle. Identité : worldId + reviewId. Attributs conceptuels : kind, status, filedAt.
- **AuditFinding** (JA) — Constat sourcé et contradictoire. Identité : worldId + findingId. Attributs conceptuels : status, recordedAt.
- **Judgment** (JA) — Jugement et exécutabilité. Identité : worldId + judgmentId + version. Attributs conceptuels : effectiveAt, status.
- **Remedy** (JA) — Mesure ordonnée, application par propriétaire. Identité : worldId + remedyId. Attributs conceptuels : kind, status, effectiveAt.
- **InterestDisclosure** (JA) — Déclaration d'intérêts et procédure applicable. Identité : worldId + disclosureId. Attributs conceptuels : submittedAt, visibility, status.

## Associations
- CaseFile (1) — contient — AuditFinding (0..N). Preuve et contradiction.
- CaseFile (1) — tranche — Judgment (0..N). Versions, recours et exécutabilité.
- Judgment (1) — ordonne — Remedy (0..N). Propriétaire applique remède.
- Character (1) — déclare — InterestDisclosure (0..N). Règle et accès applicables.

## Concepts initiaux
- JA.CaseFile: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- JA.EvidenceRef: REFERENCE — Référence probante versionnée, accès contrôlé.
- JA.AuditFinding: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- JA.Judgment: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- JA.Remedy: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
