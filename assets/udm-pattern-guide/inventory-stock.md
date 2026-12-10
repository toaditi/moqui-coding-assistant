# Inventory stock pattern

Book: *The Data Model Resource Book*, volume 1, chapter 3.

## The problem it solves

A product is a catalog idea. Stock is the real goods at a place. The design
must answer five questions:

1. Which goods of a product sit at which facility, and how many?
2. How many are on hand, and how many can still be promised to a customer?
3. Why did the quantity change, and who or what changed it?
4. What did a count find, and was the difference applied?
5. How much is held back from sale?

The book's answer keeps the good apart from its physical occurrence, the
INVENTORY ITEM, at a FACILITY (and, if needed, a CONTAINER inside it). A
count that differs from the record is an INVENTORY ITEM VARIANCE, with a
REASON, under a PHYSICAL INVENTORY. A REORDER GUIDELINE holds the levels for
a product at a facility.

Reservation, allocation, picking, receiving and transfers are other patterns.
This guide covers what is stored and why it changes.

## The grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Facility | A store, a warehouse, or a virtual facility | `Facility`, with `facilityTypeId` |
| Location | A place inside a facility | `FacilityLocation`, keyed by `facilityId` and `locationSeqId` |
| Product at a facility | Levels, the current counts, and the current inventory item for one product at one facility | `ProductFacility`, keyed by `productId` and `facilityId`, with `inventoryItemId` |
| Inventory item | Goods of one product at one facility, with running totals. A product can have several items at one facility | `InventoryItem`: `quantityOnHandTotal`, `availableToPromiseTotal` |
| Change | One change to an item, with its reason | `InventoryItemDetail`: `quantityOnHandDiff`, `availableToPromiseDiff`, `reasonEnumId` |
| Count event | One count or correction session | `PhysicalInventory` |
| Variance | What one count or correction changed on one item, and why | `InventoryItemVariance`: `quantityOnHandVar`, `availableToPromiseVar`, `reasonEnumId` |
| Count decision | Whether a counted difference was applied or skipped | `InventoryVarDcsnRsn` (`poorti`), with `decisionOutcomeEnumId` `APPLIED` or `SKIPPED` |

Quantity on hand is the goods on the shelf. Available to promise (ATP) is
what can still be sold: on hand minus what is already reserved for orders.

Keep locations light. The OMS carries `FacilityLocation`, but stock totals
live on the inventory item, not on a location.

## How the OMS carries it

- **Totals come from the changes.** Never write `quantityOnHandTotal` or
  `availableToPromiseTotal` directly. Create an `InventoryItemDetail`. The
  EECA `UpdateInventoryItemFromDetail` (`oms`
  `entity/ProductInventory.eecas.xml`) calls `update#InventoryItemFromDetail`
  (`oms` `product/InventoryServices.xml`). It works out the item's totals
  from its change rows. It then copies that item's ATP to an existing
  `ProductFacility.lastInventoryCount`.
- **Reasons.** A reason is an `Enumeration` of type `IID_REASON` (`oms`
  `data/EnumerationData.xml`), such as `VAR_DAMAGED`, `VAR_LOST`,
  `VAR_SAMPLE` or `CYCLE_COUNT`. The ERP feeds read the reason on the
  variance, `InventoryItemVariance.reasonEnumId`. A change row alone never
  reaches the ERP.
- **Recording a variance.** `record#ProductVariance` (`poorti`
  `cycleCount/InventoryCountServices.xml`) takes a product, facility,
  quantity and reason. It calls `create#PhysicalInventory` in `poorti`
  `FulfillmentServices.xml`, which writes the count event and each
  `InventoryItemVariance`. That service writes the change row only when the
  caller passes one. `record#ProductVariance` does, with the same reason,
  and moves on hand and ATP by the quantity (the reason `VAR_EQUAL_QOH_ATP`
  moves on hand to match ATP instead). Other callers include
  `adjust#InventoryDeltaByIdentification` and order rejection.
- **What reaches the ERP.** `mantle-netsuite-connector`
  `InventoryServices.xml` has three variance feeds:
  - `generate#InventoryAdjustmentFeedToNetSuite` posts a variance as an
    adjustment only when its reason is a member of the enumeration group
    `IA_VAR_NETSUITE` (an `EnumerationGroupMember` row). The group is seeded
    in the connector's `data/SeedData.xml`. Its members are each merchant's
    own data, and none are seeded. Order rejection reasons (types
    `REPORT_VAR`, `REPORT_ALL_VAR`, `REPORT_NO_VAR`) are posted too. It posts
    `availableToPromiseVar`.
  - `generate#InventoryTransferDamageLocFeed` posts `VAR_DAMAGED` variances
    as a transfer to the damage location, the facility's
    `FacilityIdentification` of type `NETSUITE_DMG_LOC`. A facility without
    one is left out.
  - `generate#CycleCountAdjustmentFeed` posts count differences. It reads
    `InventoryVarDcsnRsn` rows with outcome `APPLIED` and a non-zero
    variance, on counts whose `WorkEffort` is `CYCLE_CNT_CLOSED`.

  So the reason, or the count decision, decides what posts. A variance with
  a reason in no group, other than `VAR_DAMAGED`, stays in the OMS. A
  `VAR_DAMAGED` reason that is also in the group posts twice. A fourth feed,
  `generate#InventoryAdjustmentFeed`, posts external resets.
- **Negative stock.** The OMS lets quantity on hand and ATP go below zero.
  `update#InventoryItemFromDetail` refuses nothing. A reservation is made
  even when ATP is short (`oms` `impl/OrderReservationServices.xml`).
  `adjust#InventoryDeltaByIdentification` stops at zero only when
  `allowNegativeInventory` is false, and it defaults to true. Only derived
  numbers are raised to zero, such as `computedLastInventoryCount`, the
  online ATP and the Shopify feed.
- **Counts.** A count is a `WorkEffort` of type `CYCLE_COUNT_RUN`, with
  sessions in `InventoryCountImport` and lines in `InventoryCountImportItem`.
  Each line keeps `systemQuantityOnHand`, the quantity on hand when counting
  started. No service works it out: the count app sends it, sign included.
  The review view `InventoryCountReview` (`poorti`
  `entity/InventoryCountViewEntities.xml`) proposes the variance as the
  counted sum minus that saved quantity, or minus 0 when it is empty.
- **Applying a count.** `create#PhysicalInventory` in `poorti`
  `cycleCount/InventoryCountServices.xml` takes each product's variance
  from the caller and writes one `InventoryVarDcsnRsn` for it. For
  `APPLIED`, it sets the counted item's on hand to its current on hand plus
  the variance. It moves ATP so that the ATP of all the product's items at
  the facility equals that on hand minus their open reservations. It writes the variance and change
  rows with the reason `CYCLE_COUNT`. A kit moves ATP by the variance only.
  This is the only service that writes the decision row.
- **Count statuses.** The count moves `CYCLE_CNT_CREATED`,
  `CYCLE_CNT_IN_PRGS`, `CYCLE_CNT_CMPLTD`, `CYCLE_CNT_CLOSED`, or to
  `CYCLE_CNT_CNCL`. A session moves `SESSION_CREATED`, `SESSION_ASSIGNED`,
  `SESSION_SUBMITTED`, `SESSION_APPROVED`, or to `SESSION_VOIDED`. It can go
  back from submitted to assigned for a recount (`poorti`
  `data/SeedData.xml`).
- **Count limits.** The OMS has no setting that applies small differences on
  its own. A person decides each product, `APPLIED` or `SKIPPED`, with a
  decision reason of type `INV_VAR_DECISION_RSN`. A limit, in units or in
  percent, is new. Ask the Expert User where it is set.
- **Safety stock.** `ProductFacility.minimumStock` holds what one facility
  keeps back. `update#ProductFacility` (`oms` `product/ProductServices.xml`)
  sets `computedLastInventoryCount` to `lastInventoryCount` minus
  `minimumStock`, or 0 when that is below 0. On hand and the item's ATP do
  not change, so store staff still see the item's ATP.
- **Online ATP.** `get#ProductOnlineAtp` (`oms`
  `product/InventoryServices.xml`) sums `computedLastInventoryCount` over
  the facilities that may sell online. It then takes off a hold for the
  whole channel: the `minimumStock` on the product's `ProductFacility` at
  the facility of type `CONFIGURATION`. When the call names a facility
  group, as the Shopify feed does, that facility counts only while it is a
  member of the group. It also takes off queued orders, when the store
  reserves inventory. It gives 0 when that `CONFIGURATION` row has
  `allowBrokering` `N`, and never less than 0.

## Worked example

Need: "A warehouse found 3 units of a product damaged. The ERP must see them
moved to its damage location."

1. The book entity is INVENTORY ITEM VARIANCE with a REASON. The OMS records
   are `PhysicalInventory`, `InventoryItemVariance` and
   `InventoryItemDetail`.
2. Staff record it with `record#ProductVariance`: the product, the
   warehouse, quantity -3 and the reason `VAR_DAMAGED`.
3. The change row lowers on hand and ATP by 3 through the EECA.
4. `generate#InventoryTransferDamageLocFeed` sends a transfer line with
   "Adjust Qty By" -3 to the warehouse's `NETSUITE_DMG_LOC` location.
5. If `VAR_DAMAGED` is also a member of `IA_VAR_NETSUITE`, the adjustment
   feed posts it as well. Check the group before adding the reason to it.

No new entity and no new field. The reason carries the decision.

## Wrong designs the reviewer refutes

1. **A new field or entity that says whether a reason posts to the ERP.**
   The OMS keeps that choice as membership of the enumeration group
   `IA_VAR_NETSUITE`, and the damage transfer by the reason `VAR_DAMAGED`.
2. **A total written straight onto `InventoryItem`.** The totals must equal
   the sum of the change rows. Write an `InventoryItemDetail` with a reason,
   and record a variance when the ERP must see the change.
3. **A safety stock for one facility kept anywhere but
   `ProductFacility.minimumStock`.** The OMS reads it there for
   `computedLastInventoryCount`.
4. **A reason read from a new code list.** Reasons are `Enumeration` rows of
   type `IID_REASON`. A new reason is one more row of that type.
