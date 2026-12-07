# Order pattern

Book: *The Data Model Resource Book*, volume 1, chapter 4.

## The problem it solves

A customer commits to buy, or the business commits to buy from a supplier.
The design must answer six questions:

1. What kind of order is it, and who placed it, took it and receives it?
2. What was ordered, how many, and at what unit price?
3. Where does each part of the order ship from and to, and by which method?
4. Which charges and discounts apply, to the whole order or to one item?
5. Which conditions apply, such as an amount still owed?
6. How does one order item relate to another, such as an exchange?

The book's answer is one order structure for sales and purchase orders. The
core holds what was ordered. Roles, contact mechanisms, adjustments, status
and terms sit beside it, each at the order or at the item.

## The three grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Order | Type, store, channel, date, status, totals | `OrderHeader`, with `orderTypeId` `SALES_ORDER`, `PURCHASE_ORDER` or `TRANSFER_ORDER` |
| Ship group | The facility it ships from, the shipment method, the carrier, the ship-to address and phone | `OrderItemShipGroup`, keyed by `orderId` and `shipGroupSeqId` |
| Item | Product, quantity, cancelled quantity, unit price, status, and its ship group | `OrderItem`, keyed by `orderId` and `orderItemSeqId` |

The book puts ship-to at the item, because one order can ship to several
places. The OMS does it with ship groups. Every item points to exactly one
ship group through `OrderItem.shipGroupSeqId`. That field is an OMS extension
on `OrderItem` (`oms` `OmsExtendedEntities.xml`). The OMS does not define
`OrderItemShipGroupAssoc`, the link table the OFBiz data model uses for the
same job. The `moqui-gql` design notes say the same: ship group items are
found by `OrderItem.shipGroupSeqId`, never by `OrderItemShipGroupAssoc`.

## How the OMS carries it

- **Parties on the order:** `OrderRole`. See `roles.md`.
- **Addresses and phones on the order:** `OrderContactMech`, and the ship
  group's `contactMechId` and `telecomContactMechId`. See
  `contact-mechanisms.md`.
- **Status:** `OrderHeader.statusId` with `OrderStatus` rows. Each item has
  its own `OrderItem.statusId`: `ITEM_CREATED`, `ITEM_APPROVED`,
  `ITEM_COMPLETED`, `ITEM_CANCELLED`, and others. See `status.md`.
- **Cancelled quantity:** `cancel#SalesOrderItem` (`oms`
  `orderledger/order/OrderServices.xml`) keeps `quantity`, sets
  `cancelQuantity` to it, writes an `OrderItemChange` row and moves the item
  to `ITEM_CANCELLED`. The open quantity is `quantity` minus
  `cancelQuantity`.
- **Charges and discounts:** `OrderAdjustment`, typed by
  `orderAdjustmentTypeId`. An item adjustment carries the item's
  `orderItemSeqId`. Its `shipGroupSeqId` is the item's group, or `_NA_`
  when the order payload marks the adjustment `setShipGroup` `N`, as the
  Shopify order import does for some adjustments. `create#SalesOrder` (`oms`
  `order/OrderServices.xml`) sets `orderItemSeqId` to `_NA_` on an adjustment
  for the whole order.
- **Terms:** `OrderTerm`, keyed by term type, order and `orderItemSeqId`. A
  term for the whole order has `orderItemSeqId` `_NA_`, as the Shopify order
  import writes it (`shopify-connector` `sob/order/ShopifyOrderServices.xml`).
- **Item to item links:** `OrderItemAssoc`, with a type such as `EXCHANGE`
  and a quantity. It has no dates. See `hierarchies.md`.
- **Moving an item to another facility:** `process#OrderItemAllocation`
  (`oms` `impl/OrderReservationServices.xml`). It uses the ship group the
  caller passes, except for a move to future inventory from a group that
  may split, which always gets a new group. Otherwise it reuses the order's latest group at the new
  facility with the same shipment method, only when that facility is
  virtual, or the method is store pickup or `POS_COMPLETED`
  (`find#OrderItemShipGroup`). In every other case it creates a copy of the
  old group with the new facility. When the group changes, it moves the
  item's adjustments that sit on the old group, sets
  `OrderItem.shipGroupSeqId` and writes an `OrderFacilityChange` row. It
  reserves inventory at a real facility, unless the item is still
  `ITEM_CREATED`.

## Worked example

Need: "The store's pick screen lists the open items it must ship, with the
ship-to address."

1. The book entity is ORDER ITEM, with its ship-to at the item. The OMS
   record is the item's ship group, through `OrderItem.shipGroupSeqId`.
2. The screen reads `OrderItem` joined to `OrderItemShipGroup` on `orderId`
   and `shipGroupSeqId`, where the group's `facilityId` is the store.
3. It keeps items in `ITEM_APPROVED`. A cancelled item is `ITEM_CANCELLED`,
   so it drops out.
4. The ship-to address is the group's `contactMechId`. See
   `contact-mechanisms.md`.
5. An order with one item at the store and one at the warehouse shows only
   the store's item. The other item points to the warehouse group.

No new entity and no new field. The read follows the item to its group.

## Wrong designs the reviewer refutes

1. **Ship group membership through `OrderItemShipGroupAssoc`.** The OMS
   does not define it. An item's ship group is `OrderItem.shipGroupSeqId`.
2. **Moving one item by changing its ship group's facility.** The ship group
   is shared by every item that points to it. Changing its `facilityId`
   moves all of them. Point the one item to another ship group.
3. **A discount or a shipping charge stored as an order item.** An order item
   is a thing ordered. A charge or a discount is an `OrderAdjustment`, on
   the item or on the whole order.
4. **An order-level adjustment or term found by an empty `orderItemSeqId`.**
   The OMS writes `_NA_` there. A read that tests only for an empty value
   misses those rows.
5. **The open quantity read from `quantity` alone.** A cancelled quantity
   stays in `quantity` and is recorded in `cancelQuantity`. Subtract it.
