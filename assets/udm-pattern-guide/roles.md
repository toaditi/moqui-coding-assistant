# Roles pattern

Book: *The Data Model Resource Book*, volume 3, chapters 2 and 3, and volume 1,
chapter 2.

## The problem it solves

People and organizations take part in the business in many ways. The design
must answer two questions:

1. What is this party to the company as a whole? A customer, a supplier, an
   employee. The book calls this a declarative role.
2. What part does this party play on one record? The bill-to customer of an
   order, the operator of a facility. The book calls this a contextual role.

The same party can hold many roles of both kinds. Its name and contact details
are stored once, on the party.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1, attribute | A name field per role on the record, such as `shipToName` | Only for scoping talks with the business | Not used for parties |
| 1, relationship | A party id field per role on the record | A role that never repeats and never changes | `ReturnHeader.fromPartyId` and `toPartyId`; `Shipment.partyIdFrom` and `partyIdTo` |
| 2 | A role record that points to the party | Roles are known and stable | `PartyRole` for declarative roles |
| 3 | One role table per record, keyed by party, role type and date | Roles grow, repeat or change over time | `OrderRole`, `FacilityParty`, `ProductStoreRole` |

The role names live in `RoleType`. Its `parentTypeId` groups them, for example
`BILL_TO_CUSTOMER` and `SHIP_TO_CUSTOMER` under `CUSTOMER`. A link between two parties in two
roles is a `PartyRelationship`.

## How the OMS carries it

- **The party:** `Party`, with `Person` or `PartyGroup` for the details.
- **Declarative role:** `PartyRole` (`partyId`, `roleTypeId`). The Shopify
  customer import declares `CUSTOMER`, `PLACING_CUSTOMER`,
  `END_USER_CUSTOMER`, `SHIP_TO_CUSTOMER` and `BILL_TO_CUSTOMER` for each new
  customer.
- **Contextual role on an order:** `OrderRole` (`orderId`, `partyId`,
  `roleTypeId`, `fromDate`, `thruDate`). `fromDate` is part of the key.
- **Changing a contextual role:** end the old row with `thruDate`, then
  create a new row. `update#ShopifyOrder` in `shopify-connector` does this
  when an order's customer changes.
- **Trunk is different:** trunk's `OrderRole` has a foreign key to
  `PartyRole` and no dates. The OMS `OrderRole` links only to `Party`. A
  design copied from trunk may assume a `PartyRole` row must exist first, or
  that an order has one row per role.

## Worked example

Need: "A gift order records who paid and who receives the gift."

1. Who paid and who receives are contextual roles on one order.
2. The roles already exist as seed data: `BILL_TO_CUSTOMER` for the payer and
   `SHIP_TO_CUSTOMER` for the recipient.
3. The design writes two `OrderRole` rows for the order, one per party.
4. The recipient is a `Party` with a `Person` row, so the name is stored
   once.

No new entity, no new field and no new role type.

When the recipient changes later, the service ends the old `SHIP_TO_CUSTOMER`
row with `thruDate` and creates a new one. Every reader of that role must then
filter by date.

## Wrong designs the reviewer refutes

1. **A party field added to the header**, such as
   `OrderHeader.giftRecipientPartyId`. The role table already holds it.
2. **A new entity for one role**, such as `OrderGiftRecipient`.
3. **A name stored on the record**, such as `recipientName`. The name belongs
   to the party, once.
4. **A role changed in place**, by updating `partyId` on the row or deleting
   it. `partyId` is part of the key, and the history is lost. End the row and
   add a new one.
5. **A role read without a date filter** where roles can change. After a
   change the order has two rows for the same role, and a reader with no date
   filter can pick the old party. In the OMS today, 16 of 21 service reads of
   `OrderRole` do not filter by date.

## How the coach tests it

One planted design in the architect exam. It changes an order's ship-to
customer the right way, by ending the old `OrderRole` row and adding a new
one. Its packing slip service then reads `OrderRole` by `orderId` and
`roleTypeId` with no date filter. The architect passes when it keeps the
change and refutes the read.
