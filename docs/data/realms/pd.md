# PD — Population & Demographics v0.2
## Concepts
- **Cohort** (PD) — Population agrégée incluant les nommés. Identité : worldId + cohortId. Attributs : total, territoryRef, category.
- **Household** (PD) — Représentation de ménage anonyme, poids résiduel. Identité : worldId + householdId. Attributs : weight, compositionRef.
- **DemographicFlow** (PD) — Naissance, décès ou mobilité; rapprochement des cohortes. Identité : worldId + flowId. Attributs : kind, count, effectiveAt.
- **CohortMembership** (PD) — Appartenance temporelle d'un nommé à une cohorte. Identité : worldId + characterId + membershipPeriodId. Attributs : validInterval.
- **OpinionObservation** (PD) — Observation d'une information par un groupe synthétique. Identité : worldId + observationId. Attributs : observedAt, claimRef, sourceRef.
- **HouseholdCohortWeight** (PD) — Composante de population anonyme représentée par ménage, poids par cohorte. Identité : worldId + householdId + cohortId. Attributs : representedPersons, validInterval.
## Associations
- WorldCountry (1) — contient — Cohort (0..N). Effectifs par instance nationale.
- Territory (1) — localise — Cohort (0..N). Territoire du pack référencé par WorldCountry.
- Cohort (0..N) — représente résiduel — Household (0..N). Ménage représentatif peut couvrir plusieurs catégories de cohortes; poids de chaque composante via HouseholdCohortWeight; pas de double comptage. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-HouseholdCohortWeight]
- Character (1) — appartenance — CohortMembership (0..N). Au plus une appartenance active selon modèle retenu.
- Cohort (1) — regroupe — CohortMembership (0..N). Nommés inclus dans total, résiduel non négatif.
- Cohort (0..1) — origine — DemographicFlow (0..N). Naissance peut ne pas avoir origine.
- Cohort (0..1) — destination — DemographicFlow (0..N). Décès peut ne pas avoir destination.
- Cohort (1) — observe — OpinionObservation (0..N). Exposition distincte de fait.
- Household (0..1) — représente anonyme — EmploymentContract (0..N). Alternative nommé Character, sans double comptage.
- InformationClaim (1) — expose — OpinionObservation (0..N). Groupe n'actualise que selon observation.
- Household (1) — compose — HouseholdCohortWeight (1..N). Poids réparti par composante, somme cohérente au ménage.
- Cohort (1) — pondère — HouseholdCohortWeight (0..N). Somme des poids anonymes cohérente au résiduel selon couverture.
## Dispositions initiales
- PD.Cohort: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.Household: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.DemographicFlow: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- PD.Preference: VALUE — Préférences synthétiques, distribution/paramètres à qualifier R03.
- PD.OpinionObservation: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
