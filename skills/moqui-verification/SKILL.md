---
name: moqui-verification
description: Verify Moqui changes by running the bundled audit (XML contract checks, naming and logging violations, public-exposure risk, missing descriptions), then the narrowest compile or test command available, and finally reporting findings plus residual risk. Use after implementing Moqui changes, when reviewing a diff, before merge-readiness, or when XML parse errors or contract drift are suspected.
---

# Moqui Verification

The single verification entry point. Combines what was previously split across quality review, XML contract checks, and a verification loop. Always run audit first, then narrow runtime checks, then report.

## Output contract

- Report findings first, ordered by severity.
- Include exact file references and concrete risk statements.
- If there are no findings, say so explicitly and list residual risks or verification gaps.
- Call out widened access (public, anonymous, remote) separately from general hygiene findings.

## Procedure

1. Identify the smallest review scope that matches the request.
   - Prefer changed files from `git diff`.
   - If scope is unclear, start with the affected component, not the whole repo.
2. Run the audit:
   - `python3 ../../scripts/moqui_quality_audit.py audit --root "<repo-root>"`
   - Add `--paths "<file-or-dir>" ...` to narrow.
   - `service-job-not-anonymous` (a service invoked by a scheduled `ServiceJob` that still relies on `authenticate="true"`, explicit or default) is a cross-file check: it only fires when both the service definition and the `ServiceJobData` entry are inside the scanned scope. A `--paths` narrowed to only the changed service file can miss it — run without `--paths`, or include the relevant `data/*.xml`, when a change touches a scheduled service.
3. Inspect the XML or scripts manually for the contract details that matter to the change:
   - services: verb, noun, `allow-remote`, `authenticate`, descriptions, script locations
   - entities: package, `entity-name`, descriptions, table mappings
   - screens: transition names, form names, referenced service calls
   - scripts: framework-native patterns (`ec.entity`, `ec.service`, `ec.logger`, `ec.message`)
4. Cross-check findings against `../../assets/moqui-quality-checklist.md` and placement against `../../assets/moqui-layout.md`.
5. Run the narrowest runtime verification command available:
   - component compile for XML or script wiring changes
   - targeted tests for service or logic changes — but first confirm the test actually runs:
     a component with no `build.gradle`, or a spec absent from the suite's `@SelectClasses`,
     leaves `gradle test` green having run nothing (`../../assets/moqui-integration-testing.md`)
   - a local server start and one call of each new or changed service, view and query, except a call that writes to an external system: a parse or a class compile does not compile the Groovy inside service XML (house rule T4 in `../../assets/moqui-house-rules.md`)
   - broader checks only if no narrower coverage exists
6. Record what ran, what passed, what was skipped, and what remains unverified.

## Guardrails

- Do not treat XML parse errors or duplicate full service/entity names as style nits.
- Do not ignore public remote services without explicit justification.
- Do not claim full repo verification from a component-scoped check.
- Do not skip the audit just because compile or tests pass.
- If no safe verification command is available, say so directly. Do not over-claim confidence.
- Confirm suspicious findings against the source before reporting them.
- For Spock/test-suite reviews: use `gradlew compileTestGroovy` (or equivalent) to check syntax, not manual brace/paren counting — comments skew manual counts. See Framework pitfalls.
- Before finalizing new test IDs (order IDs, seed IDs, etc.), grep the *whole* test file for the chosen values — collisions with untouched, pre-existing tests later in the file are easy to miss. See Framework pitfalls.
- A live/runtime test run catches real bugs (transaction isolation, column-length limits) that static code review misses — prefer running tests over reviewing them when a runtime is available. See Framework pitfalls.
- Before "fixing" behavior that looks buggy, check the component's `docs/` for a dated design/requirements doc that may have explicitly approved it. If so, treat the change as a design revision, not a bug fix — update the doc alongside the code, and sweep *all* its sections (not just the touched bullet) for now-contradictory leftovers left by a partial edit.
- After adding a test alongside a bug fix, temporarily revert just the fix (keep the test), confirm the test now fails, then restore the fix — proves the test is a genuine regression guard, not vacuously passing.
- For non-trivial fixes, run one systematic/root-cause-verification agent and one adversarial/bug-hunting agent, both before implementing and again after opening the PR (reviewing the actual `gh pr diff`/bot comments, not just local files) — each pass tends to surface genuinely new findings.

## References

- Checklist: `../../assets/moqui-quality-checklist.md`
- Layout guide: `../../assets/moqui-layout.md`
- Integration testing (why a green suite may have run nothing; authenticating in a spec): `../../assets/moqui-integration-testing.md`
