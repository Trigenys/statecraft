# Machines à états D01 — baseline P06 et transitions candidates

## SM-01 — Affiliation (EP)
Initial : NONE. États : NONE, REQUESTED, MEMBER, REFUSED, EXITED.
- NONE → REQUESTED : Demande admissible
- REQUESTED → MEMBER : Admission statutaire
- REQUESTED → REFUSED : Refus motivé
- REFUSED → REQUESTED : Nouvelle demande permise
- MEMBER → EXITED : Démission ou exclusion selon statuts
- EXITED → REQUESTED : Nouvelle voie admissible

## SM-02 — Candidature (EP)
Initial : DRAFT. États : DRAFT, SUBMITTED, REGISTERED, REJECTED, WITHDRAWN, CLOSED.
- DRAFT → SUBMITTED : Dossier avant échéance
- SUBMITTED → REGISTERED : Conditions et voie validées
- SUBMITTED → REJECTED : Condition manquante
- REJECTED → DRAFT : Correction encore permise
- REGISTERED → WITHDRAWN : Retrait autorisé
- REGISTERED → CLOSED : Clôture du scrutin

## SM-03 — Scrutin (EP)
Initial : SCHEDULED. États : SCHEDULED, OPEN, CLOSED, COUNTED, CERTIFIED, DISPUTED, CANCELLED.
- SCHEDULED → OPEN : Date et procédure
- OPEN → CLOSED : Clôture
- CLOSED → COUNTED : Dépouillement
- COUNTED → CERTIFIED : Certification applicable
- COUNTED → DISPUTED : Contestation recevable
- DISPUTED → COUNTED : Nouveau dépouillement autorisé
- DISPUTED → CANCELLED : Annulation autorisée
- CERTIFIED → DISPUTED : Recours applicable sans effacer résultat initial

## SM-04 — Mandat (CL)
Initial : PENDING. États : PENDING, ACTIVE, SUSPENDED, ENDED.
- PENDING → ACTIVE : Installation légale
- PENDING → ENDED : Installation impossible
- ACTIVE → SUSPENDED : Suspension autorisée
- SUSPENDED → ACTIVE : Levée applicable
- ACTIVE → ENDED : Terme ou cessation légale
- SUSPENDED → ENDED : Cessation légale

## SM-05 — Acte délibératif (LG)
Initial : DRAFT. États : DRAFT, SUBMITTED, DELIBERATION, ADOPTED, REJECTED, EFFECTIVE, WITHDRAWN.
- DRAFT → SUBMITTED : Recevabilité
- SUBMITTED → DELIBERATION : Inscription à ordre du jour
- DELIBERATION → DELIBERATION : Amendement versionné
- DELIBERATION → ADOPTED : Majorité requise
- DELIBERATION → REJECTED : Seuil non atteint
- DELIBERATION → WITHDRAWN : Retrait permis
- ADOPTED → EFFECTIVE : Promulgation et date applicables

## SM-06 — Engagement budgétaire (PF)
Initial : REQUESTED. États : REQUESTED, RESERVED, REJECTED, PARTLY_PAID, SETTLED, CANCELLED.
- REQUESTED → RESERVED : Crédit et autorité
- REQUESTED → REJECTED : Refus atomique
- RESERVED → PARTLY_PAID : Paiement partiel
- PARTLY_PAID → PARTLY_PAID : Paiement partiel valide
- RESERVED → SETTLED : Règlement total
- PARTLY_PAID → SETTLED : Solde réglé
- RESERVED → CANCELLED : Libération autorisée
- PARTLY_PAID → CANCELLED : Annulation du reliquat uniquement

## SM-07 — Tâche et délégation (PA)
Initial : OPEN. États : OPEN, OFFERED, ASSIGNED, RUNNING, BLOCKED, DONE, EXPIRED, CANCELLED.
- OPEN → OFFERED : Proposition
- OFFERED → OPEN : Refus du collaborateur
- OFFERED → ASSIGNED : Acceptation et créneau
- ASSIGNED → RUNNING : Début autorisé
- RUNNING → BLOCKED : Obstacle
- BLOCKED → RUNNING : Reprise
- RUNNING → DONE : Résultat vérifié
- OPEN → EXPIRED : Échéance
- OFFERED → EXPIRED : Échéance
- ASSIGNED → CANCELLED : Annulation autorisée
- BLOCKED → CANCELLED : Annulation autorisée

## SM-08 — Projet physique (IP)
Initial : PROPOSED. États : PROPOSED, AUTHORIZED, EXECUTING, DELAYED, RECEIVED, REJECTED, CANCELLED.
- PROPOSED → AUTHORIZED : Acte et financement
- PROPOSED → REJECTED : Refus
- AUTHORIZED → EXECUTING : Ordre de service
- EXECUTING → DELAYED : Obstacle
- DELAYED → EXECUTING : Reprise
- EXECUTING → RECEIVED : Livraison vérifiée
- EXECUTING → CANCELLED : Arrêt légal
- DELAYED → CANCELLED : Arrêt légal

## SM-09 — Scène narrative (CN)
Initial : CANDIDATE. États : CANDIDATE, PRESENTED, CHOICE_PENDING, RESOLVED, EXPIRED, WITHDRAWN.
- CANDIDATE → PRESENTED : Préconditions et budget narratif
- CANDIDATE → EXPIRED : Échéance
- PRESENTED → CHOICE_PENDING : Choix soumis au propriétaire
- PRESENTED → EXPIRED : Échéance ou refus sans commande
- CHOICE_PENDING → RESOLVED : Résultat métier reçu, succès ou refus
- PRESENTED → WITHDRAWN : Précondition disparue

## SM-10 — Sauvegarde (SP)
Initial : REQUESTED. États : REQUESTED, CAPTURED, VALIDATED, PUBLISHED, REJECTED.
- REQUESTED → CAPTURED : Point de coupe cohérent
- CAPTURED → VALIDATED : Intégrité et compatibilité
- CAPTURED → REJECTED : Validation échouée
- VALIDATED → PUBLISHED : Publication atomique
- VALIDATED → REJECTED : Écriture échouée

Voir LC-01–22 dans event-storming.md pour précisions candidates. Campagne/investiture et transaction inter-agrégats nécessitent qualification supplémentaire.
