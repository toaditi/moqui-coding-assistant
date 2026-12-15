# Moqui Framework Pitfalls

Framework behaviors that silently do the wrong thing or fail at runtime. None of these
produce an XML parse error or a compile warning, so they are easy to ship and hard to
diagnose after the fact. Check the relevant section before authoring screens, logic, or
status/seed changes; the static-detectable ones are also flagged by the audit script.

## Screens

### `condition` is ignored on `<container>` / `<container-box>`

`condition` is **not** a valid attribute on `<container>` or `<container-box>`. Per
`framework/xsd/xml-screen-3.xsd`, `condition` is only defined on `<section>`,
`<section-iterate>`, `<label>`, `<button-menu>`, `<container-dialog>`, `<dynamic-dialog>`,
and similar elements. A `<container condition="X">` parses fine but the attribute is
**silently dropped** — the container always renders.

- **Symptom:** a block that "should be hidden" renders anyway; a `${someNullVar}` inside it
  expands to the literal string `"null"`.
- **Fix:** wrap conditional multi-widget blocks in
  `<section name="MyName" condition="..."><widgets>…</widgets></section>`. For a single
  widget that already supports `@condition` (label, button-menu, …), put `condition`
  directly on that element.
- **Audit code:** `screen-container-condition` (warn).

### `<list-options>` `key`/`text` are expand strings, not field names

`<list-options list="X" key="Y" text="Z"/>` treats `key` and `text` as **expandable
strings**, not field references. `key="endpoint"` renders the literal word `endpoint` for
every option and submits that literal as the parameter value — the row's `endpoint` field
is never read. You must interpolate: `key="${endpoint}" text="${description}"`.

- **Symptom:** every dropdown option shows the same literal word; selecting any option
  submits that word instead of the row value, so the downstream call fails.
- **Fix:** `<list-options list="myList" key="${idField}" text="${labelField}"/>`.
- **Audit code:** `screen-list-options-literal` (warn).

## Entities

### `entity-find-one` is a primary-key lookup, not a generic single-record shortcut

`<entity-find-one>` (and `EntityFind.one()` in Groovy for a full-PK condition set) is
documented as "does a find by primary key." Every real usage in the framework's own
services (`moqui.basic.Geo` by `geoId`, `moqui.basic.Uom` by `uomId`, `WikiPageAlias` by its
actual composite PK `wikiSpaceId`+`aliasPath`) targets the entity's *declared* PK fields —
never a non-PK field combination. Using it for a lookup by non-PK fields (e.g. an entity whose
real PK is `parentId`+`childId`, but you're querying by `parentId`+`externalRefId`) diverges
from the tag's documented contract and every precedent in the framework.

- **Fix:** for a non-PK condition, use a plain `<entity-find list="...">` (list-based) and
  take the first result, or a Groovy `ec.entity.find(...).condition(...).list()`. Reserve
  `entity-find-one` strictly for genuine PK lookups.
- **Check before converting:** compare the field names in the condition against the
  entity's `is-pk="true"` fields in its definition — don't assume a lookup is PK-based just
  because it returns "one" record in practice.

### `EntityFind.one()` does **not** throw on multiple matching rows

Unlike JPA's `getSingleResult()` (which throws `NonUniqueResultException`), Moqui's
`.one()` (see `EntityFindImpl.oneExtended`) simply takes the **first row** of the result set
and, at most, emits a `trace`-level log line if a second row exists — never an error, never
a warning. Do not assume `.one()` gives you a fail-fast guarantee against duplicate/
ambiguous data; it silently picks one row and moves on.

- **Symptom:** a lookup you expected to "prove" a row is unique (or fail loudly if it isn't)
  passes quietly even when two rows match, with no log above trace level.
- **Fix:** if uniqueness genuinely matters, check it explicitly (e.g. `.list().size() > 1`
  guard) rather than relying on `.one()` to catch it. When converting a `.one()` call to a
  native `<entity-find-one>` or list-based `<entity-find>`, know that "take the first row" is
  the real, faithful semantics to preserve — not "error if not unique."

### `EntityList.getFirst()` is the safe way to take the first result — not `.first()` or `list[0]`

An `EntityList` (what `<entity-find list="...">` / `.list()` return) declares its **own**
`getFirst()` that returns **null** on an empty list — it never throws. This is *not* the
same as Groovy's generic `DefaultGroovyMethods.first()` (throws `NoSuchElementException` on
empty) or plain `list[0]` indexing (throws `IndexOutOfBoundsException` on empty), and it
takes precedence over any JDK `SequencedCollection.getFirst()` default because it's a
class-declared override.

- **Fix:** `someEntityList.getFirst()?.someField` instead of a truthy-guard-then-`[0]`
  dance, or a generic `.first()` that requires its own try/catch.

### `!=` in an entity condition silently drops NULL rows — use the `orNull` overload

`makeCondition("statusId", NOT_EQUAL, "X")` generates SQL `statusId != 'X'`, and in SQL
`NULL != 'X'` evaluates to **unknown**, not true — so every row where the column is NULL is
silently excluded. This is rarely what "everything except X" means.

- **Symptom:** a filter that looks exhaustive quietly ignores a whole class of rows. If those
  rows represent "not yet processed" work, they are never picked up, with no error.
- **Fix:** use the 4-argument overload, whose last parameter is `orNull`:
  `ec.entity.conditionFactory.makeCondition("statusId", EntityCondition.NOT_EQUAL, "X", true)`
  — it expands to `statusId != 'X' OR statusId IS NULL`
  (`EntityConditionFactoryImpl.makeCondition(String, ComparisonOperator, Object, boolean)`).
  `NOT_IN` has the same NULL blind spot.
- Shorthand constants exist: `EntityCondition.NOT_EQUAL` / `.EQUALS` / `.IN`, so you do not
  need `EntityCondition.ComparisonOperator.NOT_EQUAL`.

### `update()` on a value read from `find()` writes EVERY column, not just the ones you set

An `EntityValue` returned by `find()` has been through `setSyncedWithDb()`, which nulls its
`dbValueMap`. Setting one field then rebuilds that map holding only that field, so
`isFieldModifiedIString` returns true for every *other* field via its `dbIdx == -1` branch —
and `update()` emits the whole row from your snapshot.

- **Symptom:** a lost update. Between your read and your write, another job changed a
  different column on the same row; your `update()` overwrites it with the stale value from
  your snapshot. Worst on paths that never took a `forUpdate` lock.
- **Fix:** for a targeted single-column write, build a fresh value instead of mutating a
  fetched one:
  `ec.entity.makeValue("Entity").setAll([pk1: a, pk2: b, theField: v]).update()`
  A value from `makeValue` is not `isFromDb`, so its map holds only the PK plus that field and
  `update()` emits exactly one column. It also writes a genuine `null`, which entity-auto
  `update#` would drop.

### A view-entity member that no alias names is left out of the join, and its filter goes with it

Moqui joins a `member-entity` only when the find uses it: an `alias` with that `entity-alias`, or a
`complex-alias-field` naming it (`FieldInfo` fills `entityAliasUsedSet`; `EntityFindBuilder.expandJoinFromAlias`
adds the members on the path). A member whose only job is its `<entity-condition>` (an inner-join filter), or a
table named only inside a raw `complex-alias expression="..."` string, is not "used". It is dropped from the SQL,
and so is its condition. No error, no warning.

- **Symptom:** the view returns rows the filter should exclude. A view meant to pick warranty exchange
  orders joined a channel mapping and an exchange-credit member, each with no alias; every exchange order passed,
  and POS exchanges got a line meant for warranty ones. A raw `CASE WHEN LFT.FACILITY_TYPE_ID ...` expression failed
  with `Unknown column 'LFT.FACILITY_TYPE_ID'`, because LFT was never joined.
- **Fix:** give each filtering member an alias. On a grouped view, a `function="count"` alias of a member field keeps
  it joined without adding a group-by column. When the view is itself a `sub-select` member of another view, name
  that alias in the outer view too: a sub-select only selects what the outer view names. In a raw expression, alias
  the fields it reads (a non-PK field, so the view's primary key does not grow).
- **Check:** test every new view with a row it must leave out, not only with one it must return.

## Services

### `ServiceJobRunLock` is not run history

`moqui.service.job.ServiceJobRunLock` holds one row per job with a bare
`lastRunTime` that the scheduler writes as a coordination lock (its own
description: "managed automatically by the service job runner"). Code that reads
it for monitoring runs fine and shows a timestamp — but has no duration, no
error flag, no error text, and misses ad-hoc runs' outcomes. The run-history
entity is `moqui.service.job.ServiceJobRun`: one record per execution with
`startTime`, `endTime`, `hasError`, `errors`, `messages`. The official docs are
explicit: "track execution of Jobs using moqui.service.job.ServiceJobRun
records."

- **Symptom:** a job dashboard or health check shows "last run" but never shows
  failures; errors are invisible until someone reads the log.
- **Fix:** query `ServiceJobRun` by `jobName`, `order-by="-startTime"`, limit 1
  (the `jobName` index makes this cheap). See `moqui-service-engine.md`.

### Catching `ec.message.hasError()` does not undo a transaction already marked rollback-only

A nested service call (an entity-auto `create#`/`update#` service, or any custom service) that
throws — e.g. from a real SQL error, not a graceful `<return error="true">` — runs inside the
*caller's own transaction* by default (`transaction` unset = use-or-begin). The service
engine catches the throw, rolls back, and marks that transaction rollback-only. Your
Groovy/XML catching `ec.message.hasError()` afterward and calling `ec.message.clearErrors()`
only clears the **message facade** — it does *nothing* to the JTA rollback-only flag. Every
subsequent write in that same transaction (including unrelated work later in the same
script) will then fail with something like "transaction not in operable status (Marked
Rollback-Only)."

- **Symptom:** one nested-service failure (e.g. a too-long description hitting a column
  limit) cascades into an unrelated, later, seemingly-unconnected failure further down the
  same script — very confusing to debug, since the *reported* error is the second, unrelated
  one.
- **Fix:** if a nested service call's failure must not be allowed to poison the rest of the
  calling transaction's work, isolate it: `transaction="force-new"` on the *service
  definition*, or `.requireNewTransaction(true)` on the `ServiceCallSync` builder from
  Groovy/inline script (`ec.service.sync().name(...).requireNewTransaction(true)...call()`).
  Both use the same suspend-current/begin-new/rollback-only-scoped-to-the-new-tx mechanism
  (`ServiceCallSyncImpl`) — verify by tracing `sd.txForceNew`/`requireNewTransaction` in that
  class if in doubt, don't assume from the attribute name alone.
- **Only found by running it**: this class of bug does not show up from reading the code —
  it requires actually triggering the nested failure against a real transactional datasource
  (a live test run, not a mocked/unit-style test) to observe the cascade.

### A `<service-call>` without `ignore-error="true"` compiles to an implicit `return`

Moqui's XML-actions code generator emits `if (ec.message.hasError()) return` immediately after
every `<service-call>` that lacks `ignore-error="true"`
(`framework/template/XmlActions.groovy.ftl`, `service-call` macro). `<iterate>` and `<while>`
compile to real Groovy loops, not closures, so that `return` exits the **entire actions
script** — not just the loop iteration.

- **Symptom:** error-handling written *after* the call — a `<log>`, a `clearErrors()`, a
  "skip this item and continue" flag — is **dead code that never runs**, and one failed call
  aborts the whole service silently. Reading the XML top to bottom gives no hint of this.
- **Fix:** to handle a failure yourself, set `ignore-error="true"` on the call. Note the
  framework then logs a warning and calls `ec.message.clearErrors()` for you, so
  `ec.message.hasError()` is already false afterwards — key the recovery off the **result**
  instead (an explicit out-parameter, or a required field being null).
- **Almost always needed together with `transaction="force-new"`** — see "Catching
  `ec.message.hasError()` does not undo a transaction already marked rollback-only" above.
  `ignore-error` alone leaves the caller's transaction rollback-only, so the next service call
  is refused anyway.

### `out-map-add-to-existing` defaults to `true`, so out-maps MERGE across loop iterations

With the default, the generated code does `outMap.putAll(result)` rather than replacing the
map. Combined with the fact that a **null out-parameter is omitted from a service result
entirely**, an out-map reused inside `<iterate>` silently keeps the *previous* iteration's
value for any field the current call returned as null.

- **Symptom:** item N appears to have item N-1's data. With hash/signature comparisons this
  reads as "changed" forever, so the row is reprocessed on every run — a silent, permanent
  loop that looks like a data problem, not a code one.
- **Fix:** set `out-map-add-to-existing="false"` on any `<service-call>` whose out-map is
  reused across iterations. Same applies to `ec.service.sync()` results assigned into a
  long-lived variable.

### `component://` URIs resolve by the *registered* component name, not the directory name

The `name` attribute in a component's `component.xml` is what `component://<name>/...`
resolves against — and it is not guaranteed to match the directory the component lives in
(a directory can be renamed across a repo's history while `component.xml`'s `name` stays
the same, or vice versa). A `<script location="component://my-directory-name/...">` built
from the folder name alone can silently fail to resolve, or resolve to the wrong component.

- **Fix:** always read the target component's `component.xml` `name` attribute directly
  before writing a new `component://` reference (script location, template location,
  dbresource path) — don't infer it from the directory name, even when they usually match.
  If the component already has *other* `component://` self-references (e.g. its own FTL
  templates), grep for one and match its prefix instead of guessing fresh.

### Description/comment/log-message fields have a real column length limit

A field typed `text-medium` (or similar) maps to a real, finite database column
(`VARCHAR(255)` in at least one observed MySQL schema) — not an unbounded text blob. Task
descriptions, comment/note fields, and similar columns built by interpolating raw
identifiers (long external-system reference ids/URIs, verbose multi-clause sentences) can
silently exceed the real limit and fail with `EntitySqlException: ... text value too long` /
`Data truncation: Data too long for column '...'` at write time — a failure that, per the
pitfall above, can also cascade into rollback-only poisoning of the whole transaction if the
write isn't isolated.

- **Fix:** resolve identifiers to their short/internal form before interpolating into a
  stored message, and keep generated description/comment text concise. When in doubt, check
  the field's actual entity-definition type and the target database's real column width —
  don't assume "it's text, it'll fit."

## Logic (Groovy)

### `<else>` binds to its parent `<if>` element, not to the preceding `</if>`

XML actions are a tree, not a statement sequence. The `if` macro renders
`<#if .node["else"]?has_content> else { ... }`, looking up `else` as a **direct child** of the
`if` node it is rendering. So in:

```xml
<if condition="a">
    <if condition="b"> ... </if>
    <else> X </else>          <!-- child of the OUTER if -->
</if>
```

`X` is **a's** else branch, not `b`'s — because `</if>` closed the inner element before
`<else>` appeared. The `else` macro is a no-op when visited in place, so nothing warns you.

- **Symptom:** a whole branch executes under the opposite condition. Shipped in real code as
  a feature that ran only for the accounts it was *disabled* for. XML stays well-formed and
  the service compiles, so only behavior reveals it.
- **Fix:** nest `<else>` inside the `<if>` it belongs to, before that `</if>`. When reviewing,
  check indentation against element nesting — and be extra careful when the `<else>` body
  itself contains another `<if>`.

### `EntityList.findAll` / `find` / `filter` cast the closure result straight to `boolean`

An `EntityList` (what `<entity-find list="...">` returns) overrides `findAll`, `find`, and
`filter` to take a `Closure<Boolean>` and cast the closure's return value **directly to a
primitive `boolean`**. Groovy truthiness does **not** apply. So
`someEntityList.findAll{ it.orderId }` throws
`java.lang.ClassCastException: java.lang.String cannot be cast to java.lang.Boolean` at
runtime whenever the list is non-empty (surfaced via REST as HTTP 400).

- **Subtlety:** the cast only fires for **non-empty** lists, so an empty/not-found path can
  mask the bug (e.g. a real id 400s while a bogus id cleanly 404s).
- **Fix:** always return a real boolean from the closure: `find{ it.orderId != null }`.
- **Safe alternatives:** `.collect` / `.groupBy` / `.collectEntries` / `.each` are **not**
  overridden — they fall through to Groovy DGM and keep normal truthiness.
- **Diagnosis:** the stack trace names `EntityListImpl.findAll(...)` + `Error running
  groovy script`. Do not confuse this with `Error in condition [...]`, which comes from an
  `<econdition ignore="...">` expression and is a different problem.

### A typed service parameter is already parsed and validated, so do not parse it again

The team standard ([forum post 397](https://forum.hotwax.io/t/use-moqui-utilities-for-safe-type-conversion/397)) says to replace `new BigDecimal(...)` and `Timestamp.valueOf(...)` with the
`ec.l10n` parsers. Before reaching for either, check how the value arrives. When it arrives as a service
parameter, declaring its `type` is the whole fix. `ParameterInfo.convertType` routes a String parameter
by declared type: `Timestamp`, `Date` and `Time` go through `ec.l10n.parseTimestamp` / `parseDate` /
`parseTime`, and `Integer`, `Long`, `Float`, `Double`, `BigDecimal` and `BigInteger` go through
`ec.l10n.parseNumber` — each with the parameter's optional `format` attribute. When the parse returns
null the framework adds a validation error naming the value, the type and the format, so the service
fails before the body runs.

- **Symptom of getting this wrong:** a parameter declared `type="String"` and parsed inside the service
  body, which duplicates work the framework does better and loses the validation message.
- **Fix:** declare the real type on the `<parameter>`, add `format` when the caller sends a non-default
  layout, and use the value directly in the body.
- **Where hand parsing is still right:** a value read out of an entity field, a `SystemProperty`, a
  `ServiceJobParameter`, or a JSON payload. Those never pass through `ParameterInfo`, so see the next
  entry.

### The `ec.l10n` parse helpers return `null` on bad input, they never throw

When you do parse by hand, `ec.l10n.parseNumber(input, null)` and `ec.l10n.parseTimestamp(input, null)`
both end in a commons-validator `validate(...)` call and **return `null`** if the input will not parse
(`L10nFacadeImpl.parseTimestamp`, `.parseNumber`). The Java calls they replace threw
`IllegalArgumentException` naming the bad value. A straight swap therefore moves the failure off the
parse line and onto whatever reads the result next, carrying nothing that points back.

- **Symptom:** a `NullPointerException` one or more lines below the parse, or a `null` written to a field
  and carried on quietly. Worst when the old `catch` is deleted and its variable is left behind:
  A Shopify connector change turned `try { Timestamp.valueOf(x) } catch (IllegalArgumentException e)`
  into a null check but kept `ec.logger.error("...", e)`, so the recovery path now dies on
  `MissingPropertyException: No such property: e`. Ten more call sites from that same change call
  `.toInstant()` straight on the result.
- **Fix:** guard the result on the next line, and decide what an unparseable value means. Either log an
  error naming the field and the value and fall back to a default, or raise an error that names them.
  Never let the `null` travel. When you delete a `try`/`catch` to adopt the helper, delete every
  reference to the catch variable with it.
- **Date arithmetic is not parsing.** `ec.user.nowTimestamp` is already a `Timestamp`. Do not round trip
  it through `toLocalDateTime()` and `Timestamp.valueOf(...)` to shift it by days. Use
  `ec.user.nowCalendar`, a `Calendar` already set to the user's time zone
  (`UserFacadeImpl.getNowCalendar`), with `add(Calendar.DAY_OF_YEAR, -n)`; or
  `ec.user.getPeriodRange("30d", -1)` when a midnight-aligned window is wanted.
- **Check:** run the path once with a value the helper cannot read (`"not a date"`, `"1.000,50"`). The
  old code gave a clear exception. Confirm the new code still says which field held the bad value.
- **Audit codes:** `raw-bigdecimal` (warn), `raw-timestamp-valueof` (warn).

### `ObjectUtilities.basicConvert` is not locale aware, and it swallows the failure

`basicConvert(value, javaType)` is the standard's "general type conversion" helper, and it is right for
reshaping a value whose text is already machine-formatted. It is not a parser. Its String branch handles
only `Boolean`, `Integer`, `Long` and `BigDecimal`, and for `BigDecimal` it calls
`new BigDecimal(value.toString())`, the exact call the standard forbids, so `1,000` fails there too.
Everything else falls through to Groovy's `asType`, which has no String to `Timestamp` conversion. On any
failure `basicConvert` logs a warning and **returns the value unchanged**, so a String keeps travelling
where a `BigDecimal` or a `Timestamp` was expected.

- **Symptom:** no exception, one warning in the log, then a `ClassCastException` or a wrong comparison
  far from the conversion. Or the original text written to an entity field.
- **`<set type="...">` is basicConvert.** `template/XmlActions.groovy.ftl` compiles
  `<set field="x" from="y" type="Timestamp"/>` to `basicConvert(y, "Timestamp")`, so that tag cannot
  parse a String into a `Timestamp` either; it leaves the String in place.
- **Fix:** for anything a person or an external system supplied, use `ec.l10n.parseNumber` or
  `ec.l10n.parseTimestamp` and guard the `null`. Keep `basicConvert` for moving between types inside the
  system, where the text is already canonical.
- **Check:** if the value can carry a grouping separator or a local decimal mark, `basicConvert` is the
  wrong call.

## Status & seed data

### `statusId` updates are validated against `StatusFlowTransition`

Changing a status-bearing entity's `statusId` through the entity-auto `update#<Entity>`
service is **not** a plain field write. Moqui validates the change against
`moqui.basic.StatusFlowTransition`; a transition with no matching row fails with
`[400] Status change not allowed from <X> to <Y>`. This is enforced, not advisory.

- **Where the check runs.** `update#` and `store#` run it on a record that already exists. An XML
  or JSON data load with default options runs it too. So a seed or upgrade row that changes a
  status needs the move.
- **Where it does not run.** `create#`, `value.update()`, `value.createOrUpdate()`,
  `<entity-update>` and `<entity-create or-update="true">` write the status with no check. So do a
  CSV load and a `raw` load. Change a status through `update#` or `store#`, directly or through a
  service that calls one.
- **The flow is not checked.** The lookup matches `statusId` and `toStatusId` alone, in every
  `statusFlowId`. A row seeded under one flow allows that move for every record with those
  statuses. A move one order type may make and another may not needs a check in the service.
  The full rules are in `udm-pattern-guide/status.md`.
- **The first status is not checked.** A record with no old `statusId` takes any status.
- **Fix:** when you add a new status transition (a new `complete`/`receive`/etc. action),
  you must **both** (1) seed the `StatusFlowTransition` row and (2) actually load that seed
  into every DB that runs the code. The code change alone is insufficient.
- **Caching:** status-flow lookups are entity-cached, so a direct SQL insert will not take
  effect without a reload/restart. See `moqui-deployment-operations.md` for loading seed.

### New entity columns and new seed rows need an explicit apply step

On a typical dev setup with `entity_add_missing_startup=true` /
`entity_add_missing_runtime=false`:

- **New entity fields:** a **restart** auto-`ALTER`s tables to add the columns (logged by
  `EntityDbMeta` "Added column …"). A **running** server will not pick them up — you get
  `[400] Unknown column … in 'field list'` until you restart.
- **New seed/ext-seed rows** (enums, `StatusFlowTransition`, config records): a restart does
  **not** load data. You must run an explicit `load` (e.g. `load types=ext-seed`, or
  `load location=component://<comp>/data/<File>.xml` for one file) against the target DB,
  then restart. Loads are idempotent upserts.
- Order matters when both apply: stop the server (it holds the txlog lock), load seed, then
  relaunch so new-column ALTERs and new seed rows are both present.

## Components & build

### `src/main/groovy` is COMPILED into the component jar; `script/`, `service/`, `entity/` are not

A component's `src/main/groovy/**` is compiled by Gradle into `lib/<component>-<version>.jar`
(and `build/classes`, which the component's own `test` task puts on the classpath). Everything
under `script/`, `service/`, `entity/`, `screen/`, `template/` is read and interpreted at
runtime.

- **Symptom:** after pulling changes that touch `src/main/groovy`, the runtime keeps using the
  **old** class. It surfaces as a nonsense error such as
  `No signature of static method: com.example.Helper.someMethod` for a method that plainly
  exists in the source — which sends you hunting through test fixtures and data instead of the
  build.
- **Fix:** rebuild after any pull that touches `src/main/groovy`:
  `./gradlew :runtime:component:<name>:jar`. Editing only `script/`/`service/`/`entity/` needs
  no rebuild, which is exactly why the distinction is easy to forget.
- Note the two artifacts are separate: a green **test** run uses `build/classes`, while a real
  server run loads `lib/<component>.jar`. Passing tests do not by themselves prove the jar the
  server will load is current.

## Testing (Spock)

### A selective/differential filter test needs both an included AND an excluded case

A test that only sets up ONE scenario (e.g. one record with the value the filter should
reject) and asserts it was skipped cannot tell "the filter correctly excluded this" apart
from "the filter — or the whole batch — excludes/skips everything, silently." A completely
broken implementation (always-skip, always-fail-silently) can pass a one-sided test just as
easily as a correct one.

- **Fix:** in the same test run, include a second, genuine case that *should* pass the
  filter/guard, and assert both outcomes — the excluded case stayed excluded, and the
  included case was actually processed. This applies to any guard/filter test.
- **Also watch quantity/ordering traps**: a test proving "unit X must never be selected"
  needs the *selection loop's own math* to actually reach unit X under the buggy behavior —
  e.g. if the loop stops once it has satisfied a desired count, and the excluded unit sits
  *after* enough genuinely-eligible units to satisfy that count, the test passes regardless
  of whether the exclusion logic works. Put the excluded unit where the buggy path would
  reach it first (or size the desired count so the loop must consider it).

### In a long-lived, shared Spock spec, grep the WHOLE file for chosen test IDs before finalizing

When cleanup only runs once at the very end of a spec file (`cleanupSpec()`), not after each
individual test (`cleanup()` resets shared fixtures only), every test's fixture rows sit in
the database for the whole run. Picking an id (an order id, a mock response id, etc.) that
happens to collide with a *different, untouched, previously-passing* test later in the file
causes a duplicate-primary-key SQL error — collateral damage to a test that was never
touched, and confusing to debug since the failure looks unrelated to your change.

- **Fix:** before finalizing any new/modified test's ids, grep the entire spec file for
  every declaration of that id pattern, not just the tests near your edit — ids picked in
  isolation across a long editing session are exactly how this collision gets introduced.

### Raw brace/paren character counting is not a syntax check — compile instead

Counting `{`/`}` or `(`/`)` characters across a Groovy file to sanity-check an edit is
unreliable: natural-language comments (`"(the loop marker, must be excluded)"`, a stray
unmatched parenthesis in prose) throw the count off with no bearing on real syntax validity.
A large apparent mismatch can be pure comment noise; a real error can hide inside a count
that happens to balance.

- **Fix:** run the actual compile task for the module (e.g.
  `./gradlew :path:to:module:compileTestGroovy` for a test source set) — it needs no runtime/
  database setup, only the module's classpath, and gives a definitive yes/no on syntax
  validity instead of a noisy character tally.

### Verify a "we already fixed this" comment against the general/shared seed data, not just "a file exists somewhere"

A comment claiming a magic string was already replaced with "a real, pre-existing value"
can be wrong even when a file defining that value genuinely exists in the repo — if that
file is a *client/tenant-specific* seed data file, not the shared/general seed data every
environment loads. A value that "works" in one person's local database (because they happen
to have that tenant's data loaded too) is not portable.

- **Fix:** when verifying an enum/type id is real, confirm it's defined in the *general*
  seed data path the component actually depends on — not just anywhere in the monorepo.
  Cross-check by tracing which data files the specific test/component setup actually loads.

### Live-test verification catches what careful code review alone misses

Several real bugs in a large review pass (a transaction rollback-only cascade, a wrong
assumption baked into a new test's setup, an unseeded/tenant-specific enum) were only caught
by actually running the test suite against a live database — not by re-reading the code,
however carefully, multiple times. Manual/agent code review is necessary but not sufficient
for anything touching transactions, real data constraints, or service call chains; budget
for an actual run before calling a change verified.
