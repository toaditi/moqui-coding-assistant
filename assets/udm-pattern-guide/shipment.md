# Shipment pattern

Book: *The Data Model Resource Book*, volume 1, chapter 5.

## The problem it solves

Goods move from one place to another. The design must answer six questions:

1. What moves, from where to where, and between which parties?
2. Which order items does it fill, and how many of each?
3. What is in each box?
4. Which carrier and method carry it, and what is each box's tracking number?
5. Which inventory left the shelf, and what arrived at the other end?
6. Which state is the shipment in now?

The book's answer keeps the shipment apart from the order. An order item can
ship in parts, and one shipment can fill items from several orders. A link
record joins the two and holds the quantity. Boxes, legs of the journey,
issuance and receipt each have their own record, at the grain where the fact
is true.

## The grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Shipment | Type, status, origin and destination facility, address and phone, parties, primary order and ship group | `Shipment` |
| Shipment item | Product and quantity | `ShipmentItem`, keyed by `shipmentId` and `shipmentItemSeqId` |
| Order link | Which order item it fills, and how many | `OrderShipment`, keyed by the order item, its ship group and the shipment item, with `quantity` |
| Package | Box type, weight, size | `ShipmentPackage`, keyed by `shipmentId` and `shipmentPackageSeqId` |
| Package content | How many of a shipment item are in a box | `ShipmentPackageContent` |
| Route segment | One leg: carrier, shipment method, from and to, carrier status, one tracking number for the shipment, costs | `ShipmentRouteSegment` |
| Package on a leg | One box on one leg: its own tracking number, its label, its costs | `ShipmentPackageRouteSeg`, keyed by the package and the route segment |
| Issuance | Which inventory item a shipment item took | `ItemIssuance` |
| Receipt | Quantity accepted and rejected on arrival | `ShipmentReceipt` |

The tracking number lives at two grains. `ShipmentRouteSegment.trackingIdNumber`
holds one number for the shipment's leg. `ShipmentPackageRouteSeg.trackingCode`
holds each box's own number. With two boxes, the carrier can give two numbers.

## How the OMS carries it

- **Creating a sales shipment:** `create#SalesOrderShipment` (`poorti`
  `FulfillmentServices.xml`) makes one shipment for one order ship group. It
  has type `SALES_SHIPMENT`, status `SHIPMENT_APPROVED`, `primaryOrderId` and
  `primaryShipGroupSeqId`. The origin is the group's facility. The
  destination address and phone are the group's. It makes one route segment
  with the group's carrier and method, and `carrierServiceStatusId`
  `SHRSCS_NOT_STARTED`. It makes one package, named `A` by default, with one empty
  `ShipmentPackageRouteSeg` row. Each order item gets a `ShipmentItem`, a
  `ShipmentPackageContent` row and an `OrderShipment` row. A kit item (a
  product type under `MARKETING_PKG_PICK`) adds one more shipment item for
  each component, linked to the kit's order item.
- **Order to shipment:** `OrderShipment`. The view `ShipmentItemView`
  (`poorti` `FulfillmentViewEntities.xml`) joins `ShipmentItem` to
  `OrderShipment` and `OrderItem`.
- **Another box:** `create#ShipmentPackage` (`poorti`
  `FulfillmentServices.xml`) creates the package and one
  `ShipmentPackageRouteSeg` row for each route segment of the shipment.
- **Tracking numbers from the carrier:** the label service in `poorti`
  `shipping/UnigateShippingServices.xml` writes the carrier's reference number
  to `ShipmentRouteSegment.trackingIdNumber`. It writes each package's own
  number to that package's `ShipmentPackageRouteSeg.trackingCode`.
- **A tracking number typed by hand:** `update#ShipmentTracking` (`poorti`
  `FulfillmentServices.xml`) always writes it to the route segment. It also
  writes it to every package row of that segment, or only to the given
  package when `shipmentPackageSeqId` is passed.
- **Tracking numbers sent to Shopify:** the fulfillment sync (`shopify-connector`
  `sob/shipment/ShipmentServices.xml`) collects every package's
  `trackingCode`. It uses the segment's `trackingIdNumber` only when no
  package has one.
- **Status:** `Shipment.statusId`. A status change through `update#` on
  `Shipment` writes a `ShipmentStatus` row (`poorti` `poorti.secas.xml`).
  A sales shipment moves from `SHIPMENT_APPROVED` to `SHIPMENT_PACKED`
  (`pack#Shipment`) and then to `SHIPMENT_SHIPPED` (`ship#Shipment`).
  `unpack#Shipment` moves it back to `SHIPMENT_APPROVED`. The moves are in
  `oms` `data/StatusData.xml`. See `status.md`.
- **Issuance:** `ship#Shipment` (`poorti` `FulfillmentServices.xml`) writes
  one `ItemIssuance` for each shipment item, with the order item and ship
  group, and an `InventoryItemDetail` that takes the quantity off hand. It
  skips a digital good.
- **Receipt:** `receive#ProductInventory` (`poorti`
  `FulfillmentServices.xml`) refuses a facility that is not the given
  shipment's destination, when the shipment names one. When an order, a
  shipment or a return is given, it writes a `ShipmentReceipt` with
  `quantityAccepted` and `quantityRejected`. Then it writes an
  `InventoryItemDetail` that adds the accepted quantity. A returned digital
  good gets neither.

## Worked example

Need: "Customer service sees which order items a shipment carries, and how
many of each."

1. The book entity is ORDER SHIPMENT. The OMS record is `OrderShipment`.
2. The screen reads `ShipmentItemView` for the shipment. Each row has the
   shipment item's product and quantity, and the order item it fills.
3. An order item that shipped in two shipments has an `OrderShipment` row in
   each. The screen for one shipment shows only that shipment's quantity.
4. A kit item shows its components as their own shipment items. They all
   carry the kit's `orderItemSeqId`.

No new entity and no new field. The read follows the link record.

## Wrong designs the reviewer refutes

1. **Every box's tracking number read from the route segment.**
   `ShipmentRouteSegment.trackingIdNumber` holds one number for the leg. Each
   box's own number is `ShipmentPackageRouteSeg.trackingCode`. Read the
   package rows, and fall back to the segment number only when no package
   has one.
2. **An order item field on the shipment item**, such as `orderId` on
   `ShipmentItem`. In the book, one shipment item can fill more than one
   order item, and one order item can ship in parts. The OMS keeps that link
   in `OrderShipment`, with its quantity.
3. **An inventory item on the shipment item.** In the book, the exact
   inventory item may not be known when the shipment is planned. The OMS
   records which inventory item left in `ItemIssuance`, at ship time.
4. **Two boxes with different carriers or methods in one shipment.** The OMS
   keeps one carrier and method per shipment, on the route segment and on
   `Shipment`. `create#ShipmentPackage` puts every box on every segment, and
   the label service asks for all boxes in one request. A box that must
   travel another way needs its own shipment, as in the book.
5. **A new box added with the plain `create#` on `ShipmentPackage`.** The box
   then has no `ShipmentPackageRouteSeg` row. The label service finds boxes
   through the view `ShipmentRouteSegAndPackageDetail`, which joins that row,
   so it never asks the carrier for a label for this box. Use
   `create#ShipmentPackage` in `poorti`, which adds the row.
