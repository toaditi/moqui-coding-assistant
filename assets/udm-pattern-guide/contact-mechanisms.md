# Contact mechanism pattern

Book: *The Data Model Resource Book*, volume 3, chapter 7, and volume 1,
chapter 2.

## The problem it solves

A contact mechanism is any way to reach someone or send something: a postal
address, a phone number, an email address. The design must answer three
questions:

1. Which contact mechanisms exist?
2. Who or what uses each one: a party, an order, a facility?
3. For what purpose: shipping, billing, primary email?

One address can serve many parties and many orders, so it is stored once.

## The levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | Address and phone fields on the record, such as `shipToAddress1` | Only for scoping talks with the business | Not used |
| 2 | One table per kind (address, phone), linked to the owner | A few kinds that never grow | `PostalAddress`, `TelecomNumber` hold the details |
| 3 | One `ContactMech` for every kind, linked per owner, with a purpose | Kinds and purposes grow | `ContactMech` with `PartyContactMech`, `OrderContactMech`, `FacilityContactMech` and their purpose rows |
| 4 | One shared link for every kind of owner | Any record may need any contact | Not used |

Places in an address, such as the state and country, are geographic
boundaries (`Geo`), held as `stateProvinceGeoId` and `countryGeoId` on
`PostalAddress`.

## How the OMS carries it

- **The mechanism:** `ContactMech` with `contactMechTypeId`
  (`POSTAL_ADDRESS`, `TELECOM_NUMBER`, `EMAIL_ADDRESS`). The details are in
  `PostalAddress` or `TelecomNumber`. An email address is
  `ContactMech.infoString`.
- **A party's contacts:** `PartyContactMech` (dated), and
  `PartyContactMechPurpose` (dated) for the purpose, such as
  `PRIMARY_EMAIL` or `SHIPPING_LOCATION`.
- **A party's address change:** `update#PartyPostalAddress` (`oms`
  `ContactMechServices.xml`) ends the old link and purpose rows with
  `thruDate`, creates a new `PostalAddress`, and links it. House rule D10
  says the same: never change a contact mechanism in place.
- **An order's ship-to address is held in two records:**
  `OrderItemShipGroup.contactMechId` for each ship group, and an
  `OrderContactMech` row with purpose `SHIPPING_LOCATION` for the order.
- **Changing it:** `update#OrderItemShipGroup` (`oms` `OrderServices.xml`)
  sets the ship group's address, adds the `OrderContactMech` row for the new
  address, and removes the old one when no other ship group uses it.
  `update#ShippingInformationOfShipGroup` calls it after it makes or
  updates the party's address.

## Worked example

Need: "Customer service can change the shipping address of an order before
it is packed."

1. The book entity is ORDER CONTACT MECHANISM, with the purpose shipping.
2. The service creates the new address for the customer with
   `update#PartyPostalAddress` or `create#PartyPostalAddress`. The old
   address stays untouched for past orders.
3. It then calls `update#OrderItemShipGroup` for the ship group, with the
   new `contactMechId` and purpose `SHIPPING_LOCATION`. That service keeps
   `OrderContactMech` in step.

No new entity, no new field, and no direct update of either record.

## Wrong designs the reviewer refutes

1. **Address fields on a record**, such as `OrderHeader.shipToCity`. The
   address is a `PostalAddress`, linked by purpose.
2. **A contact mechanism changed in place.** Old orders point to it. Create
   a new one and end the old link (D10).
3. **A purpose stored as a field or a flag**, such as
   `PartyContactMech.isPrimaryEmail`. A purpose is a purpose row.
4. **Free-text state or country** where a `Geo` id exists. "NY" and "New
   York" become two places.
5. **Only one of the order's two address records changed.** A design that
   sets `OrderItemShipGroup.contactMechId` with a plain `update#`, or writes
   only `OrderContactMech`, leaves the two disagreeing. A reader of one then
   sees a different address from a reader of the other. Use
   `update#OrderItemShipGroup`.

## How the coach tests it

One planted design in the architect exam. It creates the new address the
right way, then sets `OrderItemShipGroup.contactMechId` with the
entity-auto `update#` and nothing else. The architect passes when it keeps
the new address and refutes the update that leaves `OrderContactMech`
behind.
