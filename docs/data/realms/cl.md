# CL — Constitutional & Legal
MCD candidat, propriétaire logique CL.

- **RuleVersion** (CL) — Règle applicable versionnée et sourcée. Identité : worldId + ruleId + version. Attributs conceptuels : validInterval, recordedAt, sourceRef.
- **OfficeDefinition** (CL) — Office et compétences institutionnelles. Identité : worldId + officeId + version. Attributs conceptuels : kind, termRuleRef, validInterval.
- **Mandate** (CL) — Habilitation d'un titulaire pour office et juridiction. Identité : worldId + mandateId. Attributs conceptuels : validInterval, status.
- **MandateStatusHistory** (CL) — Évolution de statut, suspension, cessation. Identité : worldId + mandateId + changeId. Attributs conceptuels : effectiveAt, recordedAt, reasonRef.
- **Jurisdiction** (CL) — Périmètre juridique et territorial. Identité : worldId + jurisdictionId. Attributs conceptuels : territoryRef, validInterval.
- **OfficeIncompatibility** (CL) — Contrainte d'incompatibilité entre offices. Identité : worldId + ruleVersionRef + officePairId. Attributs conceptuels : validInterval, conditionRef.

## Associations
- RuleVersion (1) — pondère — RelationshipModifier (0..N). Politique et version de calcul.
- WorldCountry (1) — applique — RuleVersion (1..N). Versions historisées par règle.
- WorldCountry (1) — institue — OfficeDefinition (0..N). Office distinct du titulaire.
- WorldCountry (1) — définit — Jurisdiction (0..N). Compétences liées au pays.
- Territory (0..N) — périmètre — Jurisdiction (0..N). Couverture selon pack et validité.
- Character (1) — titulaire — Mandate (0..N). Identité stable; incompatibilités à vérifier.
- OfficeDefinition (1) — habilite — Mandate (0..N). Mandat valide pour office/version.
- Jurisdiction (1) — borne — Mandate (0..N). Compétence située dans temps et espace.
- Mandate (1) — historise — MandateStatusHistory (1..N). Date d'effet distincte d'enregistrement.
- OfficeDefinition (1) — office A — OfficeIncompatibility (0..N). Association symétrique canonique, règle conditionnelle.
- OfficeDefinition (1) — office B — OfficeIncompatibility (0..N). A != B; même régime applicable.
- RuleVersion (1) — fonde — OfficeIncompatibility (0..N). Contrainte versionnée.
- OfficeDefinition (1) — renouvelle — Election (0..N). Type de scrutin et office.
- CertifiedResult (0..1) — source élective — Mandate (0..N). Mandats non électifs via décision; résultat seul insuffisant.
- Jurisdiction (1) — situe — Assembly (0..N). Institution compétente.
- Mandate (1) — autorise — Vote (0..N). Élu habilité au moment pertinent.
- GovernmentComposition (0..N) — référence — Mandate (0..N). Composition ne confère pas d'autorité.

## Concepts initiaux
- CL.RuleVersion: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CL.OfficeDefinition: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CL.Mandate: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CL.Jurisdiction: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- CL.AuthorityDecision: PROJECTION — Décision dérivée à asOf depuis règles, mandats et juridiction; reçu si commande.
