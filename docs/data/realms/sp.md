# SP — Multiplayer & Persistence v0.2
## Concepts
- **SaveEnvelope** (SP) — Génération validée, versions et watermark. Identité : worldId + saveId. Attributs : integrity, watermark, status.
- **SnapshotComponent** (SP) — Composant de capture à point cohérent. Identité : worldId + saveId + componentId. Attributs : realm, version, integrity.
- **MigrationRecord** (SP) — Migration validée et provenance. Identité : worldId + migrationId. Attributs : fromVersion, toVersion, status.
- **SessionRef** (SP) — Session de jeu ou synchronisation. Identité : worldId + sessionId. Attributs : status, mode.
- **ReplayManifest** (SP) — Versions, état initial et référence commandes pour rejeu. Identité : worldId + replayId. Attributs : engineVersion, contentVersion, seed.
- **SaveVersionBinding** (SP) — Version exacte de moteur, pack, règle ou format référencée par génération. Identité : worldId + saveId + bindingId. Attributs : kind, version, contentHash.
## Associations
- WorldSession (1) — capture — SaveEnvelope (0..N). Génération validée et point de coupe.
- SaveEnvelope (1) — contient — SnapshotComponent (1..N). Composants au même watermark.
- SaveEnvelope (1) — migre — MigrationRecord (0..N). Ancienne génération préservée; nouvelle référence.
- WorldSession (1) — ouvre — SessionRef (0..N). Session de jeu, pas source d'autorité.
- WorldSession (1) — rejoue — ReplayManifest (0..N). Versions, commandes, état initial.
- ReplayManifest (0..N) — référence — SaveEnvelope (0..N). Une sauvegarde peut servir de référence à plusieurs replays; replay peut comparer plusieurs générations.
- SaveEnvelope (1) — épingle — SaveVersionBinding (1..N). Toutes versions requises; pas de référence flottante.
## Dispositions initiales
- SP.SaveEnvelope: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.SnapshotRef: REFERENCE — Référence à composant de sauvegarde cohérent.
- SP.MigrationRecord: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.SessionRef: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.ReplayManifest: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
