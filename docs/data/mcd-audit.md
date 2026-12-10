# Audit transversal MCD v0.2
Source fe35ff7aed14b6d443e40e26e009877200d8c548. Audit de conception sur 20 realms. 35 corrections explicites, 7 relations directes reclassées dérivées. Pas de suppression d'identifiant ni de nouvelle fonctionnalité. 

- MA-066 : Délibération multi-séances.
- MA-093 : Évite de rendre toute obligation fiscale.
- MA-113 : Évite de rendre toute obligation salariale.
- MA-095 : Évite source marché public obligatoire pour toute dette.
- MA-094 : Évite source dette obligatoire.
- MA-120 : Minimum conditionnel selon état.
- MA-016 : Ménage non limité à une cohorte démographique.
- MA-123 : Information privée et faits non publiés.
- MA-154 : Rejeu non exclusif.
- MA-055 : Secret et choix de scrutin.
- MA-070 : Vote non limité à une loi.
- MA-069 : Évite double vote par mandats multiples.
- MA-132 : Version juridique.
- MC-HouseholdCohortWeight : Composante de population anonyme représentée par ménage, poids par cohorte
- MC-ElectorateSnapshot : Photographie figée des effectifs admissibles et préférences au scrutin
- MC-ElectionOption : Option admissible de scrutin: candidat, liste, blanc ou autre selon pack
- MC-ResultAllocation : Décompte et attribution de sièges par option, reliés au résultat certifié
- MC-PartyStatuteVersion : Statuts applicables et règles internes historiques
- MC-VoteSubject : Objet de vote versionné: texte, amendement, confiance, nomination ou autre procédure
- MC-TaskAssignment : Affectation effective d'une mission, distincte de l'offre et réservation
- MC-AccountOwner : Identité logique typée du titulaire de compte, référence à propriétaire métier unique
- MC-ObligationSource : Provenance typée d'obligation, sans multiplier les soldes ou créer obligation fictive
- MC-ProductDefinition : Catalogue versionné des biens et services et unités compatibles
- MC-ProductionMovement : Quantité d'intrant consommé ou de produit généré, traçable par lot
- MC-AllocationDelivery : Preuve de livraison ou exécution d'une allocation, distincte du règlement PF
- MC-InformationRecipient : Sujet d'accès typé acteur, rôle ou groupe; droits applicables à date
- MC-AssetCapacityContribution : Part de capacité d'un actif allouée à un service, datée et bornée
- MC-AssetIncidentImpact : Impact physique décidé par IP sur actif, attribué à incident et modèle
- MC-TreatyParty : Participation temporelle à une version de traité
- MC-InternationalMembership : Adhésion temporelle à organisation internationale
- MC-SceneParticipant : Participation et rôle dans scène; accès et disponibilité
- MC-RelationshipAssessment : Évaluation décisionnelle significative d'une relation en contexte; non nécessaire pour chaque tick
- MC-TerritorialCoverage : Association versionnée territoire-circonscription, potentiellement partielle
- MC-SaveVersionBinding : Version exacte de moteur, pack, règle ou format référencée par génération
- MA-055 : Clarification.

## Limites
- Exact country law, quantitative weighting and cardinality conditional on pack remain open.
- Typed unions and polymorphic source alternatives require explicit logical normalization in D03.
- No SQL, no physical schema, no claim of independent semantic acceptance.
