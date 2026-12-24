---
name: moqui-entity
description: Author or edit Moqui entities and view-entities while preserving local data model patterns, naming, descriptions, relationships, and short-alias conventions. Use when the user asks to add fields, relationships, entities, or view-entities in `entity/*.xml`.
---

# Moqui Entity

## Procedure

1. Find the target component and inspect the nearest entity file that models related data.
2. Read adjacent entities and view-entities before editing so field naming, package usage, and relationship style stay consistent.
3. Preserve local modeling patterns while applying Moqui defaults:
   - `UpperCamelCase` entity names
   - `lowerCamelCase` fields
   - fully qualified entity names when referencing entities (e.g. `org.apache.ofbiz.order.order.OrderHeader`), matching Moqui convention; use the same qualified pattern in data files and other framework artifacts
   - `short-alias` on entities and relationships where the component uses them
   - `<description>` blocks
   - a field, entity or enumeration type that classifies is a Type (`productTypeId`), never Kind, Category or Sort. An existing name is cited as it is, and a record the data model already names, such as `ProductCategory`, keeps its name: house rule C17 in `assets/moqui-house-rules.md`
4. Keep structural changes narrow:
   - prefer extending an existing entity file when it already owns the same area
   - add indexes, relationships, and audit or encryption flags only where the requirement justifies them
   - add no entity that records who updated a field, when or why, when that field has `enable-audit-log`: its `EntityAuditLog` rows already hold it (house rule D1)
5. Run:
   - `python3 ../../scripts/moqui_quality_audit.py audit --root "<repo-root>" --paths "<entity-file>"`
6. Verify the smallest compile or runtime path that exercises the changed entity contract.

## Smell words — when a description means "view-entity"

| When the design or code says… | It means… |
|---|---|
| "for each X, look up its Y" | a loop with lookups → one view-entity find |
| "filter X by a field that lives on Y" | a join → view-entity |
| "check it is still valid / current / not expired" | `<date-filter/>` on the dated member |
| "then sort and take the first / second" | `<order-by>` in the find — never sort in memory |
| "count / total per group" | alias with `function="count|sum"` — never accumulate in a loop |

Before declaring a new view: search the component's `entity/*.xml`
and the framework's built-ins — the join often already exists
(`GeoAssocAndToDetail`, `FacilityContactDetailByPurpose`,
`ShopifyShopAndProduct`…). Reuse beats redeclaring.

**Index check for every view:** for each join key and condition field
in the view, confirm coverage in the member entity's definition — PK,
`<relationship>` (FK indexes are automatic), or a declared `<index>`.
A filtered field with no coverage on a large table = add the
`<index>` in the same change. The entity XML is the metadata — no
database needed.

## Guardrails

- Do not create a parallel entity package when the component already has a stable package for the domain.
- Do not rename entity packages or primary identifiers casually; treat them as contract changes.
- Do not add fields or relationships without checking how nearby services and screens consume them.
- A change to a shared entity goes in the component that defines it, a derivable value is a view-entity aggregate and not a stored field, `fromDate`/`thruDate` mean effective dating only, and a new hand-written primary key in a data file is a readable id of 20 characters or fewer or a number below 100000. See House rules (`../../assets/moqui-house-rules.md`) D2, D8, F1, F2.
- `entity-find-one`/`.one()` only works by primary key and does not throw on duplicate matches (only trace-logs) — use `entity-find`+`getFirst()` for any non-PK "first match" lookup. See Framework pitfalls.
- Use the 4-argument `makeCondition(field, op, value, true)` (`orNull`) for "everything except X" — plain `!=` drops NULL rows, because SQL `NULL != 'X'` is unknown, not true. Same blind spot for `NOT_IN`. See Framework pitfalls.
- To write a single column, build a fresh `ec.entity.makeValue(...).setAll([pks..., field: v]).update()` — calling `update()` on a value read via `find()` emits EVERY column from your snapshot and can silently clobber a concurrent write. See Framework pitfalls.

## References

- Philosophy: `../../assets/moqui-authoring-philosophy.md`
- Change sequence: `../../assets/moqui-change-sequence.md`
- Layout guide: `../../assets/moqui-layout.md`
