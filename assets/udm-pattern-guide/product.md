# Product pattern

Book: *The Data Model Resource Book*, volume 1, chapter 3; volume 3,
chapter 5.

## The problem it solves

The business sells things that come in options: a ring in three sizes, a
necklace in two metals. The design must answer four questions:

1. What is the product, and what kind of product is it?
2. Which codes identify it: the SKU, the barcode, the ERP id?
3. Which options does it come in, and which option values does each sellable
   item carry?
4. What does it cost, in which currency, for which store?

## The three levels for options

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | One field per option on the product, such as `color` | Only for scoping talks with the business | Not used for options |
| 2 | A feature with a type, and a dated, typed link from the product to the feature | A product has fixed values that are not chosen at sale | `ProductFeature`, `ProductFeatureType`, `ProductFeatureAppl` |
| 3 | A virtual product that holds the choices, one variant per combination of values, and a dated link from the virtual to each variant | The customer picks values, and each combination is its own sellable item | `Product` with `isVirtual` or `isVariant`, `ProductAssoc` of type `PRODUCT_VARIANT`, and level 2 on both sides |

The book's PRODUCT FEATURE APPLICABILITY carries the level 2 link. Its type,
not the feature, says how the feature applies to that product. The same
feature "Gold" can be a choice on one product and a fixed value on another.

## How the OMS carries it

- **The product:** `Product`, with `productTypeId` for its kind, such as
  `FINISHED_GOOD`.
- **Virtual and variant:** the Shopify product mapping sets `isVirtual="Y"`
  on the parent and `isVariant="Y"` on each variant (`shopify-connector`
  `ProductMappingServices.xml`). A `ProductAssoc` row of type
  `PRODUCT_VARIANT` links them, from the virtual (`productId`) to the
  variant (`productIdTo`), dated, usually with the Shopify position in
  `sequenceNum`. Most service readers filter it by date.
- **Feature types:** `ProductFeatureType`. The OMS seeds `COLOR`, `SIZE`,
  `BRAND` and others (`oms` `SeedData.xml`). The Shopify product sync finds
  the type by its description, which is the Shopify option name. When no
  type has that description, the sync creates one with a generated id.
- **Features:** `ProductFeature`, one per type and description, such as
  type `COLOR` with description "Gold".
- **Which feature applies how:** `ProductFeatureAppl`, keyed by product,
  feature and `fromDate`, with `productFeatureApplTypeId`. The OMS writes
  two types:
  - On the virtual, each choice is a `SELECTABLE_FEATURE` row.
  - On a variant, each of its own option values is a `STANDARD_FEATURE`
    row.

  Every OMS sync and feed does this: the Shopify product mapping, the product
  feed in `FeedServices.xml`, `syncShopifyProduct.groovy` and
  `ProductServices.xml` in `shopify-connector`. The order feeds in
  `ofbiz-oms-usl` `OrderServices.xml` read a variant's values as its
  `STANDARD_FEATURE` rows, with a date filter. The seed data also holds
  `DISTINGUISHING_FEAT`, `REQUIRED_FEATURE` and `OPTIONAL_FEATURE`, but no
  OMS code picks them. An outside caller of the product REST endpoints in
  `oms.rest.xml`, or a data load, could still store them.
- **A removed option:** the sync deletes the `ProductFeatureAppl` row. It
  does not set `thruDate`. As the sync leaves them, the rows show the
  options a product has now, not the ones it had.
- **Identifiers:** `GoodIdentification`, one dated row per type, such as
  `SKU`, `UPCA` for the barcode, and `ERP_ID`. The Shopify paths write `SKU`
  and `UPCA`. When one changes, `syncShopifyProduct.groovy` and the
  `FeedServices.xml` feed end the old row with `thruDate` and add a new one.
  The product feed in `shopify-connector` `ProductServices.xml`
  (`update#ProductAndVariants`) changes the value on the current row.
  `ERP_ID` comes from the ERP import, `store#ProductIdentification` in `oms`
  `ProductServices.xml`. It also updates the value in place, and the audit
  log keeps its history. Most readers filter by date, such as the order
  feeds in `ofbiz-oms-usl` `OrderServices.xml`.
- **Prices:** `ProductPrice`, keyed by product, price type, purpose,
  currency, store group and `fromDate`. The Shopify sync writes `LIST_PRICE`
  with purpose `PURCHASE`, in the store's default currency, for the store's
  `primaryStoreGroupId`. When the Shopify price changes, the sync paths in
  use store the new price on the current row and keep its `fromDate`. So
  `ProductPrice`
  holds the current Shopify price, not its history.

## Worked example

Need: "Report last month's sales of one collection by color."

1. The book entities are PRODUCT FEATURE and PRODUCT FEATURE
   APPLICABILITY. The OMS records are `ProductFeature` and
   `ProductFeatureAppl`.
2. An order line holds the variant, in `OrderItem.productId`. The variant's
   color is one of its `STANDARD_FEATURE` rows, read with a date filter and
   joined to `ProductFeature`.
3. The color rows are the ones whose feature type is the store's color
   option. When the Shopify option is named "Color", the sync finds the
   seeded `COLOR` type by its description. A store whose option is named
   "Colour" gets a type with a generated id. The design asks the Expert User
   which option names count as color, and finds the types by description.
4. The collection is a `ProductCategory`, read through the classification
   pattern.

No new entity and no new field. The change is one report query.

## Wrong designs the reviewer refutes

These apply to the product records themselves. A reporting dimension or a
stored copy of an outside payload may flatten the same facts into fields.

1. **A field per option on the product**, such as `Product.color` or
   `Product.ringSize`. `ProductFeature` and `ProductFeatureAppl` hold
   option values, with dates.
2. **A parent field or a new grouping entity for variants**, such as
   `Product.parentProductId` or `ProductVariantGroup`. A dated
   `ProductAssoc` row of type `PRODUCT_VARIANT` already links the virtual to
   each variant.
3. **A variant's option values read with the wrong feature application
   type.** In the OMS a variant's own values are `STANDARD_FEATURE` rows.
   The virtual holds the choices as `SELECTABLE_FEATURE` rows. A read of
   `DISTINGUISHING_FEAT`, `REQUIRED_FEATURE` or `OPTIONAL_FEATURE` finds no
   rows written by the OMS: those types are seeded, and no OMS code picks
   them.
4. **A fixed feature type id for a merchant's own option**, such as
   `productFeatureTypeId = 'MATERIAL'` when no seeded type has that
   description. The sync finds the type by the option name and creates one
   with a generated id when none matches. A seeded id such as `COLOR` holds
   only when the store's option name matches its description. Find the type
   by its description, or ask the Expert User which names count.
5. **A new field for an identifier or a price history.** A field such as
   `Product.upc` repeats what `GoodIdentification` holds, by type and
   dated. Past Shopify prices are not in `ProductPrice`, because the sync
   stores the new price on the current row. A design that needs them names where they
   come from.
