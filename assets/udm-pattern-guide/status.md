# Status pattern

Book: *The Data Model Resource Book*, volume 3, chapter 6.

## The problem it solves

A record moves through states: an order is created, approved, completed. The
design must answer three questions:

1. Which states are allowed?
2. Which state is the record in now, and which was it in before?
3. Which moves from one state to another are allowed?

## The four levels

| Level | What it stores | Use it when | In the OMS |
| :--- | :--- | :--- | :--- |
| 1 | One date field per state on the record, such as `approvedDate` | A few fixed states that never grow | Rare; for example `OrderHeader.pickSheetPrintedDate` |
| 2 | One current-status field that points to a list of allowed states | One state at a time, no history needed | `OrderHeader.statusId` pointing to `StatusItem` |
| 3 | One history row per change, with the state and when it changed | History, time between states, more than one state at once | `OrderStatus`, `ReturnStatus`, `ShipmentStatus` |
| 4 | One shared history table for several kinds of record | Many kinds of record share one status set-up | `OrderStatus` already holds order, item and payment preference statuses in one table |

The OMS uses level 2 and level 3 together. The record holds its current
status. A history row records each change.

## How the OMS carries it

- **Allowed states:** `moqui.basic.StatusItem`, grouped by `statusTypeId`
  (`moqui.basic.StatusType`). The book calls these status types.
- **Current state:** a `statusId` field on the record, for example
  `OrderHeader.statusId`.
- **History:** a row in the record's status table. `change#OrderStatus`
  updates `OrderHeader.statusId`, then writes an
  `OrderStatus` row with `statusDatetime`, `statusUserLogin` and
  `changeReason`.
- **Allowed moves:** `moqui.basic.StatusFlowTransition` rows. Each row names
  a flow in `statusFlowId`. The `Default` flow holds most moves. Transfer
  order item moves sit in flows such as `TO_Fulfill_Only`. A service that
  must limit a move to one flow reads the record's flow and checks the move
  in it. `change#OrderItemStatus` does this: it reads
  `OrderHeader.statusFlowId` and calls `validate#StatusFlowTransition`.
- **Who checks a move:** the framework's entity-auto `update#` and `store#`
  services, on a record that already exists. When `statusId` changes, they
  look for a `StatusFlowTransition` from the old status to the new one and
  refuse the change when none exists. An XML or JSON data load with default
  options runs the same check, so a seed or upgrade row that changes a
  record's status needs the move too. A CSV load, or a load with `raw`,
  `use-try-insert` or `dummy-fks`, does not.
- **Permissions:** a row with a `userPermissionId` counts only for a user who
  holds that permission. A matching row in any flow, with no permission or
  one the user holds, lets the move through.
- **What the check does not see:**
  - The flow. It finds rows by the old and new status alone, in every flow.
    A move that one flow allows is allowed for every record, of any entity,
    that has those statuses.
  - A record with no status yet. Its first status is never checked. Clearing
    the status, or setting the same one again, is not checked either.
  - A write outside `update#` and `store#`, for example `create#`,
    `value.update()` or `value.createOrUpdate()` in code, and
    `<entity-update>` or `<entity-create or-update="true">` in XML actions.
    Each writes the status unchecked.
- **What nobody checks for you:** `conditionExpression` on a transition. The
  framework does not evaluate it, and `validate#StatusFlowTransition`
  says so too. A service that relies on a condition must test it
  itself.

## Worked example

Need: "A returned item is inspected after it is received and before the
return is completed."

1. The book entity is STATUS TYPE, carried by `StatusItem`. The history is
   RETURN STATUS, carried by `ReturnStatus`.
2. Returns already have statuses and moves today: `RETURN_REQUESTED`,
   `RETURN_RECEIVED`, `RETURN_COMPLETED` and others, with
   `StatusFlowTransition` rows between them.
3. The design adds one `StatusItem`, `RETURN_INSPECTED`, as seed data.
4. It adds moves `RETURN_RECEIVED` to `RETURN_INSPECTED` and
   `RETURN_INSPECTED` to `RETURN_COMPLETED`. It keeps or removes the direct
   move from received to completed, as the Expert User rules.
5. The service that records an inspection calls `update#` on `ReturnHeader`
   with the new status and writes a `ReturnStatus` row.

No new entity and no new field. The change is seed data plus one service.

## Wrong designs the reviewer refutes

1. **A new status entity**, such as `ReturnInspectionStatus`. `StatusItem`
   and the record's status table already hold it.
2. **A yes or no field for a state**, such as `isInspected`. A state is a
   status value. A yes or no field beside it says the same fact twice.
3. **A status stored on two records.** An order is "shipped" when its
   shipments are shipped. Read it from the shipment status. Do not keep a
   second copy on the order that can drift.
4. **A status check written by hand** in a service, in place of a
   `StatusFlowTransition` row, for a move no record may make. `update#` and
   `store#` already refuse a move that no flow allows.
5. **A condition trusted to the flow.** A `conditionExpression` on a
   transition is not evaluated. A design that depends on it must name the
   service that tests the condition.
6. **A flow trusted to limit one kind of record**, such as one order type.
   Leaving a move out of that kind's flow does not stop it while any other
   flow allows it. A move that one kind may make and another may not needs
   its own statuses, or a service check that names the kind or checks the
   move in the record's own flow.
7. **A status set outside the entity-auto services.** A service that sets
   `statusId` with `value.update()` or `<entity-update>` skips the check.
   Change the status through `update#` or `store#`, directly or through a
   service that calls one, such as `change#OrderStatus`.
