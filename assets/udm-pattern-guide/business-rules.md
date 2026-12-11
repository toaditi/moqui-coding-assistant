# Business rules pattern

Book: *The Data Model Resource Book*, volume 3, chapter 8.

## The problem it solves

A business wants behavior it can change without a code change: "no store
pickup for oversized products", "send these records to the ERP first". The
design must answer four questions:

1. What is the rule about (its subject), and which kind of rule is it?
2. When does it apply (its factors, the book's word for conditions)?
3. What should happen when it applies (its outcomes)?
4. When two rules apply to the same record, which one counts?

A rule says what should happen. What did happen on a run is a different fact,
kept in a different record.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 2 | One rule entity per kind of rule, with its own condition and action entities | One kind of rule with its own screens and engine | Order routing: `OrderRouting` with `OrderFilterCondition`, then `OrderRoutingRule` with `OrderRoutingRuleInvCond` and `OrderRoutingRuleAction` |
| 3 | One generic rule for every kind, classified by category, with generic factors and outcomes | Many kinds of rule share one structure, and new kinds keep coming | `RuleGroup`, `DecisionRule`, `RuleCondition`, `RuleAction`. A rule has one type: its group's `groupTypeEnumId` |
| Roles | Who manages, specifies or may use a rule | Rule ownership must be tracked | None. The rule records hold only `createdByUser` |

A new kind of rule in the OMS is level 3: a new group type value, not a new
entity.

## How the OMS carries it

- **Kind of rule:** `RuleGroup.groupTypeEnumId`, an `Enumeration` of type
  `ATP_RULE_GROUP_TYPE`. The ATP values are `RG_THRESHOLD`,
  `RG_SAFETY_STOCK`, `RG_SHIPPING_CHANNEL`, `RG_SHIPPING_FACILITY`,
  `RG_PICKUP_CHANNEL` and `RG_PICKUP_FACILITY`. The ERP connector adds its
  own values to the same type, such as `RG_NS_RETURN_RMA` and
  `RG_NS_INV_TRANSFER`.
- **Group:** `RuleGroup`, which belongs to one product store
  (`productStoreId`). A store holds many groups, one or more of each type.
  A group has a status (`ATP_RG_DRAFT`, `ATP_RG_ACTIVE`, `ATP_RG_ARCHIVED`)
  and may name the `ServiceJob` that runs it (`jobName`).
- **Rule:** `DecisionRule`, in one group, with `sequenceNum` and a status
  (`ATP_RULE_DRAFT`, `ATP_RULE_ACTIVE`, `ATP_RULE_ARCHIVED`). Every product
  service that runs rules reads only `ATP_RULE_ACTIVE` rules. The ATP feed
  and `find#IdsByRuleGroup` also need an active group;
  `get#NetSuiteOrderPushRuleIds` checks only the rule. The rule has no
  effective dates. A rule for a season is switched on and off by its status.
- **Factors:** `RuleCondition` rows: `fieldName`, `operator`, `joinOperator`, `fieldValue`,
  and `conditionTypeEnumId`, which says how the row is used (a filter, a sort,
  the facilities, the facility groups, a calendar date). The book calls these
  generalized factors.
- **Outcomes:** `RuleAction` rows: `actionTypeEnumId` (`ATP_THRESHOLD`,
  `ATP_SAFETY_STOCK`, `ATP_ALLOW_BROKERING`, `ATP_ALLOW_PICKUP`),
  `fieldName` and `fieldValue`.
- **What happened:** `RuleGroupRun` for an ATP rule group run,
  `OrderRoutingRun` for a routing run. The callers of the id pickers below
  keep their own run records. A run does not change the rule records.

Two kinds of live service run these records, and rule order means a
different thing in each kind. (The ERP connector also has a file-based order
feed runner with no job seeded. It runs each rule on its own and leaves out
nothing between rules.)

- **The ATP rule feed.** `run#RuleGroup` calls
  `generate#ProductFacilityRuleFeed`. It turns the active rules into Drools
  rules and checks each product against them. It reads filter rows of type
  `ENTCT_ATP_FILTER`. A rule with no facility row and no facility group row
  never fires. Every rule that matches fires, in sequence order. Each
  one writes its value for the product at its facilities, so when two rules
  set the same product and facility, the later rule's value is kept. The
  result is a `ProductFacility` feed that the data manager imports.
- **Picking ids for a job.** `find#IdsByRuleGroup` returns the ids a group
  picks from a view. It is read only. The ERP connector's return invoice,
  RMA, credit memo, settlement and inventory transfer jobs use it.
  `find#IdsByRuleGroup` refuses a group of another type or a group that is
  not active. It reads filter rows of type `ENTCT_FILTER` and sort rows of
  type `ENTCT_SORT_BY`; a rule may name only the view's fields. A rule's
  filter rows are all joined with "and". The rules run in sequence, and each
  rule takes only the ids that the earlier rules did not take, up to what is
  left of the limit. These rules have no outcome rows. Rule order is
  priority: it decides which ids fill a limited batch first, their order,
  and which rule is counted for each id. A rule after a rule that already
  took everything gets nothing.
- The ERP connector's batch pushes (sales orders, customers, deposits,
  refunds, store fulfillments, return receipts) use a sibling,
  `get#NetSuiteOrderPushRuleIds`. It runs one rule at a time and leaves out
  the ids its caller says earlier rules of the run took.

## Worked example

Need: "Oversized products cannot be picked up in store."

1. The book entity is BUSINESS RULE, with a factor (oversized) and an
   outcome (no pickup). The OMS carries it as a `DecisionRule` in the
   store's `RuleGroup` of type `RG_PICKUP_FACILITY`.
2. The store has that group, active and scheduled. No new group type and
   no new entity.
3. The design adds one `DecisionRule`, active, with a `RuleCondition` filter
   row (`ENTCT_ATP_FILTER`) for the oversized tag, a facility group row for
   the stores, and a `RuleAction` of type `ATP_ALLOW_PICKUP` that turns
   pickup off.
4. The design gives it a sequence number on purpose, after reading the
   group's other rules that match the same products and facilities.
5. The next run of the group writes the new values to `ProductFacility`
   through the feed, and writes a `RuleGroupRun` row.

No new entity and no new field. The change is rule data.

## Wrong designs the reviewer refutes

1. **A new rule entity for one need**, such as `ReturnPushRule` with a field
   per condition. A new kind of rule is a new `groupTypeEnumId` value, a
   view for its fields, and `DecisionRule` rows.
2. **The conditions written into the service**, or one store setting per
   condition. Then a business change is a code change. Put the conditions in
   `RuleCondition` rows the service reads.
3. **Rule order read the same way in both kinds of service.** In
   `find#IdsByRuleGroup` order is priority: a narrow rule that must fill the
   batch first comes before the broad rule, and a narrow rule after a broad
   rule takes nothing. In the ATP feed every matching rule fires and the
   later value is kept, so there an exception comes after the broad rule.
4. **A run result stored on the rule**, such as `lastRunDate` or
   `matchedCount` on `DecisionRule`. A rule says what should happen. What
   happened goes in `RuleGroupRun`, or in the caller's own run record.
5. **A condition row of the wrong type for its service.** A filter row of
   type `ENTCT_ATP_FILTER` in a group read by `find#IdsByRuleGroup` is not
   read, so the rule has no filter and takes every id left to it. The other
   way round, an `ENTCT_FILTER` row in an ATP group is not read either, so
   that rule matches every product. Use the condition types that the service
   reads.
