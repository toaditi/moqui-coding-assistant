# Inventory moving pattern

Book: *The Data Model Resource Book*, volume 1, chapter 5 (shipment,
shipment item, shipment receipt, item issuance) and chapter 4 (purchase
order).

## The problem it solves

Stock comes in from suppliers and moves between the merchant's own places.
The design must answer five questions:

1. What was sent, against which order, in which shipment?
2. What was really received: more, less, or a wrong item?
3. How is a shipment that arrives in parts received without counting a box
   twice?
4. When is an order line done, and who closes one that will never be filled?
5. What does the ERP learn about each receipt and each difference?

The book's answer keeps the SHIPMENT apart from the ORDER. ORDER SHIPMENT
links an order item to a shipment item with a quantity, so one order can
arrive in several shipments. ITEM ISSUANCE takes goods out of an INVENTORY
ITEM when they leave. SHIPMENT RECEIPT records what came in, as quantity
accepted and quantity rejected. A purchase order is an ORDER of the purchase
subtype. A move between two internal places is a TRANSFER shipment.

Holds for sales orders and rejection are in `inventory-holding.md`. Counts
and variances are in `inventory-stock.md`. Shipments in general are in
`shipment.md`.

## The grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Order line | What was ordered, and how much was cancelled | `OrderItem`: `quantity`, `cancelQuantity`, `statusId`. A transfer is an `OrderHeader` of type `TRANSFER_ORDER`, a purchase is `PURCHASE_ORDER` |
| Shipment | One sending, with origin, destination and status | `Shipment`. A transfer sends an `OUT_TRANSFER`; a supplier sends a `PURCHASE_SHIPMENT` |
| Shipment line | One product in one shipment | `ShipmentItem` |
| Order to shipment | How much of an order line rides on a shipment line | `OrderShipment`: `quantity` |
| Issuance | Goods taken out of stock for a shipment | `ItemIssuance` |
| Receipt | Goods received, per order line and shipment line | `ShipmentReceipt`: `quantityAccepted`, `quantityRejected`, `orderId`, `orderItemSeqId`, `shipmentId`, `shipmentItemSeqId` |
| Change | The receipt's effect on stock | `InventoryItemDetail` with `receiptId`, reason `VAR_SHIP_RECV` |

## How the OMS carries it

- **One write path for receipts.** Every receipt that adds stock goes
  through `receive#ProductInventory`. It writes a `ShipmentReceipt` when an order, a
  shipment or a return is given. It then adds the accepted quantity to QOH
  and ATP through an `InventoryItemDetail` with the `receiptId`. Rejected
  units add no stock; they live only in `quantityRejected`.
- **Shipping a transfer.** `ship#TransferOrderShipment` writes an
  `ItemIssuance` and a change that takes the quantity off QOH (reason
  `VAR_TRFR_ORD_SHIPPED`). It sets the shipment to `SHIPMENT_SHIPPED`.
- **Receiving a transfer.** `receive#TransferOrder` receives lines of one
  transfer order at its destination. It has two modes.
  - With a `shipmentId`: each line names its order line. A product that
    differs from the shipment line, or a quantity over what that shipment
    line has left, is refused. The shipment must be `SHIPMENT_SHIPPED`.
    Receiving never changes the shipment's status.
  - Without a `shipmentId`: each line's quantity is spread over the
    shipped shipment lines that still have quantity left. Anything more is
    a receipt with no `shipmentId`. A line with no order line (a wrong item)
    is a receipt with only the `orderId`.
- **What is left to receive.** The view `TransferOrderItemShipmentSummary`
  gives, per order line and shipment line, `qtyAvailableToReceive`: the
  `OrderShipment` quantity minus accepted plus rejected. It counts only
  `SHIPMENT_SHIPPED` shipments. This number, not a status, stops a box from
  being received twice. Rejected units count as received here.
- **When a transfer line is done.** Transfer orders follow their own status
  flows (`TO_Fulfill_Only`, `TO_Fulfill_And_Receive`, `TO_Receive_Only`).
  With a `shipmentId`, a line moves to `ITEM_COMPLETED` once accepted plus
  rejected reach the ordered quantity minus `cancelQuantity`. Without one,
  only when the caller sends `statusId`. A completed or cancelled line, or a
  completed order, refuses any more receipts.
- **Closing a short-shipped transfer line.**
  `close#TransferOrderItemFulfillment` sets `cancelQuantity` to the ordered
  quantity minus the shipped quantity, writes an `OrderItemChange` of type
  `ODR_ITM_CANCEL`, and releases the rest of the hold. It then moves the
  line by its flow. In `TO_Fulfill_And_Receive`, a line with shipped units
  goes to `ITEM_PENDING_RECEIPT`, and one with none goes to
  `ITEM_CANCELLED`. In `TO_Fulfill_Only` it completes, or is cancelled when
  nothing shipped.
- **What the ERP learns about a transfer.** The ERP connector has these
  feeds:
  - `generate#TransferOrderShipmentReceiptFeed` sends the accepted quantity
    of each receipt on an `OUT_TRANSFER` shipment that the ERP knows (a
    `Shipment.externalId`). Receipts with no shipment are not in it.
  - `generate#TransferOrderMisShippedReceiptAdjFeed` sends a receipt with
    no order line and no shipment (a wrong item) as an inventory
    adjustment.
  - `generate#TransferOrderReconciliationFeed` runs once the order is
    `ORDER_COMPLETED`, in the flows that receive. Per completed line it
    compares the shipped quantity with the accepted quantity. More accepted
    than shipped is sent as over-received. A shipment line with
    `qtyAvailableToReceive` above 0 is sent as under-received. A line with
    nothing left to receive and fewer accepted than shipped is sent as
    neither.
  - `generate#CompletedTransferOrderItemsFeed` and
    `generate#CancelledTransferOrderItemsFeed` close lines in the ERP.
- **Telling people.** No OMS service sends a notice or starts a count when a
  transfer line is closed short. That is new work. Ask the Expert User who
  is told and how.
- **Purchase shipments.** `create#PurchaseShipment` makes an inbound
  shipment for some lines of an approved purchase order. A line can go on
  several shipments. A line's open quantity is its quantity, minus
  `cancelQuantity`, minus what was accepted. The new shipment may carry only
  what is open and not already on an open shipment.
- **Receiving a purchase shipment.** `receive#PurchaseShipmentItems`
  receives some or all of one shipment's lines, with accepted and rejected
  quantities. It refuses more than a shipment line has left, and more
  accepted than the order line has open. The shipment becomes
  `PURCH_SHIP_RECEIVED` when every line is fully processed. A shipment that
  is already `PURCH_SHIP_RECEIVED` receives nothing. Receiving never changes
  the order line's status.
- **Closing a purchase order line.** `change#POOrderItemStatus` changes the
  line's status. `ITEM_CANCELLED` also lowers the order's `grandTotal` by the whole line's
  value and
  closes the line's future stock (see `inventory-holding.md`).

## Worked example

Need: "A store receives a transfer of 8 jackets that came in one box. It
finds 8. The ERP must see the receipt."

1. The book entities are SHIPMENT ITEM, ORDER SHIPMENT and SHIPMENT RECEIPT.
   The OMS records are `ShipmentItem`, `OrderShipment` and `ShipmentReceipt`.
2. The warehouse ships the box with `ship#TransferOrderShipment`. QOH at the
   warehouse goes down by 8. The shipment is `SHIPMENT_SHIPPED`.
3. The store calls `receive#TransferOrder` with the `shipmentId` and the
   order line, 8 accepted.
4. `receive#ProductInventory` writes the receipt and adds 8 to the store's
   QOH and ATP. The line is complete.
5. `generate#TransferOrderShipmentReceiptFeed` sends the 8 against the
   shipment the ERP knows.

No new entity. The receipt carries the order line and the shipment line.

## Wrong designs the reviewer refutes

1. **A received quantity kept as a field on `OrderItem` or `ShipmentItem`.**
   Received quantities are the sum of `ShipmentReceipt` rows.
2. **Stock added on receipt by a plain change row with no receipt.** The ERP
   feeds read `ShipmentReceipt`, so the receipt must go through
   `receive#ProductInventory`.
3. **A new shipment type for a transfer that arrives.** The OMS receives a
   transfer against its `OUT_TRANSFER` shipment.
4. **A second record of how much is left to receive.** Work it out from
   `OrderShipment` and `ShipmentReceipt`, as the summary view does.
