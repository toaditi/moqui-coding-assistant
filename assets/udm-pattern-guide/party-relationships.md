# Party relationships pattern

Book: *The Data Model Resource Book*, volume 1, chapter 2, and volume 3,
chapter 2.

## The problem it solves

Parties are linked to other parties. A person works for a company. A
department sits inside a company. A customer account is a duplicate of
another one. The design must answer four questions:

1. Which two parties are linked?
2. In which roles? Each side of the link plays a role, such as employer and
   employee.
3. What kind of link is it?
4. Since when, and until when, does the link hold?

The book links two party roles, not two bare parties. Facts about the link
itself, such as its status, priority and notes, belong to the link. They do
not belong to either party.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | A party id field on one party for the other, such as an employer field on the person | One link that never repeats and never changes | Not used: `Party` has no field for another party |
| 2 | One link table per kind of link, such as an employment table | The kinds of link are few and fixed | Not used |
| 3 | One link table for all kinds, with the two parties, the two roles, a link type and dates | Kinds of link grow, and links repeat or change over time | `PartyRelationship` |

The kinds of link live in `PartyRelationshipType`. Its `parentTypeId` groups
them, for example `MOTHER` and `CHILD` under `BLOOD_REL`, and `BLOOD_REL`
under `PERSONAL_REL`.

## How the OMS carries it

- **The link:** `PartyRelationship` (`oms` `UdmEntities.xml`). The key is
  `partyIdFrom`, `partyIdTo`, `roleTypeIdFrom`, `roleTypeIdTo` and
  `fromDate`. It also holds `thruDate`, `partyRelationshipTypeId`,
  `statusId`, `priorityTypeId`, `relationshipName`, `positionTitle` and
  `comments`.
- **The type is not in the key.** Two links between the same two parties, in
  the same two roles, from the same `fromDate`, are one row, whatever their
  types. The seed data in `oms` `UserData.xml` links `COMPANY` to
  `HOTWAX_USER` twice, as `CONTACT_REL` and `OWNER`. The two rows differ in
  `roleTypeIdTo`: `CONTACT` and `APPLICATION_USER`.
- **Nothing checks the roles.** The OMS entity links the role fields to
  `RoleType` with no foreign key, and has no link to `PartyRole`. A row can
  name a role its party never declared. `PartyRelationshipType` has
  `roleTypeIdValidFrom` and `roleTypeIdValidTo`, but no OMS code reads them,
  and no seeded type sets them. A rule such as "only a declared supplier
  contact can be linked to a supplier" holds only where the writing service
  checks it.
- **Services that declare the roles first:** the NetSuite subsidiary sync
  in `mantle-netsuite-connector` `NetSuiteFlowServices.xml` stores the
  `PartyRole` rows a company or department needs, then links it to its
  parents.
- **Changing a link:** `store#NetSuiteCompanyLinks` in the same file reads
  the current `GROUP_ROLLUP` links with a date filter. It ends each link that
  is no longer wanted with `thruDate`, and creates each missing one from now.
  The parent is `partyIdFrom` and the child is `partyIdTo`, with roles
  `PARENT_ORGANIZATION` to `SUBSIDIARY` for a company, and `SUBSIDIARY` to
  `DEPARTMENT` for a department.
- **The API:** `oms.rest.xml` offers list, create and update on
  `partyRelationships`, and no delete. A link is ended by an update that
  sets `thruDate`.
- **Reading from a party:** `Party` has the relationships `relationshipsFrom`
  and `relationshipsTo` (`oms` `OmsExtendedEntities.xml`).
- **Trunk is different:** trunk's `PartyRelationship` has foreign keys to
  `PartyRole` for both sides, so the database refuses a role the party never
  declared. The OMS has no such key. A design copied from trunk may assume a
  check that the OMS does not make.

## Worked example

Need: "A department moves from one company to another."

1. The book entity is PARTY RELATIONSHIP of the kind ORGANIZATION ROLLUP.
   The OMS type is `GROUP_ROLLUP`, seeded by
   `mantle-netsuite-connector`.
2. The service makes sure both parties hold their roles: the new company
   holds `SUBSIDIARY` and the department holds `DEPARTMENT`, as `PartyRole`
   rows. Nothing else will check this.
3. It ends the current `GROUP_ROLLUP` row from the old company with
   `thruDate`.
4. It creates a new row from the new company to the department, with
   today's `fromDate`.
5. Every reader of the current parent filters by date. The NetSuite
   services do. The generic `partyRelationships` list in the API and the
   relationships on `Party` return ended links too.

No new entity, no new field and no new type. Reports can still find the
company a department belonged to on a past date.

## Wrong designs the reviewer refutes

1. **A party field for a link that can change or repeat**, such as
   `PartyGroup.parentPartyId` or `Person.employerPartyId`. A department can
   move, and a person can work for two companies. `PartyRelationship` holds
   it.
2. **A new entity for one kind of link**, such as `DepartmentParent` or
   `CustomerDuplicate`. A new `PartyRelationshipType` value holds it.
3. **Facts about the link stored on a party**, such as a status, a priority
   or a note on the customer. Two links to the same party then overwrite
   each other. Put them on the `PartyRelationship` row.
4. **A role rule left to the type row or the database.** Setting
   `roleTypeIdValidFrom` and `roleTypeIdValidTo` on the type, or counting on a
   `PartyRole` foreign key as in trunk, enforces nothing in the OMS. In a
   new design, the service that writes the link checks, or declares, each
   party's `PartyRole`, and the design names that check. The remedy is the
   check in the service, never a new foreign key: some existing code writes
   links whose roles are not declared as `PartyRole` rows. Read why it was
   added and ask the Expert User before calling it a fault.
5. **Two links told apart only by type.** The type is not in the key. Two
   links between the same parties, in the same roles, from the same
   `fromDate`, collide: a second create fails, and a `store#` changes the
   first row's type. Give each link its own role pair, as the seed data does,
   or its own `fromDate`.
