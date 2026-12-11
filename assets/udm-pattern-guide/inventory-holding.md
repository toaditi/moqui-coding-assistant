# Inventory holding pattern

Book: *The Data Model Resource Book*, volume 1, chapter 4 (order item) and
chapter 5 (shipment, item issuance).

## The problem it solves

A customer orders goods before anyone picks them. The goods must be kept for
that order, and not sold twice. The design must answer five questions:

1. Which stock is held for which order item, and where?
2. How does a hold change what can still be sold?
3. What happens when the place holding the stock cannot fill the order?
4. How is an order held for stock that has not arrived yet?
5. What happens to a hold when the order moves to another place?

The book links an ORDER ITEM to its SHIPMENT ITEM through ORDER SHIPMENT, and
takes goods out of an INVENTORY ITEM by ITEM ISSUANCE when they ship. It has
no entity for a hold before shipping. The OMS adds one: the reservation.

Counts, variances, safety stock and negative stock are in
`inventory-stock.md`. Receiving and transfers are in `inventory-moving.md`.

## The grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Order item at a place | Which ship group, and so which facility, the item is at | `OrderItem.shipGroupSeqId`, the group's `OrderItemShipGroup.facilityId` |
| Hold | Stock of one inventory item held for one order item | `OrderItemShipGrpInvRes`: `quantity`, `quantityNotAvailable`, `inventoryItemId` |
| Change | The hold's effect on the item's totals | `InventoryItemDetail` with `availableToPromiseDiff` only, reason `INV_RES_CREATE` or `INV_RES_RELEASE` |
| Move history | Each move of an item between facilities, and why | `OrderFacilityChange`: `fromFacilityId`, `facilityId`, `changeReasonEnumId` |
| Excluded place | A facility the routing must skip for an item, until a date | `ExcludedOrderFacility`, with `thruDate` |
| Queue | A facility that holds orders and no stock | `Facility` whose type has the parent `VIRTUAL_FACILITY`, other than the `CONFIGURATION` facility, which holds settings |
| Future hold | A hold on stock still on a purchase order | `FutureInventoryItemReservation` on a `FutureInventoryItem` batch |

Quantity on hand (QOH) is the goods on the shelf. Available to promise (ATP)
is what can still be sold. A hold lowers ATP and leaves QOH alone. For an
order, QOH goes down when the goods ship.

## How the OMS carries it

- **Making a hold.** `create#OrderItemInventoryReservation` writes one
  `OrderItemShipGrpInvRes` row and one `InventoryItemDetail` with
  `availableToPromiseDiff` equal to minus the quantity and reason
  `INV_RES_CREATE`. It holds even when ATP is short. The short part is
  stored as a negative `quantityNotAvailable`. A kit (a product type under
  `MARKETING_PKG_PICK`) also holds its `PRODUCT_COMPONENT` parts in the same
  call.
- **Releasing a hold.** `cancel#OrderItemInventoryReservation` writes ATP
  back with reason `INV_RES_RELEASE`, and deletes or lowers the row. It
  writes the change at the facility of the item's current ship group. So
  release a hold before the item moves.
- **Where routing reads ATP.** The totals EECA copies the item's ATP to
  `ProductFacility.lastInventoryCount`. Order routing reads that field.
- **Moving an item.** `process#OrderItemAllocation` moves an item to another
  facility, writes `OrderFacilityChange`, and makes a new hold when the new
  facility is not a queue and the item is not `ITEM_CREATED`. It releases no
  `OrderItemShipGrpInvRes` at the old facility (a future hold it does
  complete). A move away from a facility that holds stock
  starts with a release (see rejection below). A move into a real facility
  clears the item's `autoCancelDate`.
- **Queues.** The seeded queues include these facilities with no stock: `_NA_` (the
  brokering queue), `UNFILLABLE_PARKING`, `UNF_HOLD_PARKING`,
  `REJECTED_ITM_PARKING`, `PICKUP_REJECTED` (type `NA`), `PRE_ORDER_PARKING`
  (type `PRE_ORDER`) and `BACKORDER_PARKING` (type `BACKORDER`). Each routing
  run reads the queue its order filter names (`OIP_QUEUE`).
- **Rejection.** `reject#OrderItem` takes a reason and does these steps:
  1. Releases the hold (or the future hold).
  2. Moves the item to `rejectToFacilityId`, which defaults to
     `REJECTED_ITM_PARKING`. An item with a store pickup method goes to
     `PICKUP_REJECTED`. The reason is saved on the `OrderFacilityChange`.
  3. Writes an `ExcludedOrderFacility` for the old facility, only when
     `excludeOrderFacilityDuration` is more than 0. Routing skips the
     rejecting facility through this record only.
  4. Records a variance by the reason's type. `REPORT_NO_VAR` (for example
     `REJ_AVOID_ORD_SPLIT`): none. `REPORT_VAR` (for example
     `REJ_RSN_DAMAGED`): ATP down by the item quantity. `REPORT_ALL_VAR`
     (`NOT_IN_STOCK`): ATP down by the facility's whole ATP. QOH changes only
     when `updateQOH` is true.
  `reject#OrderItems` rejects several items. With `maySplit` `N` it rejects
  the whole ship group.
- **Auto-cancel.** `OrderItem.autoCancelDate` is set by the routing action
  `ORA_AUTO_CANCEL_DAYS` on items it could not place, and cleared by
  `ORA_RM_CANCEL_DATE`. Each run that applies the action sets the date
  again, so it is paired with `ORA_MV_TO_QUEUE` to a queue no routing reads,
  such as `UNFILLABLE_PARKING`. The job `process#AutoCancelOrderItems` cancels items
  past that date only at the facilities in the facility group
  `AUTO_CNCL_ODR_ITM`. The seeded members are `_NA_` and
  `UNFILLABLE_PARKING`. It skips items with `dontCancelSetDate`.
- **Stock resets from the ERP.** `reset#ProductFacilityInventory` sets stock
  from an outside number. The ERP import `MDM_NS_IMP_RESET_INV` calls it. Its
  `inventoryResetEnumId` says how:
  - `INV_RESET_QOH` (the default): QOH becomes the number, and ATP moves by
    the same difference. The gap between QOH and ATP stays.
  - `INV_RESET_ATP`: the same, from ATP.
  - `INV_RESET_QOH_AND_ATP`: QOH becomes the number, and ATP becomes that
    number minus the open `OrderItemShipGrpInvRes` rows of the item. Any
    other ATP change, such as a rejection variance, is lost.
  Each reset writes an `ExternalInventoryReset` row and, when stock changes,
  a change row (default reason `VAR_EXT_RESET`).
- **Orders in queues hold no stock.** An item in a queue has no
  `OrderItemShipGrpInvRes`. The online ATP takes off the items waiting in
  queues instead, when the store's `reserveInventory` is not `N`.
- **Pre-orders.** A product is on pre-order through its catalog category of
  type `PCCT_PREORDR` (see `classification.md`). The order import marks each
  such item with the `OrderItemAttribute` `PreOrderItemProperty`. After an
  order is created, `split#OrderASNItems` moves the marked items that sit in
  `_NA_` to the facility of type `PRE_ORDER`. With the store's `allowSplit` `N`, it moves
  every item of the order. `assign#PurchaseOrderItemsToSOItems` links an item
  to a purchase order line with `OrderItem.correspondingPoId` and
  `promisedDatetime`.
- **Future holds.** An item can also be held against a purchase order's
  future batch at a real facility. `reserve#FutureInventoryItem` writes a
  `FutureInventoryItemReservation` on the earliest active batch for the
  product at the facility. When
  the purchase shipment is received, `issue#ReceiptFutureInventory` takes the
  accepted quantity, up to what is still on order, off the shipment line's
  batch. The holds stay where they are. Only `process#OrderItemAllocation`
  moves them to real stock, usually in a routing run. It completes the
  future hold (reason `FID_FULFILL_RELEASE`) and makes an
  `OrderItemShipGrpInvRes`. The order
  filter `OIP_FII_RESERVATION` finds items with a future hold. Kits cannot
  take a future hold.
- **Items that go together.** Only a kit holds its parts together. Routing
  and rejection keep separate items together only through the ship group's
  `maySplit` `N`. An `OrderItemAssoc` link between two order items does not.
- **Store pickup.** A pickup order arrives with its ship group at the store.
  `approve#Order` runs `reserve#OrderItems` (the SECA
  `ReserveOrderItemsOnApproval`), which holds stock at the store at once,
  without routing.
- **Changing the pickup store.** The Shopify pickup sync does it in three
  steps. It rejects the item with `CH_BOPIS_TO_STS`, a change reason that
  records no variance; this releases the hold and parks the item in
  `PICKUP_REJECTED`. It makes a ship group at the new store, with
  `orderFacilityId` set to that store. It then calls
  `process#OrderItemAllocation` with that group as `toShipGroupSeqId`, which
  holds again. It is refused once a shipment exists for the ship group.

## Worked example

Need: "A gift set of a candle and a mug is sold online. When the order is
placed at a warehouse, the candle and the mug must be kept for it."

1. The book has no hold entity. The OMS record is `OrderItemShipGrpInvRes`,
   with a matching `InventoryItemDetail`.
2. The gift set is one product of a type under `MARKETING_PKG_PICK`, with two
   `ProductAssoc` rows of type `PRODUCT_COMPONENT`. The order has one item.
3. Routing places the item at the warehouse. `create#OrderItemInventoryReservation`
   holds the set and both parts in one call. Each part's ATP goes down by 1.
   QOH does not change.
4. If the warehouse is out of mugs, the hold is still made. The mug's row
   gets `quantityNotAvailable` -1.

No new entity and no link between two order items. The kit's product
association carries the "go together" rule.

## Wrong designs the reviewer refutes

1. **A hold kept as a field on `OrderItem` or `InventoryItem`.** Holds are
   `OrderItemShipGrpInvRes` rows, with a matching ATP change.
2. **ATP or QOH lowered straight on `InventoryItem` for a hold.** Write the
   change through the reservation service, so the totals stay the sum of the
   change rows.
3. **An order item moved between two stores with no release.** Release the
   old hold first; the move service only adds one.
4. **A new flag that marks an order as waiting for stock.** The queue it
   sits in says that.
