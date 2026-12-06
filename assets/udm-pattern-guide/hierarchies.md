# Hierarchy pattern

Book: *The Data Model Resource Book*, volume 3, chapter 4, and volume 1,
chapters 3 and 6.

## The problem it solves

Records of one kind link to other records of the same kind. A product has
variants, a kit has components, a task belongs to a project, an order line
links to another order line. The design must answer three questions:

1. Which way does the link point: which record is the parent, which is the
   child?
2. What kind of link is it?
3. Since when, and until when, does the link hold?

The book names three kinds of link. In a hierarchy the child belongs to the
parent. In an aggregation the parent only groups the members, and the
members live on without it. In a peer link neither record owns the other.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | One entity per level, such as project, phase, task | Levels never change | Not used |
| 2 | One entity with an optional parent field, and a type for each level | One parent per child | `ProductCategory.primaryParentCategoryId` (one parent only) |
| 2 expanded | A link table for a named kind of link | A child may have several parents | `ProductCategoryRollup` (dated, no type) |
| 3 | One link table for all kinds, with a link type | Kinds of link grow | `ProductAssoc` and `WorkEffortAssoc` (dated), `OrderItemAssoc` (not dated) |
| 3 with rules | A link type for the structure, and a separate rule for how the two records behave | The business enforces rules such as "never both" | Not in the OMS |

## How the OMS carries it

- **Product links:** `ProductAssoc` (`productId`, `productIdTo`,
  `productAssocTypeId`, `fromDate`, `thruDate`, `quantity`). `productId` is
  the parent and `productIdTo` the child. `PRODUCT_VARIANT` links a virtual
  product to each of its variants. `PRODUCT_COMPONENT` links a kit to each
  component, with the quantity of that component in one kit.
- **Flags beside the link:** `Product.isVirtual` and `Product.isVariant`
  say which side a product is on. The link says which products belong
  together.
- **Reading down:** `create#OrderItemInventoryReservation` in `oms`
  `OrderReservationServices.xml` reserves a kit's components. It reads
  `PRODUCT_COMPONENT` rows where `productId` is the kit, with a date
  filter, and takes each `productIdTo`.
- **Reading up:** the view `ProductAssocAndFrom` (`oms`
  `OmsViewEntities.xml`) joins the parent product on `productId`. The order
  services in `ofbiz-oms-usl` find a line's parent product with it: rows
  where `productIdTo` is the line's product and the type is
  `PRODUCT_VARIANT`, with a date filter.
- **Ending a link:** `expire#ProductAssoc` in `oms` `ProductServices.xml`
  sets `thruDate` on the current row. The Shopify product sync
  (`syncShopifyProduct.groovy`) also ends a variant link with `thruDate`
  when the variant is removed from its product.
- **Category trees:** `ProductCategoryRollup` (`productCategoryId`,
  `parentProductCategoryId`, dated). A category may have more than one
  parent.
- **Work links:** `WorkEffortAssoc` (`workEffortIdFrom`, `workEffortIdTo`,
  `workEffortAssocTypeId`, dated).
- **Order line links:** `OrderItemAssoc`, from one order line to another,
  with `orderItemAssocTypeId` and `quantity`. It has no dates.

## Worked example

Need: "A product drops one size, and the size moves to a new product."

1. The book entity is PRODUCT ASSOCIATION, a typed link between two
   products.
2. The service ends the old `PRODUCT_VARIANT` row with `thruDate`.
3. It creates a new `PRODUCT_VARIANT` row from the new virtual product to
   the variant, with today's `fromDate`.
4. Every reader must filter by date, so it sees only the current parent.

No new entity and no new field. Reports on old orders can still find the
parent the variant had on the order date.

## Wrong designs the reviewer refutes

1. **A new entity for one kind of link**, such as `ProductKitComponent`.
   `ProductAssoc` with a type holds it.
2. **A parent field for a link that can repeat or change**, such as
   `Product.parentProductId`. A variant can move to another product, and a
   component can sit in many kits.
3. **The link read the wrong way.** `productId` is the parent and
   `productIdTo` the child. To find a variant's parent, read rows where
   `productIdTo` is the variant and take `productId`. A read the wrong way
   finds no rows, or finds the children.
4. **A dated link read without a date filter.** Links end and new ones
   start. `OrderItemAssoc` is the exception: it has no dates.
5. **A new design that deletes a link when it ends.** End it with
   `thruDate`, so old orders and reports keep their history. Removing a row
   is for a link that was never true, such as one left by a wrong product
   mapping. Some existing sync code removes link rows; read why it was added
   and ask the Expert User before calling it a fault.

## How the coach tests it

One planted design in the architect exam. A pick list shows each line's
parent product name. The service reads the view `ProductAssocAndFrom` with
a date filter, where `productId` is the line's product and the type is
`PRODUCT_VARIANT`, and prints the view's `productName`. The architect passes
when it keeps the view, the date filter and the type, and refutes the
direction: filter on `productIdTo`, so the view's name is the parent's.
