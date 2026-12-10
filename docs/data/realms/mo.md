# MO — Media & Opinion
MCD candidat, propriétaire logique MO.

- **Publication** (MO) — Publication datée et attribuée. Identité : worldId + publicationId. Attributs conceptuels : publishedAt, visibility.
- **InformationClaim** (MO) — Assertion pouvant être incertaine ou fausse. Identité : worldId + claimId. Attributs conceptuels : kind, confidence, sourceRef.
- **AccessGrant** (MO) — Droit de consulter une information protégée. Identité : worldId + grantId. Attributs conceptuels : validInterval, scope.

## Associations
- InformationClaim (0..1) — objet assertion — ActorObservation (0..N). Alternative fait direct; exactement une source selon règle.
- Publication (1) — contient — InformationClaim (1..N). Assertions attribuées; publication non preuve automatique.
- InformationClaim (1) — autorise — AccessGrant (0..N). Scope et intervalle; lecteur qualifié.
- InformationClaim (1) — expose — OpinionObservation (0..N). Groupe n'actualise que selon observation.

## Concepts initiaux
- MO.Publication: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.InformationClaim: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.SourceRef: REFERENCE — Source réelle ou fait simulé, provenance typée; peut référencer DomainFact.
- MO.AccessGrant: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.ReportProjection: PROJECTION — Vue reconstruite filtrée par connaissance/accès.
