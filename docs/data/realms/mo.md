# MO — Media & Opinion v0.2
## Concepts
- **Publication** (MO) — Publication datée et attribuée. Identité : worldId + publicationId. Attributs : publishedAt, visibility.
- **InformationClaim** (MO) — Assertion pouvant être incertaine ou fausse. Identité : worldId + claimId. Attributs : kind, confidence, sourceRef.
- **AccessGrant** (MO) — Droit de consulter une information protégée. Identité : worldId + grantId. Attributs : validInterval, scope.
- **InformationRecipient** (MO) — Sujet d'accès typé acteur, rôle ou groupe; droits applicables à date. Identité : worldId + recipientId. Attributs : kind, subjectRef.
## Associations
- InformationClaim (0..1) — objet assertion — ActorObservation (0..N). Alternative fait direct; exactement une source selon règle.
- Publication (0..1) — contient — InformationClaim (1..N). Assertion peut être connue avant publication ou rester privée; si publiée, une publication source par occurrence d'assertion.
- InformationClaim (1) — autorise — AccessGrant (0..N). Scope et intervalle; lecteur qualifié.
- InformationClaim (1) — expose — OpinionObservation (0..N). Groupe n'actualise que selon observation.
- InformationRecipient (1) — bénéficie — AccessGrant (0..N). Destinataire explicite et type contrôlé.
## Dispositions initiales
- MO.Publication: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.InformationClaim: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.SourceRef: REFERENCE — Source réelle ou fait simulé, provenance typée; peut référencer DomainFact.
- MO.AccessGrant: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- MO.ReportProjection: PROJECTION — Vue reconstruite filtrée par connaissance/accès.
