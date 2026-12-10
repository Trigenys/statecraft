# EP — Elections & Parties
MCD candidat, propriétaire logique EP.

- **Party** (EP) — Organisation politique et statut. Identité : worldId + partyId. Attributs conceptuels : recognitionStatus, statuteVersion.
- **Membership** (EP) — Affiliation et historique d'admission. Identité : worldId + membershipId. Attributs conceptuels : validInterval, status.
- **Nomination** (EP) — Investiture interne distincte de candidature. Identité : worldId + nominationId. Attributs conceptuels : status, decidedAt.
- **Candidacy** (EP) — Inscription à un scrutin, voie et dossier. Identité : worldId + candidacyId. Attributs conceptuels : route, status, registeredAt.
- **Election** (EP) — Scrutin et calendrier, photographie figée. Identité : worldId + electionId. Attributs conceptuels : openAt, closeAt, status, ruleVersionRef.
- **Ballot** (EP) — Vote simulé ou lot anonyme; identité d'électeur secrète non nécessaire. Identité : worldId + ballotId. Attributs conceptuels : choiceRef, weight, validity.
- **CertifiedResult** (EP) — Version de résultat certifié, non réécrite. Identité : worldId + electionId + resultVersion. Attributs conceptuels : certifiedAt, status, ruleVersionRef.
- **CampaignActivity** (EP) — Activité fictive bornée par candidature et agenda. Identité : worldId + activityId. Attributs conceptuels : window, status, resourceRef.
- **CampaignCommitment** (EP) — Engagement narratif, non dette ou loi. Identité : worldId + pledgeId. Attributs conceptuels : promisedAt, status, dueAt.
- **PartyDecision** (EP) — Décision interne, congrès, alliance ou reconnaissance. Identité : worldId + decisionId. Attributs conceptuels : kind, statuteVersion, status.

## Associations
- WorldCountry (1) — reconnaît — Party (0..N). Statut selon procédure.
- Party (1) — admet — Membership (0..N). Adhésion temporelle.
- Character (1) — adhère — Membership (0..N). Exclusivité selon pack, pas universelle.
- Party (1) — investit — Nomination (0..N). Décision distincte de candidature.
- Character (1) — sollicite — Nomination (0..N). Période et statut.
- Character (1) — se présente — Candidacy (0..N). Voie autorisée.
- Nomination (0..1) — justifie — Candidacy (0..N). Indépendant sans nomination; restriction d'usage selon pack.
- Election (1) — inscrit — Candidacy (0..N). Échéance et éligibilité.
- OfficeDefinition (1) — renouvelle — Election (0..N). Type de scrutin et office.
- Constituency (1) — délimite — Election (0..N). Version et périmètre figés.
- Election (1) — reçoit — Ballot (0..N). Vote secret ou lot anonyme; poids à qualifier.
- Election (1) — certifie — CertifiedResult (0..N). Versions immuables; au plus une version applicable.
- CertifiedResult (0..1) — source élective — Mandate (0..N). Mandats non électifs via décision; résultat seul insuffisant.
- Candidacy (1) — planifie — CampaignActivity (0..N). Fenêtre campagne et agenda.
- Candidacy (1) — promet — CampaignCommitment (0..N). Engagement narratif, pas dette.
- CampaignActivity (0..1) — exprime — CampaignCommitment (0..N). Promesse attribuée et datée.
- AgendaReservation (0..1) — réserve — CampaignActivity (0..1). Référence PA; activité exécutée exige réservation si applicable.
- Party (1) — décide — PartyDecision (0..N). Statut, congrès et décision interne.
- PartyDecision (0..N) — associe — Party (0..N). Alliance multilatérale exige décisions concordantes.
- CampaignActivity (0..1) — coût facultatif — FinancialObligation (0..N). Pas d'argent obligatoire dans tranche; fonds séparés.

## Concepts initiaux
- EP.Party: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.Membership: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.Nomination: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.Candidacy: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.Election: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.Ballot: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- EP.CertifiedResult: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
