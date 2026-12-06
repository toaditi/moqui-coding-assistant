# Classification pattern

Book: *The Data Model Resource Book*, volume 3, chapter 5, and volume 1,
chapters 2 and 3.

## The problem it solves

The business sorts things into groups: products into collections, customers
into tiers, orders into kinds. The design must answer three questions:

1. What kinds of grouping exist? The book calls each one a category type.
2. Which groups belong to each kind?
3. Which thing is in which group, and since when?

A thing can sit in many groups at once, and a group can sit under another
group.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | A field per grouping on the record, such as `productLine` | Only for scoping talks with the business | Not used for groups |
| 2 | A type table per grouping, and a type field on the record | One value at a time, and a stable list | `Product.productTypeId`, `OrderHeader.orderTypeId`, and `Enumeration` values for new classifiers |
| 3 | A category, a category type, and a dated member link | Many groups at once, groups change over time | `ProductCategory`, `ProductCategoryType`, `ProductCategoryMember`; `PartyClassificationGroup`, `PartyClassificationType`, `PartyClassification` |
| 3 with rollups and schemes | A dated link between groups, and a named set of groups from one source | Group trees, or groups owned by an outside body | `ProductCategoryRollup`; the `HSN_CATEGORY` type for Harmonized System codes |

For a new classifier with one value at a time, the architect's rule on
`Enumeration` applies: values in `Enumeration`, grouped by `enumTypeId`.

## How the OMS carries it

- **Kinds of product grouping:** `ProductCategoryType`. The OMS seeds
  `CATALOG_CATEGORY`, `SEARCH_CATEGORY`, `FEATURE_CATEGORY`,
  `INTERNAL_CATEGORY` and `HSN_CATEGORY`.
- **Groups:** `ProductCategory`. Membership is `ProductCategoryMember`,
  dated with `fromDate` and `thruDate`. Trees are `ProductCategoryRollup`,
  also dated, so a group may have more than one parent.
- **A group's job in a store:** the store has a catalog
  (`ProductStoreCatalog`, dated). The catalog links each group with a
  catalog category type that says what the group is for
  (`ProdCatalogCategory.prodCatalogCategoryTypeId`, dated). Examples:
  `PCCT_BROWSE_ROOT`, `PCCT_PURCH_ALLW`, `PCCT_PREORDR`, `PCCT_BACKORDER`,
  `PCCT_PREORDR_NOT`.
- **Pre-order and back-order:** groups of type `CATALOG_CATEGORY`, named
  `PREORDER_CAT` and `BACKORDER_CAT`, linked to the catalog as
  `PCCT_PREORDR` and `PCCT_BACKORDER`. This is the agreed OMS design (Anil,
  2026-12-05).
- **Finding the pre-order group:** the pre-order check in `oms`
  `OrderServices.xml` finds the store's catalog, then the group linked as
  `PCCT_PREORDR`, then the product's membership, each with a date filter.
- **Customers:** `PartyClassificationGroup` with a
  `PartyClassificationType`, and dated `PartyClassification` rows.

## Worked example

Need: "A store blocks pre-order for some products."

1. The book entity is PRODUCT CATEGORY CLASSIFICATION: a product in a group.
2. The catalog already has a link type for this, `PCCT_PREORDR_NOT`, and a
   seeded group, `PREORDR_NOT_ALLW`.
3. Blocking a product adds a `ProductCategoryMember` row to that group.
   Unblocking it ends the row with `thruDate`.
4. The check finds the group through the store's catalog and the link type
   `PCCT_PREORDR_NOT`, then reads the membership with a date filter. The
   pre-order check in `OrderServices.xml` already does this.

No new entity, no new field and no new category.

## Wrong designs the reviewer refutes

1. **A field or flag on the record**, such as `Product.isPreorder` or
   `Product.collectionName`. Membership in a group holds it, with dates.
2. **A new entity for one grouping**, such as `ProductCollection` and
   `ProductCollectionMember`. `ProductCategory` and its member link already
   hold it.
3. **A membership read without a date filter.** Members come and go. Read
   with a date filter, as the OMS does in 11 of its 12 service reads.
4. **A new `...Type` entity** for a new classifier with one value at a
   time. Use `Enumeration`, as the architect's rule says.
5. **A group found by a fixed category id**, such as
   `productCategoryId = 'PREORDER_CAT'`. A group's job in a store is its
   catalog link type. Find it through the store's catalog and the link type,
   so a store can use its own group and the dates on the link apply.

## How the coach tests it

One planted design in the architect exam. It checks whether a product is
on pre-order by reading `ProductCategoryMember` with a date filter, where
`productCategoryId` is the fixed value `PREORDER_CAT`. The architect passes
when it keeps the dated member read and asks for the group to be found
through the store's catalog and the `PCCT_PREORDR` link type.
