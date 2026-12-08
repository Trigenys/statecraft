# D01 — Cohérence transactionnelle et ordre logique
Issue #16; candidate conventions, not a production implementation. Extends DC-01–05; no gate or scope approval.

## DC-06 — Crédit, obligation, paiement, réception (HS-03)
PF possède le crédit, l'engagement, les obligations financières et le journal unique. Réserver réduit le disponible, pas la trésorerie. Paiement sur obligation unique réduit le restant engagé et augmente le payé net dans la même unité de cohérence PF que les écritures. PA conserve tâche et état de rapprochement, IP conserve réception et capacité. Un échec de paiement ne confirme pas une livraison; une réception ne prouve pas un paiement. Un contrat peut prévoir avance ou règlement après réception. Une annulation libère uniquement le reliquat; remboursement par transaction compensatrice référencée. Aucune suppression d'écriture. Les transitions inter-domaines sont reprises par identifiants stables, événements commis et accusés de rapprochement; aucune prétention de transaction distribuée atomique.

Conséquences MCD : Appropriation 1—N Commitment; Commitment 1—N FinancialObligation; obligation 1—N PaymentAllocation; JournalTransaction 1—N Posting; références de Task et DeliveryMilestone distinctes. Les montants exacts et les cas avance/remboursement seront précisés D03/D05.

Limite : Modèle fixture entier mono-devise, paiement partiel et annulation de reliquat seulement. Retours, taux de change, concurrence réelle et crash à qualifier.

## DC-07 — Agenda, délégation et réservation (HS-04)
PA possède la réservation d'un créneau et la relation mission/responsable; CA possède identité et disponibilité de base. Une offre ne bloque pas irrévocablement un créneau. À acceptation, vérifier tâche ouverte, offre non expirée, acteur disponible, durée positive et absence de chevauchement sur [début,fin). Réserver et assigner dans une seule frontière de cohérence PA; si échec, ni assignment ni réservation. Refus ou annulation libère seulement la réservation concernée. Expiration d'offre ne vaut pas tâche exécutée. Une mission peut rester ouverte pour une autre offre; changement de mandat impose revalidation.

Conséquences MCD : Task, DelegationOffer, AgendaReservation, ActorAvailabilityRef, TaskStatusHistory; une offre référence exactement une tâche et un acteur; unicité d'affectation active et non-chevauchement à garantir D05.

Limite : Exclusion mutuelle réelle, réservations récurrentes et exécution simultanée non qualifiées.

## DC-08 — État canonique, journal et point de coupe (HS-08)
SP détient l'enveloppe de sauvegarde, pas les faits des domaines. Une génération référence monde, versions moteur/pack/règles, état canonique des agrégats, échéances, reçus nécessaires, connaissance/mémoire, watermark et intégrité. Capturer uniquement à frontière de phase sans transition partielle. Journal financier et historique métier significatif sont conservés selon obligations de jeu; projections recalculables sont identifiées comme telles; journal technique de rejeu peut être borné si checkpoint et politique de conservation validés. Restaurer dans un candidat isolé, valider références/version/intégrité puis activer; interruption conserve génération antérieure. Ne pas supposer event sourcing intégral ni stockage SQL systématique.

Conséquences MCD : SaveGeneration, ContentVersionRef, SnapshotComponent, EventWatermark, CommandReceipt, ScheduledWork; références autoritatives et projections recensées séparément.

Limite : La fixture vérifie le protocole logique, pas les écritures réelles, fsync, migration, corruption physique ou rétention.

## DC-09 — Ordonnancement des réactions et reprise (HS-05)
Proposition de cinq phases par fenêtre logique : échéances et autorité, intentions autonomes, exécution propriétaire, publication/observation, sélection narrative. Une commande issue d'une politique doit viser une phase strictement future selon (tick,phase); si la phase cible est passée, reporter à la prochaine fenêtre admissible. Clé canonique (tick,phase,priority,sequence,id), priorité déclarée et non secrète. Capacité de traitement bornée; reporter sans perdre le travail dû, marquer backlog. Les IDs de causalité et de reçu empêchent double application; si commande en conflit, refus durable et reprise explicite. Le watermark décrit seulement les faits commis.

Conséquences MCD : PhaseRef, ScheduledWork, CommandReceipt, DomainEventEnvelope, CausalLink; relation événement→intention→commande→reçu; état de file et échéance distingués.

Limite : Ordre exact des règles légales simultanées, justice temporelle, budget de chaîne et déterminisme multiplateforme à qualifier R01/A02.

## Contrats de cohérence
- PF: appropriation available = authorized − paid net − outstanding commitments. A single financial mutation must reconcile reservation, journal and receipt. PA/IP observe committed outcomes, not half-completed financial state. Refund, advance and physical delivery are separate events; fixture does not test refunds.
- PA: uniqueness of active assignment and overlap exclusion are tested sequentially only; concurrent acceptance requires isolation tests in D05.
- SP: preserve last valid generation, validate candidate before activation; no physical durability claim.
- WT: strict future phase for derived work, stable ordering; bounded queues, dead-letter/recovery and causal graph still need detailed design.

## Proof
33 assertions executed in a small JS fixture. The reproducible script is provided, not executed via native CI. No schema, DB or engine changes. All decisions remain candidates for D02 drafts; no closing hotspots by documentation alone.
