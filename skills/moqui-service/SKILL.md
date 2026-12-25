---
name: moqui-service
description: Author or edit Moqui service definitions while preserving local namespace, contract, authentication, and implementation patterns. Use when the user asks to add, change, or refactor a Moqui service in `service/*.xml`, or when a service contract or exposure setting must change.
---

# Moqui Service

## Procedure

1. Find the target component and the closest existing service file in the same namespace.
2. Read the neighboring service definitions before editing.
3. Decide the implementation in this order of preference: `entity-auto` if it fits, then XML actions, then a dedicated Groovy script. Choose Groovy only when XML actions are demonstrably the wrong tool — not for convenience. Read `../../assets/moqui-service-engine.md` first — entity-auto and the calling API do more than most authors assume.
4. Decide the execution mode before implementing: sync, async, or scheduled `ServiceJob`. For scheduled or recurring work, define a `ServiceJob` record — do not build custom scheduling.
5. Preserve local naming and folder patterns:
   - keep the current namespace shape when adding to an existing file set
   - use explicit `verb` and `noun` or a deliberate full `name`
   - avoid `process` in service names
6. Review contract and exposure fields explicitly:
   - `<description>`
   - `authenticate`
   - `allow-remote`
   - transaction settings
   - `semaphore` for scheduled or long-running services
   - parameter validations and `allow-html` on String parameters
   - script `location` when used
7. Run:
   - `python3 ../../scripts/moqui_quality_audit.py audit --root "<repo-root>" --paths "<service-file>"`
8. Run the narrowest service or component verification available and report gaps.

## Guardrails

- Do not widen `allow-remote` or anonymous access silently.
- A hook with no user is not a reason for `authenticate="anonymous-all"`. Run the service as the user who made the change, for example with `registerOnCommit()`. A service meant for callers without a login, or one that a `ServiceJob` starts, is a different case. See House rules C19.
- Do not introduce a new service namespace if the component already has an established location for that concern.
- Do not reach for Groovy when XML actions can express the logic cleanly. Prefer XML; use Groovy only when it is demonstrably the right tool.
- Do not let an inline `<script>` block exceed ~30% of the service body. If it would, redesign toward XML actions over a view-entity, or move a real algorithm into a class under `src/` that the actions call. Do not add a new file under `script/`. See House rules C5.
- Name the service with a verb the codebase already uses and a noun for its one responsibility (the data it returns or the record it changes, never the screen or process that calls it), declare parameters one by one, pass named parameters on every `<service-call>`, and write no `transaction` attribute without the sponsor's approval. A new job ships paused, and a change with upgrade data adds `UpgradeSteps.md`. See House rules C6, C8, C9, C11, F3, F4.
- Do not add a service that drives an entity's `statusId` to a new value without also seeding the matching `moqui.basic.StatusFlowTransition` row and loading it into every target DB — the entity-auto `update#<Entity>` validates the transition and otherwise fails at runtime with `[400] Status change not allowed`. See Framework pitfalls.
- Do not hand-roll concurrency locks (lock tables, "isRunning" flags); the `semaphore` attribute on the service definition covers single-instance execution.
- Declare a parameter's real `type` (`Timestamp`, `Date`, `BigDecimal`, `Integer`, ...), with `format` when the caller sends a non-default layout, rather than taking a `String` and parsing it in the service body — `ParameterInfo.convertType` routes a typed String parameter through `ec.l10n.parseTimestamp`/`parseDate`/`parseTime`/`parseNumber` and adds a validation error naming the value, the type and the format when the parse fails. See Framework pitfalls.
- Do not hand-write input validation the parameter validation sub-elements cover (`matches`, `number-range`, `text-length`, `text-email`, ...); declared validations also generate client-side form validation free.
- Job monitoring reads `ServiceJobRun` (one record per execution: `startTime`, `endTime`, `hasError`, `errors`), never `ServiceJobRunLock` (scheduler lock). See Framework pitfalls and the service engine reference.
- A failed sub-call marks the whole transaction rollback-only even after `ec.message.hasError()`+`clearErrors()` — that does not undo the JTA mark. If a sub-call's failure must not affect the caller's transaction, isolate it with `transaction="force-new"` (service definition) or `.requireNewTransaction(true)` (`ServiceCallSync` builder). See Framework pitfalls.
- `component://` resolves by the `name` attribute in that component's `component.xml`, not the directory name — check the registered name before assuming a path. See Framework pitfalls.
- Set `ignore-error="true"` when the caller must handle a failed `<service-call>` itself — without it the generated implicit `return` makes any following recovery dead code. Key the recovery off the result (an explicit out-parameter), not `ec.message.hasError()`, which `ignore-error` has already cleared. Pair it with `transaction="force-new"` or the caller's transaction stays rollback-only. See Framework pitfalls.
- Set `out-map-add-to-existing="false"` on any `<service-call>` whose out-map is reused inside `<iterate>`/`<while>` — it defaults to merging, and a null out-parameter is omitted from the result, so the previous iteration's value silently persists. See Framework pitfalls.

## References

- Philosophy: `../../assets/moqui-authoring-philosophy.md`
- Change sequence: `../../assets/moqui-change-sequence.md`
- Checklist: `../../assets/moqui-quality-checklist.md`
- Framework pitfalls: `../../assets/moqui-framework-pitfalls.md`
- Service engine reference: `../../assets/moqui-service-engine.md`
