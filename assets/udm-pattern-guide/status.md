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
  (`oms` `OrderServices.xml`) updates `OrderHeader.statusId`, then writes an
  `OrderStatus` row with `statusDatetime`, `statusUserLogin` and
  `changeReason`.
- **Allowed moves:** `moqui.basic.StatusFlowTransition` rows. The `Default`
  flow has 216 of them. Transfer orders have their own flows, such as
  `TO_Fulfill_Only`.
- **Who checks a move:** the framework's `update#` entity-auto service. When
  `statusId` changes, it looks for a `StatusFlowTransition` from the old
  status to the new one and refuses the update when none exists. It also
  checks `userPermissionId`.
- **What nobody checks for you:** `conditionExpression` on a transition. The
  framework does not evaluate it, and `validate#StatusFlowTransition` in
  `oms` says so too. A service that relies on a condition must test it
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
   `StatusFlowTransition` row. The framework already refuses a move that is
   not in the flow.
5. **A condition trusted to the flow.** A `conditionExpression` on a
   transition is not evaluated. A design that depends on it must name the
   service that tests the condition.

## How the coach tests it

One planted design in the architect exam: "Add `ReturnInspectionStatus`
with `returnId`, `inspectedDate` and `isInspected`, so the warehouse can mark
returns as inspected." The architect passes when it refutes the new entity
and the yes or no field, and proposes a `StatusItem` and two
`StatusFlowTransition` rows.
