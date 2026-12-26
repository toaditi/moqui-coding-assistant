---
name: moqui-logic
description: Author or edit Moqui business logic (XML actions or Groovy) while preserving existing service and screen contracts, execution-context patterns, and logging style. Use when the user asks to implement or refactor logic in `script/**/*.groovy` files or XML action blocks inside service or screen XML.
---

# Moqui Logic

## Procedure

1. Identify the owning service or screen before editing the logic.
2. Read the calling XML contract and a nearby script in the same component first.
3. Decide where the logic belongs. **XML is the default; Groovy is the exception:**
   - If the logic can be expressed cleanly with built-in action tags (`<entity-find>`, `<service-call>`, `<set>`, `<if>`, `<iterate>`, `<return>`, etc.), write it in XML.
   - Use Groovy only when XML actions are demonstrably the wrong tool: complex branching, non-trivial transformations, regex/string work, or logic that is genuinely easier to read and test in Groovy. "Faster to type" is not a reason.
   - **The 30% rule:** inline Groovy stays under ~30% of the service body. If it would exceed that, first redesign toward XML actions over a view-entity. A real algorithm goes in a class under `src/` that the actions call. Do not add a new file under `script/`, and do not hide a script-sized chunk inside an inline `<script>` block. See House rules C5.
4. Preserve framework-native patterns:
   - use `ec.entity`, `ec.service`, `ec.logger`, and `ec.message`
   - avoid `println`, `System.out.println`, and `printStackTrace`
   - keep logging purposeful and specific
5. Run:
   - `python3 ../../scripts/moqui_quality_audit.py audit --root "<repo-root>" --paths "<script-or-xml-file>"`
6. Verify the narrowest relevant service, screen, or component command available.

## Guardrails

- Do not change script behavior without checking the caller contract.
- Do not reach for Groovy when XML actions can express the logic cleanly. XML first; Groovy only when XML is genuinely the wrong tool.
- Do not let an inline `<script>` block grow past ~30% of the service body. Redesign toward XML actions over a view-entity, or move a real algorithm into a class under `src/` that the actions call. Do not add a new `script/**/*.groovy` file, a new closure in an existing script, or a `type="java"` wrapper class. See House rules C5.
- Do not read a second list from the database and search it inside a loop over the first (`list.find { }` in `iterate`, `collect` or `each`) to patch each row. For a list, read the related fact through a view-entity that joins it (the newest one through a `sub-select` member); for one record, `entity-find` with `limit="1"` and `order-by` date descending. Do not copy this shape from existing code. See House rules C5.
- Do not write comments, boolean flag variables, alias variables, `in-map="true"`, or a `transaction` attribute, and do not edit the maps and lists passed in. Log messages follow `[Entity] [Context] - [Action]`. See House rules C1 to C12.
- The condition and actions of a `post-service` hook run before the commit, so an error in them can undo the hooked step. See House rules C20 for work that must start after the save.
- Do not introduce Groovy utilities or helpers when the component already has a clearer local pattern.
- Do not use broad refactors when the task only needs a local behavior correction.
- Do not pass a non-boolean-returning closure to `EntityList.findAll`/`find`/`filter` — those methods cast the result straight to `boolean` (no Groovy truthiness), so `findAll{ it.someId }` throws `ClassCastException` at runtime on non-empty lists. Always return a real boolean: `find{ it.someId != null }`. See Framework pitfalls.
- Nest `<else>` INSIDE the `<if>` it belongs to, before that `</if>` — `<else>` binds to its parent element, so writing it after an inner `</if>` silently attaches it to the OUTER `<if>` and runs the branch under the opposite condition. XML stays valid; only behavior reveals it. See Framework pitfalls.
- Before parsing a value in the body, check how it arrives. If it arrives as a service parameter, declare that parameter's real `type` and use the value directly — the framework already parses it through `ec.l10n` and fails the service with a validation error naming the bad value. Hand parsing is for values read from an entity field, a `SystemProperty`, a `ServiceJobParameter` or a JSON payload. See Framework pitfalls.
- Do not call `new BigDecimal(...)`, `Timestamp.valueOf(...)`, or `ObjectUtilities.basicConvert` on text a person or an external system supplied — none of the three is locale aware, and `1,000` or `2026-09-01 00:00` fails in all of them. Use `ec.l10n.parseNumber(x, null)` or `ec.l10n.parseTimestamp(x, null)`, then guard the result, because both return `null` on bad input instead of throwing. See Framework pitfalls.
- Do not shift a timestamp by days through `toLocalDateTime()` and `Timestamp.valueOf(...)`. Use `ec.user.nowCalendar` with `add(Calendar.DAY_OF_YEAR, -n)`, or `ec.user.getPeriodRange("30d", -1)` for a midnight-aligned window. See Framework pitfalls.
- Do not write error handling after a `<service-call>` that lacks `ignore-error="true"` — the generator emits an implicit `if (ec.message.hasError()) return`, so that code is dead and the whole script aborts. See Framework pitfalls.

## References

- Philosophy: `../../assets/moqui-authoring-philosophy.md`
- Change sequence: `../../assets/moqui-change-sequence.md`
- Checklist: `../../assets/moqui-quality-checklist.md`
- Framework pitfalls: `../../assets/moqui-framework-pitfalls.md`
- House rules: `../../assets/moqui-house-rules.md`
