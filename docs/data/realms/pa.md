# PA — Public Administration
MCD candidat, propriétaire logique PA.

- **Agenda** (PA) — Agenda d'un acteur, capacité de planification. Identité : worldId + agendaId. Attributs conceptuels : window, capacity.
- **Task** (PA) — Mission ou dossier exécutable. Identité : worldId + taskId. Attributs conceptuels : status, dueAt, authorityRef.
- **Delegation** (PA) — Offre de mission et décision du destinataire. Identité : worldId + offerId. Attributs conceptuels : offeredAt, expiresAt, status.
- **Case** (PA) — Dossier administratif et suivi. Identité : worldId + caseId. Attributs conceptuels : kind, status, openedAt.
- **ExecutionPlan** (PA) — Plan d'exécution de décision. Identité : worldId + planId. Attributs conceptuels : version, status.
- **TaskOutcome** (PA) — Résultat vérifié et preuve. Identité : worldId + outcomeId. Attributs conceptuels : status, completedAt, proofRef.
- **AgendaReservation** (PA) — Créneau réservé atomiquement avec affectation. Identité : worldId + reservationId. Attributs conceptuels : interval, status.

## Associations
- AgendaReservation (0..1) — réserve — CampaignActivity (0..1). Référence PA; activité exécutée exige réservation si applicable.
- Character (1) — possède — Agenda (0..N). Capacité réservée par PA.
- Agenda (1) — réserve — AgendaReservation (0..N). Intervalles non chevauchants pour acteur.
- Task (0..1) — occupe — AgendaReservation (0..N). Réservation peut être activité de campagne plutôt que tâche.
- Task (1) — propose — Delegation (0..N). Une affectation active à la fois.
- Character (1) — destinataire — Delegation (0..N). Acceptation et disponibilité requises.
- Case (0..1) — instruit — Task (0..N). Dossier distinct de tâche.
- EnactedAct (1) — exécute — ExecutionPlan (0..N). Acte applicable avant plan autorisé.
- ExecutionPlan (0..1) — décompose — Task (0..N). Tâches autonomes possibles.
- Task (1) — constate — TaskOutcome (0..N). Résultats historisés et preuve.
- Task (0..1) — référence — Commitment (0..N). PF propriétaire, PA rapproche.

## Concepts initiaux
- PA.Agenda: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PA.Task: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PA.Delegation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PA.Case: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PA.ExecutionPlan: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PA.TaskOutcome: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
