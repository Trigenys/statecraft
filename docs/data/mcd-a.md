# MCD-A — Institutions
Brouillon conceptuel, source cdae9b03854fdab2f3eb320610468779f3927234. Realms CL, EP, LG, JA. règles versionnées, offices/mandats temporels, candidature/campagne, décisions, recours

## Concepts propriétaires
- **RuleVersion** (CL) — Règle applicable versionnée et sourcée. Identité : worldId + ruleId + version. Attributs conceptuels : validInterval, recordedAt, sourceRef.
- **OfficeDefinition** (CL) — Office et compétences institutionnelles. Identité : worldId + officeId + version. Attributs conceptuels : kind, termRuleRef, validInterval.
- **Mandate** (CL) — Habilitation d'un titulaire pour office et juridiction. Identité : worldId + mandateId. Attributs conceptuels : validInterval, status.
- **MandateStatusHistory** (CL) — Évolution de statut, suspension, cessation. Identité : worldId + mandateId + changeId. Attributs conceptuels : effectiveAt, recordedAt, reasonRef.
- **Jurisdiction** (CL) — Périmètre juridique et territorial. Identité : worldId + jurisdictionId. Attributs conceptuels : territoryRef, validInterval.
- **OfficeIncompatibility** (CL) — Contrainte d'incompatibilité entre offices. Identité : worldId + ruleVersionRef + officePairId. Attributs conceptuels : validInterval, conditionRef.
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
- **Assembly** (LG) — Institution délibérante. Identité : worldId + assemblyId. Attributs conceptuels : jurisdictionRef, kind.
- **Session** (LG) — Séance, ordre du jour et procédure. Identité : worldId + sessionId. Attributs conceptuels : opensAt, status, quorumRef.
- **Bill** (LG) — Texte et versions délibératives. Identité : worldId + billId + version. Attributs conceptuels : status, submittedAt.
- **Amendment** (LG) — Proposition de modification traçable. Identité : worldId + amendmentId. Attributs conceptuels : status, proposedAt.
- **Vote** (LG) — Expression d'un votant admissible sur objet versionné. Identité : worldId + voteId. Attributs conceptuels : choice, castAt.
- **EnactedAct** (LG) — Acte adopté et applicable, distinct du projet. Identité : worldId + actId + version. Attributs conceptuels : adoptedAt, effectiveAt, status.
- **GovernmentComposition** (LG) — Décision de formation et composition versionnée. Identité : worldId + formationId + version. Attributs conceptuels : status, effectiveAt.
- **CaseFile** (JA) — Dossier de recours ou contrôle. Identité : worldId + reviewId. Attributs conceptuels : kind, status, filedAt.
- **AuditFinding** (JA) — Constat sourcé et contradictoire. Identité : worldId + findingId. Attributs conceptuels : status, recordedAt.
- **Judgment** (JA) — Jugement et exécutabilité. Identité : worldId + judgmentId + version. Attributs conceptuels : effectiveAt, status.
- **Remedy** (JA) — Mesure ordonnée, application par propriétaire. Identité : worldId + remedyId. Attributs conceptuels : kind, status, effectiveAt.
- **InterestDisclosure** (JA) — Déclaration d'intérêts et procédure applicable. Identité : worldId + disclosureId. Attributs conceptuels : submittedAt, visibility, status.

## Associations internes
- OfficeDefinition (1) — habilite — Mandate (0..N). Mandat valide pour office/version.
- Jurisdiction (1) — borne — Mandate (0..N). Compétence située dans temps et espace.
- Mandate (1) — historise — MandateStatusHistory (1..N). Date d'effet distincte d'enregistrement.
- OfficeDefinition (1) — office A — OfficeIncompatibility (0..N). Association symétrique canonique, règle conditionnelle.
- OfficeDefinition (1) — office B — OfficeIncompatibility (0..N). A != B; même régime applicable.
- RuleVersion (1) — fonde — OfficeIncompatibility (0..N). Contrainte versionnée.
- Party (1) — admet — Membership (0..N). Adhésion temporelle.
- Party (1) — investit — Nomination (0..N). Décision distincte de candidature.
- Nomination (0..1) — justifie — Candidacy (0..N). Indépendant sans nomination; restriction d'usage selon pack.
- Election (1) — inscrit — Candidacy (0..N). Échéance et éligibilité.
- OfficeDefinition (1) — renouvelle — Election (0..N). Type de scrutin et office.
- Election (1) — reçoit — Ballot (0..N). Vote secret ou lot anonyme; poids à qualifier.
- Election (1) — certifie — CertifiedResult (0..N). Versions immuables; au plus une version applicable.
- CertifiedResult (0..1) — source élective — Mandate (0..N). Mandats non électifs via décision; résultat seul insuffisant.
- Candidacy (1) — planifie — CampaignActivity (0..N). Fenêtre campagne et agenda.
- Candidacy (1) — promet — CampaignCommitment (0..N). Engagement narratif, pas dette.
- CampaignActivity (0..1) — exprime — CampaignCommitment (0..N). Promesse attribuée et datée.
- Party (1) — décide — PartyDecision (0..N). Statut, congrès et décision interne.
- PartyDecision (0..N) — associe — Party (0..N). Alliance multilatérale exige décisions concordantes.
- Jurisdiction (1) — situe — Assembly (0..N). Institution compétente.
- Assembly (1) — convoque — Session (0..N). Quorum et calendrier.
- Session (0..1) — délibère — Bill (0..N). Projet peut exister avant séance.
- Bill (1) — modifie — Amendment (0..N). Version cible explicite.
- Session (1) — recueille — Vote (0..N). Vote admissible et objet versionné.
- Mandate (1) — autorise — Vote (0..N). Élu habilité au moment pertinent.
- Bill (1) — objet — Vote (0..N). Pas de double vote par objet/votant/version.
- Bill (1) — devient — EnactedAct (0..N). Acte versionné après adoption/entrée en vigueur.
- GovernmentComposition (0..N) — référence — Mandate (0..N). Composition ne confère pas d'autorité.
- CaseFile (1) — contient — AuditFinding (0..N). Preuve et contradiction.
- CaseFile (1) — tranche — Judgment (0..N). Versions, recours et exécutabilité.
- Judgment (1) — ordonne — Remedy (0..N). Propriétaire applique remède.

## Références externes (ne pas répliquer les entités)
- RuleVersion (1) — pondère — RelationshipModifier (0..N). Politique et version de calcul.
- WorldCountry (1) — applique — RuleVersion (1..N). Versions historisées par règle.
- WorldCountry (1) — institue — OfficeDefinition (0..N). Office distinct du titulaire.
- WorldCountry (1) — définit — Jurisdiction (0..N). Compétences liées au pays.
- Territory (0..N) — périmètre — Jurisdiction (0..N). Couverture selon pack et validité.
- Character (1) — titulaire — Mandate (0..N). Identité stable; incompatibilités à vérifier.
- WorldCountry (1) — reconnaît — Party (0..N). Statut selon procédure.
- Character (1) — adhère — Membership (0..N). Exclusivité selon pack, pas universelle.
- Character (1) — sollicite — Nomination (0..N). Période et statut.
- Character (1) — se présente — Candidacy (0..N). Voie autorisée.
- Constituency (1) — délimite — Election (0..N). Version et périmètre figés.
- AgendaReservation (0..1) — réserve — CampaignActivity (0..1). Référence PA; activité exécutée exige réservation si applicable.
- EnactedAct (1) — exécute — ExecutionPlan (0..N). Acte applicable avant plan autorisé.
- Character (1) — déclare — InterestDisclosure (0..N). Règle et accès applicables.
- EnactedAct (1) — autorise — Appropriation (0..N). Crédit distinct de trésorerie.
- CampaignActivity (0..1) — coût facultatif — FinancialObligation (0..N). Pas d'argent obligatoire dans tranche; fonds séparés.

Voir mcd-global.md, mcd-model.json et règles communes. Cardinalités non ratifiées.
