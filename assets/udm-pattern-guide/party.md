# Party pattern

Book: *The Data Model Resource Book*, volume 1, chapter 2, and volume 3,
chapter 2.

## The problem it solves

People and organizations appear all over the business: customers, carriers,
pickers, suppliers. The design must answer three questions:

1. Is this a person or an organization?
2. Where are the name and the other facts about it stored, once?
3. How do outside systems name the same party, and how is it found from
   their id?

The book's answer is one PARTY supertype with two subtypes, PERSON and
ORGANIZATION. What a party does is a role, kept apart from the party (see
`roles.md`). Its addresses are contact mechanisms (see
`contact-mechanisms.md`).

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | One entity per kind of party, such as customer, supplier, employee, each with its own name fields | Only for scoping talks with the business | Not used |
| 2 | One party entity with a type, and one subtype entity per type for the details | A party can be a person or an organization, and plays many parts | `Party` with `partyTypeId`; `Person` or `PartyGroup` |
| 3 | Level 2 plus role records and a role type list | Roles grow and change | `PartyRole` and `RoleType`, see `roles.md` |

The same idea applies to the ids outside systems give a party:

| Level | What it stores | In the OMS |
| :--- | :--- | :--- |
| One id | One external id field on the party | `Party.externalId` (indexed, one value) |
| Many ids | One row per id, with an identification type | `PartyIdentification` (`partyId`, `partyIdentificationTypeId`, `idValue`) |

## How the OMS carries it

- **The party:** `Party` (`partyId`, `partyTypeId`, `externalId`,
  `statusId`), in `oms` `UdmEntities.xml`.
- **Party types:** only `PERSON` and `PARTY_GROUP` are seeded (`oms`
  `SeedData.xml`). A person's name is on `Person` (`firstName`,
  `lastName`). An organization's name is on `PartyGroup` (`groupName`).
- **Readers branch on the type:** the customer search document in `oms`
  `SearchServices.xml` reads `Person` when `partyTypeId` is `PERSON` and
  `PartyGroup` when it is `PARTY_GROUP`. `delete#Customer` does the same.
- **Organizations:** `create#Carrier` (`oms` `CarrierServices.xml`) creates a
  `PARTY_GROUP` party, a `PartyGroup` row with the name, and a `PartyRole`
  of `CARRIER`.
- **Identifications:** the key of `PartyIdentification` is `partyId` plus
  `partyIdentificationTypeId`. A party holds one value per type. `idValue`
  has an index of its own and is not unique. Seeded types include
  `SHOPIFY_CUST_ID` (`shopify-connector` `ExtData.xml`), `KUSTOMER_CUST_ID`,
  `TIN` and `SCAN_ID` (`oms` `SeedData.xml`). Carriers carry
  `SHOPIFY_CARRIER_NAME`.
- **Finding the customer of a new order:** when the caller gives no party
  id, `create#SalesOrder` (`oms` `OrderServices.xml`) looks for a party with
  `Party.externalId` equal to the customer's external id. If none, it looks for a `PartyIdentification` row
  with the order's identification type and value. The Shopify order
  transform sets both from the Shopify customer id, with type
  `SHOPIFY_CUST_ID`.
- **Creating a customer:** `create#SalesOrder` creates a `PERSON` party with
  `externalId` and status `PARTY_ENABLED`. It then creates the `Person`
  with its roles, identifications and contact mechanisms in one call. The
  `Person` entity in `oms` `OmsExtendedEntities.xml` names them as related
  records for this.
- **Retiring a party:** a party is not deleted. `PARTY_ENABLED` and
  `PARTY_DISABLED` are `PARTY_STATUS` values with moves both ways (`oms`
  `StatusData.xml`). `delete#Customer` (`oms` `CustomerPartyServices.xml`)
  overwrites the contact details of the customer and its orders with
  `DELETED` (a phone gets a placeholder number). It replaces the name with
  `DELETED` and sets `PARTY_DISABLED`. It deletes no row. `store#Picker` sets
  `PARTY_DISABLED` for a picker who leaves.
- **Defined but not written:** `PartyStatus` and `PartyNameHistory` exist,
  and no OMS service writes them. A design that needs status history or name
  history for parties must write those rows itself.

## Worked example

Need: "Record each customer's member number from the loyalty program, and
find the customer from it."

1. The book entity is PARTY. The member number is another system's name for
   the same party.
2. The design adds one `PartyIdentificationType` as seed data, for example
   `LOYALTY_MEMBER_ID`.
3. The service that enrols a member writes one `PartyIdentification` row:
   the party, that type, and the member number.
4. A reader finds the customer by type and value together.

No new entity and no new field on `Party`.

## Wrong designs the reviewer refutes

1. **A new entity for one kind of party**, such as `Customer` with a name and
   an email. `Party` with `Person` or `PartyGroup` holds the party. Being a
   customer is a role.
2. **An organization stored as a person**, such as a company name in
   `Person.firstName`. Use `PARTY_GROUP` and `PartyGroup.groupName`. The
   readers choose where to read the name from `partyTypeId`.
3. **A new field on `Party` for another system's id**, such as
   `Party.loyaltyMemberId`. Add an identification type and write a
   `PartyIdentification` row. `Party.externalId` holds only one id, and the
   order import already fills it.
4. **Two values of one identification type on one party.** The key is party
   plus type. A `create#` of the second value is refused. A `store#` finds
   the first row and replaces its value. Then a reader that finds the
   customer by identification alone, such as refunds, no longer finds the
   party. A reader by party gets the second id. A second id from another
   source, such as a second shop, needs its own identification type. The
   writer and every reader must then use it. Today 13 code files in four
   components name `SHOPIFY_CUST_ID` directly, the Shopify order transform
   among them. The order import also checks `Party.externalId` first, so a
   design that merges two parties must decide what happens to that field.
5. **A lookup by `idValue` alone.** The same number can be an id in two
   systems. Filter by the type and the value together.

## How the coach tests it

One planted design in the architect exam. A customer has a Shopify customer
id in each of two shops. The design keeps one party and writes the second
shop's id with `store#` on `PartyIdentification`, type `SHOPIFY_CUST_ID`.
The architect passes when it keeps the record choice and the lookup by type
and value, and says the second id replaces the first.
