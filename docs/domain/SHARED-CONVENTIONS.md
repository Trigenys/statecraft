# D01 — Conventions transverses pour les brouillons de MCD
2026-12-08 · issue #16 · source c4060be440e542719601e1c84b3b8f1f21e01b15.
Propositions pour éviter les divergences entre sessions. Les points ci-dessous sont documentés et illustrés, pas ratifiés comme clôturés. D02 peut préparer des brouillons sous ces hypothèses; validation globale après arbitrage des hotspots. Aucune table ni stack imposée.

## DC-01 — Identité, monde et cohorte (HS-02)
Toute identité simulée appartient à un worldId stable; personnage nommé compte comme une personne dans une cohorte. La cohorte conserve un total entier incluant les nommés; résiduel anonyme = total - nombre des nommés vivants. Les représentations pondérées décrivent uniquement le résiduel, jamais les nommés à nouveau. Une promotion anonyme→nommé ne modifie pas le total. Naissance, décès et mobilité sont des flux explicites; une migration interne conserve le total global. Réconciliation avant publication d'une phase.

Conséquences MCD : Character, Cohort, CohortMembership temporelle, DemographicFlow, RepresentativeWeight; identité synthétique, pas de personnes réelles.

Limite : Modèle de pondération et micro-macro à qualifier R03; fixtures unitaires seulement.

Statut : PROPOSED_FOR_D02_DRAFT

## DC-02 — Temps, mandat et version (HS-07)
Instants logiques entiers monotones par monde, intervalles [validFrom, validTo), null = fin ouverte. À un instant t, actif si début <= t < fin et état ACTIVE. Toute commande vérifie l'office, le territoire, la version de règle applicable et les incompatibilités au commit. Une correction crée un nouvel enregistrement/version; le résultat certifié initial reste consultable. Ne pas confondre date d'effet et date d'enregistrement.

Conséquences MCD : OfficeDefinition, Jurisdiction, Mandate, MandateStatusHistory, RuleVersion, CertifiedResultVersion, incompatibility relation; validité et enregistrement séparés.

Limite : Règles exactes des incompatibilités, suspensions, recours et offices dépendent du pack; atomicité des contraintes temporelles à qualifier D05.

Statut : PROPOSED_FOR_D02_DRAFT

## DC-03 — Fait, assertion et connaissance (HS-06)
Le fait canonique conserve sa source propriétaire. Une assertion cite un fait ou une source et peut être fausse, incertaine ou contradictoire. Une observation relie acteur ou groupe à assertion accessible, avec instant d'exposition. Une projection de joueur n'inclut que les informations publiques déjà publiées ou les observations autorisées et connues à asOf; les droits actuels sont revérifiés pour les informations protégées. Ne pas inférer un fait caché d'une assertion; le narrateur ne reçoit pas l'état omniscient.

Conséquences MCD : DomainFactRef, InformationClaim, Publication, AccessGrant, Observation, MemoryRef, ChronicleEntry. Les assertions sont distinctes des faits; référence source et visibilité.

Limite : Politiques exactes de divulgation et mémoire après perte d'accès à décider; projection filtrée conservatrice dans fixture.

Statut : PROPOSED_FOR_D02_DRAFT

## DC-04 — Ressources de campagne (HS-09)
Séparer temps, argent personnel, compte de parti/campagne et fonds publics. Recommandation tranche: activités fictives à coût de temps uniquement tant que comptabilité de campagne non qualifiée; toute activité monétaire exige compte dédié, autorisation applicable et transaction PF. Aucune utilisation automatique de fonds publics. Les engagements narratifs ne sont ni contrats ni crédits.

Conséquences MCD : CampaignActivity, CampaignCommitment, AgendaReservation, AccountOwnerRef, FinancialObligationRef optionnelle. Prévoir relations sans exiger monétisation du slice.

Limite : Choix temps seul proposé, non ratifié; conserver SC-F-P12 et critère financement si applicable. Règles pays et finance à qualifier.

Statut : PROPOSED_SCOPE_DECISION

## DC-05 — Convention d'ordre et de causalité (HS-05)
Chaque commande, fait et échéance a worldId, identifiant stable, tick, phase, version et corrélation/causalité. Fait commis avant politique, politique produit commande pour une phase autorisée ultérieure. Aucun effet par appel mutateur récursif; file ordonnée par clé logique stable et déduplication. Les limites exactes de phase, priorité et budget sont à qualifier.

Conséquences MCD : CommandReceipt, DomainEventEnvelope, ScheduledWork, CausalRef; références vers agrégats propriétaires, pas journal universel imposé.

Limite : Ne fixe pas algorithme, isolation, stockage des événements ni transaction distribuée.

Statut : PROPOSED_FOR_D02_DRAFT

## Répartition D02 proposée
- Institutions : CL/EP/LG/JA, références GT et CA; travailler sur identité, version, temporalité et résultats.
- Économie : PF/MM/EE/BM/IP/DT; propriété du ledger unique et rapprochement obligations/livraisons.
- Société : PD/CA/SO/MO/CN/EC; distinction nommés/résiduel, faits/assertions/connaissance.
- Intégration : WT/GT/PA/SP et UX transverse; temps, packs, tâches, références et persistence; consolider les cardinalités croisées.
Ces sous-domaines sont des brouillons du lot D02, non des lots supplémentaires. HS-03/04/08 et règles pays restent ouverts. Le modèle global ne sera pas figé sur ces seules fixtures. Le test de compatibilité inter-domaines et la réconciliation exhaustive des 83 contrats P05 restent à faire.

## Qualification des conventions
26 assertions JS effectivement évaluées. Voir convention-checks.json. Fixtures synthétiques; elles vérifient seulement les quatre familles de règles exemplifiées. DC-05 reste une convention non exécutée. Le script Node reproductible n'a pas été exécuté en CI. Ne pas confondre avec des tests du moteur.
