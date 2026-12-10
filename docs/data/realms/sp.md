# SP — Multiplayer & Persistence
MCD candidat, propriétaire logique SP.

- **SaveEnvelope** (SP) — Génération validée, versions et watermark. Identité : worldId + saveId. Attributs conceptuels : integrity, watermark, status.
- **SnapshotComponent** (SP) — Composant de capture à point cohérent. Identité : worldId + saveId + componentId. Attributs conceptuels : realm, version, integrity.
- **MigrationRecord** (SP) — Migration validée et provenance. Identité : worldId + migrationId. Attributs conceptuels : fromVersion, toVersion, status.
- **SessionRef** (SP) — Session de jeu ou synchronisation. Identité : worldId + sessionId. Attributs conceptuels : status, mode.
- **ReplayManifest** (SP) — Versions, état initial et référence commandes pour rejeu. Identité : worldId + replayId. Attributs conceptuels : engineVersion, contentVersion, seed.

## Associations
- WorldSession (1) — capture — SaveEnvelope (0..N). Génération validée et point de coupe.
- SaveEnvelope (1) — contient — SnapshotComponent (1..N). Composants au même watermark.
- SaveEnvelope (1) — migre — MigrationRecord (0..N). Ancienne génération préservée; nouvelle référence.
- WorldSession (1) — ouvre — SessionRef (0..N). Session de jeu, pas source d'autorité.
- WorldSession (1) — rejoue — ReplayManifest (0..N). Versions, commandes, état initial.
- ReplayManifest (0..1) — référence — SaveEnvelope (0..N). Rejeu et sauvegarde distincts.

## Concepts initiaux
- SP.SaveEnvelope: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.SnapshotRef: REFERENCE — Référence à composant de sauvegarde cohérent.
- SP.MigrationRecord: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.SessionRef: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
- SP.ReplayManifest: ENTITY_CANDIDATE — Concept doté d'une identité logique et d'un cycle de vie candidat.
