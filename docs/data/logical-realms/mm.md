# MM — modèle logique candidat v0.7

## market
PK: world_id, market_id

- `world_id` : ID / REQUIRED — MC-Market.worldId
- `market_id` : ID / REQUIRED — MC-Market.marketId
- `kind` : DOMAIN_CODE / TO_QUALIFY — MC-Market.kind
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-Market.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / TO_QUALIFY — MC-Market.status
- `product_definition_179_pack_id` : ID / OPTIONAL_GROUP — MA-179
- `product_definition_179_version` : VERSION_TOKEN / OPTIONAL_GROUP — MA-179
- `product_definition_179_product_id` : ID / OPTIONAL_GROUP — MA-179
- `country_instance_id` : ID / REQUIRED — RG-01/D03-X06

- FK MA-179: (product_definition_179_pack_id, product_definition_179_version, product_definition_179_product_id) → product_definition(pack_id, version, product_id) optionnelle
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise
- FK PACK-PIN-market: (world_id, country_instance_id, product_definition_179_pack_id, product_definition_179_version) → world_country(world_id, country_instance_id, country_pack_manifest_002_pack_id, country_pack_manifest_002_version) requise

- Contrainte candidate : RG-01: catalogue product_definition_179_pack_id/product_definition_179_version must equal pin of owner resolved through PACK-PIN-market; no inference by matching pack alone

## order
PK: world_id, order_id

- `world_id` : ID / REQUIRED — MC-Order.worldId
- `order_id` : ID / REQUIRED — MC-Order.orderId
- `side` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-Order.side ; {"values":["SUPPLY","DEMAND"],"source":"MC-Order; RG-11"}
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-Order.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-Order.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-Order.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `market_098_market_id` : ID / REQUIRED — MA-098

- FK MA-098: (world_id, market_098_market_id) → market(world_id, market_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## clearing_result
PK: world_id, clearing_id

- `world_id` : ID / REQUIRED — MC-ClearingResult.worldId
- `clearing_id` : ID / REQUIRED — MC-ClearingResult.clearingId
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-ClearingResult.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-ClearingResult.modelVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-ClearingResult.status ; {"values":["DRAFT","COMMITTED","REJECTED"],"rule":"AG-MM02; committed version immutable; no automatic settlement","qualification":"Candidate internal vocabulary; owner ratification pending"}
- `market_099_market_id` : ID / REQUIRED — MA-099

- FK MA-099: (world_id, market_099_market_id) → market(world_id, market_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## price_observation
PK: world_id, price_observation_id

- `world_id` : ID / REQUIRED — MC-PriceObservation.worldId
- `price_observation_id` : ID / REQUIRED — MC-PriceObservation.priceObservationId
- `value` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-PriceObservation.value ; {"rule":"Exact nonnegative price per declared currency/unit pair; zero valid only when market rule permits; unit and currency provenance required","source":"RG-11; candidate price contract"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-PriceObservation.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `currency` : CURRENCY_CODE / REQUIRED_CANDIDATE — MC-PriceObservation.currency ; {"rule":"versioned currency identifier; same currency unless explicit FX contract","source":"D03 candidate intrinsic logical domain"}
- `market_104_market_id` : ID / REQUIRED — MA-104

- FK MA-104: (world_id, market_104_market_id) → market(world_id, market_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## economic_indicator
PK: world_id, world_country_105_country_instance_id, indicator_id, period, version

- `world_id` : ID / REQUIRED — MC-EconomicIndicator.worldId
- `indicator_id` : ID / REQUIRED — MC-EconomicIndicator.indicatorId
- `period` : PERIOD_KEY / REQUIRED — MC-EconomicIndicator.period
- `version` : VERSION_TOKEN / REQUIRED — MC-EconomicIndicator.version
- `value` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-EconomicIndicator.value ; {"rule":"Exact value in declared unit; signedness per indicator definition; no authority over ledger","source":"MA-105/RG-16"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-EconomicIndicator.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-EconomicIndicator.modelVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}
- `quality` : EXACT_NUMBER / TO_QUALIFY — MC-EconomicIndicator.quality
- `world_country_105_country_instance_id` : ID / REQUIRED — MA-105

- FK MA-105: (world_id, world_country_105_country_instance_id) → world_country(world_id, country_instance_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## policy_impact
PK: world_id, impact_id

- `world_id` : ID / REQUIRED — MC-PolicyImpact.worldId
- `impact_id` : ID / REQUIRED — MC-PolicyImpact.impactId
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-PolicyImpact.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `period` : PERIOD_KEY / REQUIRED_CANDIDATE — MC-PolicyImpact.period ; {"rule":"explicit logical period key, start/end owner contract pending","source":"D03 candidate intrinsic logical domain"}
- `value` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-PolicyImpact.value ; {"rule":"Signed exact local modeled impact with unit, model and provenance; no direct balance mutation","source":"AG-MM01"}
- `model_version` : VERSION_TOKEN / REQUIRED_CANDIDATE — MC-PolicyImpact.modelVersion ; {"rule":"nonempty immutable version token; owner resolution required","source":"D03 candidate intrinsic logical domain"}

- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## market_allocation
PK: world_id, allocation_id

- `world_id` : ID / REQUIRED — MC-MarketAllocation.worldId
- `allocation_id` : ID / REQUIRED — MC-MarketAllocation.allocationId
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-MarketAllocation.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-MarketAllocation.status ; {"values":["RESERVED","FULFILLED","CANCELLED"],"source":"RG-11/RG-22; fulfillment requires verified physical delivery, not payment","transitions":[["RESERVED","FULFILLED"],["RESERVED","CANCELLED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `clearing_result_100_clearing_id` : ID / REQUIRED — MA-100
- `supply_order_order_id` : ID / REQUIRED — MA-101
- `demand_order_order_id` : ID / REQUIRED — MA-102

- FK MA-100: (world_id, clearing_result_100_clearing_id) → clearing_result(world_id, clearing_id) requise
- FK MA-101: (world_id, supply_order_order_id) → order(world_id, order_id) requise
- FK MA-102: (world_id, demand_order_order_id) → order(world_id, order_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## allocation_delivery
PK: world_id, delivery_id

- `world_id` : ID / REQUIRED — MC-AllocationDelivery.worldId
- `delivery_id` : ID / REQUIRED — MC-AllocationDelivery.deliveryId
- `quantity` : EXACT_NUMBER / REQUIRED_CANDIDATE — MC-AllocationDelivery.quantity ; {"rule":"nonnegative exact quantity; precision, units and strictly positive cases owner-qualified","source":"D03 candidate intrinsic logical domain"}
- `unit` : UNIT_CODE / REQUIRED_CANDIDATE — MC-AllocationDelivery.unit ; {"rule":"versioned unit code; no implicit conversion","source":"D03 candidate intrinsic logical domain"}
- `status` : DOMAIN_CODE / REQUIRED_CANDIDATE — MC-AllocationDelivery.status ; {"values":["VERIFIED","REVERSED"],"source":"RG-22; candidate proof lifecycle; reversal requires compensating fact, not quantity mutation","transitions":[["VERIFIED","REVERSED"]],"qualification":"logical candidate vocabulary; owner ratification pending"}
- `effective_at` : LOGICAL_INSTANT / REQUIRED_CANDIDATE — MC-AllocationDelivery.effectiveAt ; {"rule":"Nonnegative logical instant; owner records occurrence, not wall-clock","source":"RG-22"}
- `market_allocation_180_allocation_id` : ID / REQUIRED — MA-180

- FK MA-180: (world_id, market_allocation_180_allocation_id) → market_allocation(world_id, allocation_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise



## link_ma_106_domain_fact_policy_impact
PK: world_id, left_fact_id, right_impact_id

- `world_id` : ID / REQUIRED — MA-106
- `left_fact_id` : ID / REQUIRED — MA-106
- `right_impact_id` : ID / REQUIRED — MA-106

- FK MA-106: (world_id, left_fact_id) → domain_fact(world_id, fact_id) requise
- FK MA-106: (world_id, right_impact_id) → policy_impact(world_id, impact_id) requise
- FK SCOPE-WORLD: (world_id) → world_session(world_id) requise


