# GT — Geography & Territories v0.2
## Concepts
- **CountryPackManifest** (GT) — Version de contenu qualifiée, distincte du monde simulé. Identité : packId + version. Attributs : scenarioDate, status, manifestHash.
- **Territory** (GT) — Territoire de référence et hiérarchie administrative. Identité : packId + version + territoryId. Attributs : name, kind, validInterval.
- **BoundaryVersion** (GT) — Limites et validité du découpage. Identité : packId + version + boundaryId. Attributs : validInterval, sourceRef.
- **Constituency** (GT) — Circonscription versionnée. Identité : packId + version + constituencyId. Attributs : kind, validInterval.
- **ReferenceDataset** (GT) — Jeu de données de référence, provenance et licence. Identité : datasetId + version. Attributs : asOf, sourceRef, license, quality.
- **TerritorialCoverage** (GT) — Association versionnée territoire-circonscription, potentiellement partielle. Identité : packId + version + coverageId. Attributs : validInterval, coverageRef.
## Associations
- CountryPackManifest (1) — initialise — WorldCountry (0..N). Version de pack épinglée, aucun changement silencieux.
- CountryPackManifest (1) — définit — Territory (1..N). Références pack immuables par version.
- Territory (0..1) — parent administratif — Territory (0..N). Pas de cycle; parent dans même pack/version.
- Territory (1) — délimite — BoundaryVersion (0..N). Intervalles applicables et provenance.
- CountryPackManifest (1) — définit — Constituency (0..N). Circonscription versionnée.
- Territory (0..N) — compose — Constituency (0..N). Association de périmètre, pas égalité territoire/circonscription. Relation dérivée; ne pas persister en parallèle. [Dérivée via MC-TerritorialCoverage]
- CountryPackManifest (0..N) — s'appuie sur — ReferenceDataset (1..N). Version et licence; relation de provenance.
- Territory (1) — localise — Cohort (0..N). Territoire du pack référencé par WorldCountry.
- Territory (0..N) — périmètre — Jurisdiction (0..N). Couverture selon pack et validité.
- Constituency (1) — délimite — Election (0..N). Version et périmètre figés.
- Territory (1) — couvre — TerritorialCoverage (0..N). Même pack/version.
- Constituency (1) — délimite — TerritorialCoverage (1..N). Au moins une couverture à qualification.
## Dispositions initiales
- GT.CountryPackManifest: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- GT.Territory: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- GT.BoundaryVersion: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- GT.ConstituencyRef: REFERENCE — Référence versionnée de circonscription.
- GT.ReferenceDataset: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
