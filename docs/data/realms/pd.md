# PD — Population & Demographics
MCD candidat, propriétaire logique PD.

- **Cohort** (PD) — Population agrégée incluant les nommés. Identité : worldId + cohortId. Attributs conceptuels : total, territoryRef, category.
- **Household** (PD) — Représentation de ménage anonyme, poids résiduel. Identité : worldId + householdId. Attributs conceptuels : weight, compositionRef.
- **DemographicFlow** (PD) — Naissance, décès ou mobilité; rapprochement des cohortes. Identité : worldId + flowId. Attributs conceptuels : kind, count, effectiveAt.
- **CohortMembership** (PD) — Appartenance temporelle d'un nommé à une cohorte. Identité : worldId + characterId + membershipPeriodId. Attributs conceptuels : validInterval.
- **OpinionObservation** (PD) — Observation d'une information par un groupe synthétique. Identité : worldId + observationId. Attributs conceptuels : observedAt, claimRef, sourceRef.

## Associations
- WorldCountry (1) — contient — Cohort (0..N). Effectifs par instance nationale.
- Territory (1) — localise — Cohort (0..N). Territoire du pack référencé par WorldCountry.
- Cohort (1) — représente résiduel — Household (0..N). Pondération anonyme; nommés exclus du résiduel.
- Character (1) — appartenance — CohortMembership (0..N). Au plus une appartenance active selon modèle retenu.
- Cohort (1) — regroupe — CohortMembership (0..N). Nommés inclus dans total, résiduel non négatif.
- Cohort (0..1) — origine — DemographicFlow (0..N). Naissance peut ne pas avoir origine.
- Cohort (0..1) — destination — DemographicFlow (0..N). Décès peut ne pas avoir destination.
- Cohort (1) — observe — OpinionObservation (0..N). Exposition distincte de fait.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- InformationClaim (1) — expose — OpinionObservation (0..N). Groupe n'actualise que selon observation.

## Concepts initiaux
- PD.Cohort: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.Household: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.DemographicFlow: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.Preference: VALUE — Préférences synthétiques, distribution/paramètres à qualifier R03.
- PD.OpinionObservation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
