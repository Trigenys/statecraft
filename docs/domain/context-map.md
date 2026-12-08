# D01 — Context map, frontières de cohérence
Source REALMS.md et docs/domain/realms.json, main 8f60b3442c404be8428242b737962b8cc2c2637d. Les 20 realms + UX sont conservés. Une frontière logique de responsabilité n'impose ni microservice ni table. P05 contrats READ/COMMAND/EVENT, D01 actions internes et publications. CL est autorité des mandats, EP certifie, LG délibère, PF possède comptes, CA identité/mémoire, PD cohortes, CN scènes. 

## Relations structurantes
- GT fournit un Published Language versionné de packs et références; chaque domaine qualifie ses règles applicables. Pas de dépendance à un pack mutable.
- CL fournit décision d'autorité à EP/LG/PA/PF; lecture pure puis revérification à mutation. Aucune délégation de décision légale à CN.
- EP publie résultat certifié; CL décide installation; LG projette la composition. Réaction future de CA/CN selon événement accessible.
- LG publie acte applicable; PF instruit crédit, PA exécution, IP réception; ledger central, commandes idempotentes. Les frontières d'atomicité et compensation sont ouvertes HS-03.
- PD/CA/MO distinguent cohortes, individus et connaissances; MM publie effets, PD applique observations connues. HS-02/06.
- CN consomme projections filtrées; intentions envoyées à propriétaires; WT séquence phases et échéances. SP capture watermark cohérent, ne possède pas faits métier. UX ne mute jamais directement un realm.

Voir event-storming.md, domain-model.json et context-map.mmd. Les patterns de contexte sont des candidats de conception; pas d'ADR technique imposé.