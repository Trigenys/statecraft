# EP — modèle logique candidat v0.8

## party
PK: world_id, party_id

- `world_id` : ID / REQUIRED — MC-Party.worldId
- `party_id` : ID / REQUIRED — MC-Party.partyId
- `recognition_status` : DOMAIN_CODE / TO_QUALIFY — MC-Party.recognitionStatus
- `statute_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-Party.statuteVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `world_country_045_country_instance_id` : ID / REQUIRED — MA-045

- FK MA-045: (world_id, world_country_045_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK D03-PARTY-CURRENT-STATUTE: (world_id, party_id, statute_version) → party_statute_version(world_id, party_id, version) requise
- Unique (world_id, party_id, statute_version) — always ; Candidate exact current statute reference superkey


## membership
PK: world_id, membership_id

- `world_id` : ID / REQUIRED — MC-Membership.worldId
- `membership_id` : ID / REQUIRED — MC-Membership.membershipId
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Membership.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-Membership.validInterval
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Membership.status ; {"values":["NONE","REQUESTED","MEMBER","REFUSED","EXITED"],"source":"SM-01; membership record lifecycle applicability pending"}
- `party_046_party_id` : ID / REQUIRED — MA-046
- `character_047_character_id` : ID / REQUIRED — MA-047

- FK MA-046: (world_id, party_046_party_id) → party(world_id, party_id) requise
- FK MA-047: (world_id, character_047_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## nomination
PK: world_id, nomination_id

- `world_id` : ID / REQUIRED — MC-Nomination.worldId
- `nomination_id` : ID / REQUIRED — MC-Nomination.nominationId
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Nomination.status ; {"values":["SUBMITTED","ACCEPTED","REFUSED"],"source":"LC-02/ES-20; new attempt new identity","transitions":[["SUBMITTED","ACCEPTED"],["SUBMITTED","REFUSED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `decided_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Nomination.decidedAt ; {"rule":"Present iff ACCEPTED or REFUSED","source":"LC-02","representation":"nonnegative exact logical instant"}
- `party_048_party_id` : ID / REQUIRED — MA-048
- `character_049_character_id` : ID / REQUIRED — MA-049

- FK MA-048: (world_id, party_048_party_id) → party(world_id, party_id) requise
- FK MA-049: (world_id, character_049_character_id) → character(world_id, character_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, nomination_id, character_049_character_id) — always ; EP same nominee candidate superkey
- Contrainte candidate : decided_at present iff ACCEPTED/REFUSED

## candidacy
PK: world_id, candidacy_id

- `world_id` : ID / REQUIRED — MC-Candidacy.worldId
- `candidacy_id` : ID / REQUIRED — MC-Candidacy.candidacyId
- `route` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Candidacy.route ; {"values":["PARTY_NOMINATION","INDEPENDENT"],"rule":"NEW-GAME: must be enabled by pinned electoral procedure; independent not universally legal","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Candidacy.status ; {"values":["DRAFT","SUBMITTED","REGISTERED","REJECTED","WITHDRAWN","CLOSED"],"source":"docs/domain/state-machines.md"}
- `registered_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-Candidacy.registeredAt ; {"rule":"Absent before successful registration; retained after WITHDRAWN or CLOSED; rejected/draft attempts do not register","source":"SM-02","representation":"nonnegative exact logical instant"}
- `character_050_character_id` : ID / REQUIRED — MA-050
- `nomination_051_nomination_id` : ID / OPTIONAL_GROUP — MA-051
- `election_052_election_id` : ID / REQUIRED — MA-052

- FK MA-050: (world_id, character_050_character_id) → character(world_id, character_id) requise
- FK MA-051: (world_id, nomination_051_nomination_id, character_050_character_id) → nomination(world_id, nomination_id, character_049_character_id) optionnelle ; optional nomination_051_nomination_id
- FK MA-052: (world_id, election_052_election_id) → election(world_id, election_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, candidacy_id, election_052_election_id) — always ; EP same election reference superkey
- Contrainte candidate : registered_at required for REGISTERED/WITHDRAWN/CLOSED
- Contrainte candidate : Route permitted by exact election rule; PARTY_NOMINATION requires accepted nomination of same character; INDEPENDENT requires no nomination and explicit permission.

## election
PK: world_id, election_id

- `world_id` : ID / REQUIRED — MC-Election.worldId
- `election_id` : ID / REQUIRED — MC-Election.electionId
- `open_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Election.openAt ; {"rule":"Scheduled opening bound, required for scheduled election; not actual event time","source":"SM-03/LC-04","representation":"nonnegative exact logical instant"}
- `close_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-Election.closeAt ; {"rule":"Scheduled closing bound strictly after open_at; actual closure recorded as fact","source":"SM-03/LC-05","representation":"nonnegative exact logical instant"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Election.status ; {"values":["SCHEDULED","OPEN","CLOSED","COUNTED","CERTIFIED","DISPUTED","CANCELLED"],"source":"docs/domain/state-machines.md"}
- `office_definition_053_office_id` : ID / REQUIRED — MA-053
- `office_definition_053_version` : VERSION_TOKEN / REQUIRED — MA-053
- `constituency_054_pack_id` : ID / REQUIRED — MA-054
- `constituency_054_version` : VERSION_TOKEN / REQUIRED — MA-054
- `constituency_054_constituency_id` : ID / REQUIRED — MA-054
- `rule_version_rule_id` : ID / REQUIRED — MC-Election.ruleVersionRef
- `rule_version_version` : VERSION_TOKEN / REQUIRED — MC-Election.ruleVersionRef

- FK MA-053: (world_id, office_definition_053_office_id, office_definition_053_version) → office_definition(world_id, office_id, version) requise
- FK MA-054: (constituency_054_pack_id, constituency_054_version, constituency_054_constituency_id) → constituency(pack_id, version, constituency_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-Election.ruleVersionRef: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) requise

- Contrainte candidate : open_at < close_at when schedule exists; no casting outside authorized window
- Contrainte candidate : RG-01: catalogue constituency_054_pack_id/constituency_054_version must equal pin of owner resolved through MA-053 → MA-035; no inference by matching pack alone

## ballot
PK: world_id, ballot_id

- `world_id` : ID / REQUIRED — MC-Ballot.worldId
- `ballot_id` : ID / REQUIRED — MC-Ballot.ballotId
- `weight` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Ballot.weight ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `validity` : TAGGED_VALUE_CONTRACT / REQUIRED_CANDIDATE — MC-Ballot.validity ; {"schema":"BALLOT_VALIDITY_V1","variants":[{"kind":"VALID","required":[]},{"kind":"INVALID","required":["reason_code"]}],"rule":"Reason codes and blank/null vote handling from pinned electoral rule; no secret voter identity","source":"RG-17/LC-06"}
- `election_055_election_id` : ID / REQUIRED — MA-055
- `choice_option_option_id` : ID / OPTIONAL_GROUP — MA-160

- FK MA-055: (world_id, election_055_election_id) → election(world_id, election_id) requise
- FK MA-160: (world_id, election_055_election_id, choice_option_option_id) → election_option(world_id, election_id, option_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : Choice option same election; missing only for invalid ballot as defined by pack

## certified_result
PK: world_id, election_id, result_version

- `world_id` : ID / REQUIRED — MC-CertifiedResult.worldId
- `election_id` : ID / REQUIRED — MC-CertifiedResult.electionId
- `result_version` : VERSION_TOKEN / REQUIRED — MC-CertifiedResult.resultVersion
- `certified_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CertifiedResult.certifiedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"RG-06/RG-17"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CertifiedResult.status ; {"values":["CERTIFIED","SUPERSEDED"],"source":"RG-06/RG-17/DC-02; payload immutable; supersession recorded separately in owner history","transitions":[["CERTIFIED","SUPERSEDED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `electorate_snapshot_158_snapshot_version` : VERSION_TOKEN / REQUIRED — MA-158
- `rule_version_rule_id` : ID / REQUIRED — MC-CertifiedResult.ruleVersionRef
- `rule_version_version` : VERSION_TOKEN / REQUIRED — MC-CertifiedResult.ruleVersionRef

- FK MA-056: (world_id, election_id) → election(world_id, election_id) requise
- FK MA-158: (world_id, election_id, electorate_snapshot_158_snapshot_version) → electorate_snapshot(world_id, election_id, snapshot_version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-CertifiedResult.ruleVersionRef: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) requise



## campaign_activity
PK: world_id, activity_id

- `world_id` : ID / REQUIRED — MC-CampaignActivity.worldId
- `activity_id` : ID / REQUIRED — MC-CampaignActivity.activityId
- `window_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CampaignActivity.window
- `window_to` : LOGICAL_INSTANT / OPTIONAL — MC-CampaignActivity.window
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CampaignActivity.status ; {"values":["PLANNED","COMPLETED","CANCELLED"],"source":"DC-04/LC-03; candidate activity within authorized time","transitions":[["PLANNED","COMPLETED"],["PLANNED","CANCELLED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `resource_ref` : REFERENCE_PROJECTION / DERIVED_CANDIDATE — MC-CampaignActivity.resourceRef ; {"rule":"Derived resource view: MA-061 exact agenda reservation; optional PF obligations via MA-097 and obligation_source. Time-only activity supported, money never inferred; monetary extension requires PF guard.","paths":["MA-061","MA-097"],"qualification":"Candidate no duplicated resource column"}
- `candidacy_058_candidacy_id` : ID / REQUIRED — MA-058
- `agenda_reservation_061_reservation_id` : ID / OPTIONAL_GROUP — MA-061

- FK MA-058: (world_id, candidacy_058_candidacy_id) → candidacy(world_id, candidacy_id) requise
- FK MA-061: (world_id, agenda_reservation_061_reservation_id) → agenda_reservation(world_id, reservation_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- Unique (world_id, agenda_reservation_061_reservation_id) — reference present ; MA-061
- Contrainte candidate : window_to absent ou strictement supérieur à window_from
- Contrainte candidate : Resource projection never creates payment, booking or balance.

## campaign_commitment
PK: world_id, pledge_id

- `world_id` : ID / REQUIRED — MC-CampaignCommitment.worldId
- `pledge_id` : ID / REQUIRED — MC-CampaignCommitment.pledgeId
- `promised_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-CampaignCommitment.promisedAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"DC-04"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-CampaignCommitment.status ; {"values":["OPEN","FULFILLED","WITHDRAWN"],"rule":"DC-04; narrative pledge not obligation; overdue derived from deadline","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `due_at` : LOGICAL_INSTANT / CONDITIONAL_CANDIDATE — MC-CampaignCommitment.dueAt ; {"rule":"Optional explicit promise deadline, not a financial due date","source":"DC-04","representation":"nonnegative exact logical instant"}
- `candidacy_059_candidacy_id` : ID / REQUIRED — MA-059
- `campaign_activity_060_activity_id` : ID / OPTIONAL_GROUP — MA-060

- FK MA-059: (world_id, candidacy_059_candidacy_id) → candidacy(world_id, candidacy_id) requise
- FK MA-060: (world_id, campaign_activity_060_activity_id) → campaign_activity(world_id, activity_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## party_decision
PK: world_id, decision_id

- `world_id` : ID / REQUIRED — MC-PartyDecision.worldId
- `decision_id` : ID / REQUIRED — MC-PartyDecision.decisionId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-PartyDecision.kind ; {"values":["ADMISSION","NOMINATION"],"rule":"ES-18/20 supported local entry decisions; coalition/foundation not included","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-PartyDecision.status ; {"values":["PENDING","ACCEPTED","REFUSED"],"rule":"ES-18/20 internal decision separate from election registration","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `party_062_party_id` : ID / REQUIRED — MA-062
- `party_statute_version_165_version` : VERSION_TOKEN / REQUIRED — MA-165

- FK MA-062: (world_id, party_062_party_id) → party(world_id, party_id) requise
- FK MA-165: (world_id, party_062_party_id, party_statute_version_165_version) → party_statute_version(world_id, party_id, version) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## electorate_snapshot
PK: world_id, election_id, snapshot_version

- `world_id` : ID / REQUIRED — MC-ElectorateSnapshot.worldId
- `election_id` : ID / REQUIRED — MC-ElectorateSnapshot.electionId
- `snapshot_version` : VERSION_TOKEN / REQUIRED — MC-ElectorateSnapshot.snapshotVersion
- `as_of` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-ElectorateSnapshot.asOf ; {"rule":"nonnegative logical instant in same world; ordering check where applicable","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ElectorateSnapshot.status ; {"values":["DRAFT","FROZEN"],"source":"RG-17/LC-05; frozen version immutable","transitions":[["DRAFT","FROZEN"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `rule_version_rule_id` : ID / REQUIRED — MC-ElectorateSnapshot.ruleVersionRef
- `rule_version_version` : VERSION_TOKEN / REQUIRED — MC-ElectorateSnapshot.ruleVersionRef

- FK MA-157: (world_id, election_id) → election(world_id, election_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-ElectorateSnapshot.ruleVersionRef: (world_id, rule_version_rule_id, rule_version_version) → rule_version(world_id, rule_id, version) requise

- Contrainte candidate : Frozen snapshot cannot mutate; new version required

## election_option
PK: world_id, election_id, option_id

- `world_id` : ID / REQUIRED — MC-ElectionOption.worldId
- `election_id` : ID / REQUIRED — MC-ElectionOption.electionId
- `option_id` : ID / REQUIRED — MC-ElectionOption.optionId
- `kind` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ElectionOption.kind ; {"values":["CANDIDATE","LIST","BLANK"],"rule":"MC-ElectionOption: pack enables choices; blank is not equivalent to invalid","qualification":"Fictional local slice supported vocabulary only; owner/pack ratification pending"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ElectionOption.status ; {"values":["ADMISSIBLE","WITHDRAWN"],"rule":"RG-17; frozen snapshot retains historical option","qualification":"Candidate internal vocabulary; owner ratification pending"}

- FK MA-159: (world_id, election_id) → election(world_id, election_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise

- Contrainte candidate : CANDIDATE exactly one associated candidacy in same election; LIST membership/ordering pack-qualified; BLANK no linked candidacy.

## result_allocation
PK: world_id, election_id, result_version, allocation_id

- `world_id` : ID / REQUIRED — MC-ResultAllocation.worldId
- `election_id` : ID / REQUIRED — MC-ResultAllocation.electionId
- `result_version` : VERSION_TOKEN / REQUIRED — MC-ResultAllocation.resultVersion
- `allocation_id` : ID / REQUIRED — MC-ResultAllocation.allocationId
- `votes` : VOTE_WEIGHT_EXACT / REQUIRED_CANDIDATE — MC-ResultAllocation.votes ; {"rule":"Exact nonnegative vote weight; same representation as certified tally, scale and reconciliation per pack","source":"RG-17"}
- `seats` : NONNEG_INTEGER / REQUIRED_CANDIDATE — MC-ResultAllocation.seats ; {"rule":"integer >= 0; owner-specific caps pending","source":"D03 candidate intrinsic logical domain"}
- `election_option_162_option_id` : ID / REQUIRED — MA-162
- `allocation_rule_rule_id` : ID / OPTIONAL_GROUP — MC-ResultAllocation.allocationRuleRef
- `allocation_rule_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-ResultAllocation.allocationRuleRef

- FK MA-161: (world_id, election_id, result_version) → certified_result(world_id, election_id, result_version) requise
- FK MA-162: (world_id, election_id, election_option_162_option_id) → election_option(world_id, election_id, option_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-ResultAllocation.allocationRuleRef: (world_id, allocation_rule_rule_id, allocation_rule_version) → rule_version(world_id, rule_id, version) optionnelle
- Unique (world_id, election_id, result_version, election_option_162_option_id) — always ; RG-17 one aggregate tally per option/result version
- Contrainte candidate : One aggregate result per option; no duplicate counted votes/seats per option

## party_statute_version
PK: world_id, party_id, version

- `world_id` : ID / REQUIRED — MC-PartyStatuteVersion.worldId
- `party_id` : ID / REQUIRED — MC-PartyStatuteVersion.partyId
- `version` : VERSION_TOKEN / REQUIRED — MC-PartyStatuteVersion.version
- `valid_interval_from` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-PartyStatuteVersion.validInterval
- `valid_interval_to` : LOGICAL_INSTANT / OPTIONAL — MC-PartyStatuteVersion.validInterval
- `rule_rule_id` : ID / OPTIONAL_GROUP — MC-PartyStatuteVersion.ruleRef
- `rule_version` : VERSION_TOKEN / OPTIONAL_GROUP — MC-PartyStatuteVersion.ruleRef

- FK MA-164: (world_id, party_id) → party(world_id, party_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK MC-PartyStatuteVersion.ruleRef: (world_id, rule_rule_id, rule_version) → rule_version(world_id, rule_id, version) optionnelle

- Contrainte candidate : valid_interval_to absent ou strictement supérieur à valid_interval_from

## link_ma_063_party_decision_party
PK: world_id, left_decision_id, right_party_id

- `world_id` : ID / REQUIRED — MA-063
- `left_decision_id` : ID / REQUIRED — MA-063
- `right_party_id` : ID / REQUIRED — MA-063

- FK MA-063: (world_id, left_decision_id) → party_decision(world_id, decision_id) requise
- FK MA-063: (world_id, right_party_id) → party(world_id, party_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## link_ma_163_candidacy_election_option
PK: world_id, left_candidacy_id, right_election_id, right_option_id

- `world_id` : ID / REQUIRED — MA-163
- `left_candidacy_id` : ID / REQUIRED — MA-163
- `right_election_id` : ID / REQUIRED — MA-163
- `right_option_id` : ID / REQUIRED — MA-163

- FK MA-163: (world_id, left_candidacy_id, right_election_id) → candidacy(world_id, candidacy_id, election_052_election_id) requise
- FK MA-163: (world_id, right_election_id, right_option_id) → election_option(world_id, election_id, option_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


