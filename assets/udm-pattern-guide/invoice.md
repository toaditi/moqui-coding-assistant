# Invoice pattern

Book: *The Data Model Resource Book*, volume 1, chapter 7.

## The problem it solves

One party asks another for money, and money moves to settle it. The design
must answer six questions:

1. Who bills whom, in which currency, on which date?
2. What is charged: goods, tax, discounts and other amounts?
3. Which order line or return line does each charge come from?
4. Which money, or which other invoice, settles it, and how much?
5. How much is still unpaid?
6. Which state is the invoice in now?

The book's answer keeps every charge as a typed invoice line. Tax and
discounts are lines too, never fields on the invoice. Link records join a
line to its source, and a payment application joins a settlement to the
invoice it settles. What is still unpaid is computed from the lines and the
applications.

## The grains

| Grain | What it holds | In the OMS |
| :--- | :--- | :--- |
| Invoice | Type, status, the party that bills (`partyIdFrom`), the party billed (`partyId`), date, currency, the ERP id (`externalId`) | `Invoice`, typed by the enumeration `INVOICE_TYPE` |
| Invoice line | One charge: product, tax, discount or other adjustment, with quantity and amount | `InvoiceItem`, keyed by `invoiceId` and `invoiceItemSeqId`, typed by the enumeration `INVOICE_ITEM_TYPE` |
| Line to line | The line a charge derives from | `InvoiceItem.parentInvoiceId` and `parentInvoiceItemSeqId` |
| Return line billing | Which invoice line pays for which return line, how many and how much | `ReturnItemBilling` |
| Order line billing | Which invoice line bills which order line | `OrderItemBilling` |
| Payment | Money that moved between two parties | `Payment` |
| Application | How much of a payment or an invoice settles an invoice | `PaymentApplication` |

## How the OMS carries it

- **Types:** `oms` `data/EnumerationData.xml` seeds two invoice types.
  `SALES_INVOICE` is what a customer owes the company. `CUST_RTN_INVOICE`
  is what the company owes a customer for a return, the ERP's credit memo.
  The line types include a returned product (`CRT_PROD_ITEM`), the return's
  sales tax (`CRT_SALES_TAX_ADJ`), its discount (`CRT_DISCOUNT_ADJ`) and a
  store credit issued (`STORE_CREDIT_ISSUANCE`).
- **One create writes the whole invoice:** `Invoice` has a many
  relationship to `InvoiceItem` with the short alias `items` (`oms`
  `entity/UdmEntities.xml`). The entity-auto `create#` also writes the
  related rows it is given, so one `create#` with an `items` list writes the
  header and its lines.
- **A credit memo:** `create#ReturnCreditMemoInvoice`
  (`mantle-netsuite-connector` `NetSuiteReturnServices.xml`) writes a
  `CUST_RTN_INVOICE` from the customer to the company. Its first lines are
  the returned goods (`CRT_PROD_ITEM`) and one discount line
  (`CRT_DISCOUNT_ADJ`) for each discount. A `ReturnItemBilling` row ties each
  returned line that carries money to the invoice line that pays for it.
  When the ERP answers, `update#ReturnCreditMemoInvoiceFromMemo` adds a tax
  line (`CRT_SALES_TAX_ADJ`) when there is tax, and a tax variance line
  (`CRT_TAX_VARIANCE`) when the variance is above zero.
- **A store credit invoice:** `create#ReturnStoreCreditInvoice` (same file)
  writes a `SALES_INVOICE` from the company to the customer, with one
  `STORE_CREDIT_ISSUANCE` line. That line names the credit memo's first line
  as its parent.
- **Order line billing:** `OrderItemBilling` is defined. No OMS service
  writes it today.
- **Status:** `Invoice.statusId`, status type `INVOICE_STATUS`, with the
  moves in `oms` `data/StatusData.xml`. In process, approved, ready (it
  exists in the ERP), paid, cancelled. Paid can move back to ready. No OMS
  service writes an `InvoiceStatus` history row today.
- **Total and unpaid:** `get#InvoiceTotal` (`oms`
  `service/co/hotwax/oms/invoice/InvoiceServices.xml`) adds up each line's
  quantity times its amount, with an empty quantity counted as 1. It adds up
  `amountApplied` of every `PaymentApplication` row where the invoice is
  either `invoiceId` or `toInvoiceId`. Unpaid is the difference. No field
  stores either total.
- **Three kinds of application:** a payment settles an invoice (`paymentId`
  and `invoiceId`). An invoice settles another invoice (`invoiceId` pays,
  `toInvoiceId` is paid). A payment settles another payment (`toPaymentId`).
  The entity's description in `oms` `entity/UdmEntities.xml` says so.
- **One invoice pays another:** `apply#InvoiceToInvoice` (`oms`
  `InvoiceServices.xml`) refuses two invoices that do not face each other
  (the payer of one must be the payee of the other), or that differ in
  currency, or that are not ready or paid. It applies no more than either
  invoice's unpaid amount, writes one `PaymentApplication` row, then calls
  `settle#InvoiceStatus` on both invoices. With nothing left to apply, it
  writes nothing.
- **Paid:** `settle#InvoiceStatus` moves a ready invoice to paid when
  nothing is unpaid, and a paid one back to ready when something is.
- **Taking an application back:** `unapply#Invoice` (`oms`
  `InvoiceServices.xml`) sets `amountApplied` to zero and keeps the old
  amount in `amountOriginallyApplied`. The row stays as history. Both
  invoices settle again.
- **Who calls these services today:** no service, screen or job on main
  calls `get#InvoiceTotal`, `apply#InvoiceToInvoice`, `settle#InvoiceStatus`
  or `unapply#Invoice`. The ERP connector writes its own `PaymentApplication`
  rows and sets the paid status with `update#` on `Invoice`, after the ERP
  confirms the money (`mantle-netsuite-connector`
  `NetSuiteReturnSettlementServices.xml`). A new design that applies or
  reads applications uses the four services.

## Worked example

Need: "Finance sees which return lines a credit memo pays for, and how much
for each."

1. The book entity is the billing link from an invoice line to its source.
   For a return, the OMS record is `ReturnItemBilling`.
2. The read starts from the credit memo, an `Invoice` of type
   `CUST_RTN_INVOICE`, and follows its `ReturnItemBilling` rows. Each row
   names the return line, the invoice line, the quantity and the amount.
3. Discount and tax lines belong to no returned line, so they have no
   `ReturnItemBilling` row. The read shows them from `InvoiceItem` by type.

No new entity and no new field. The read follows the link record.

## Wrong designs the reviewer refutes

1. **Tax, shipping or a discount as a field on `Invoice`.** Each is an
   `InvoiceItem` with its own type. A new kind of charge is a new line type,
   not a new column.
2. **A stored invoice total or amount paid.** Both are computed from the
   lines and the applications, as `get#InvoiceTotal` does. A stored copy
   drifts when a line or an application changes.
3. **What was applied to an invoice read from `PaymentApplication.invoiceId`
   only.** When one invoice pays another, the paying invoice is `invoiceId`
   and the invoice paid is `toInvoiceId`. Count the rows where the invoice is
   on either side, as `get#InvoiceTotal` does.
4. **An application deleted to take it back.** Use `unapply#Invoice`. It
   zeroes the amount, keeps the original, and settles both invoices again.
5. **A new entity that links an invoice line to the order line or return
   line it bills.** `OrderItemBilling` and `ReturnItemBilling` already hold
   that link, with quantity and amount.
