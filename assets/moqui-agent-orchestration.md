# Agent orchestration — manager + worker pool over GitHub Issues

*(Why this design exists: `../docs/the-supervision-bottleneck.md`.)*

Project-agnostic coordination model for autonomous build work by AI agents.
**GitHub Issues ARE the runtime** — no in-memory orchestrator, no bespoke queue.
Everything the system needs is either a native GitHub construct or, where none
exists, the smallest possible label.

Instantiate per project by declaring these values (in the project's own
`PROJECT.md` or CLAUDE.md):

| Config | Meaning |
|---|---|
| `«issue repo»` | where the pool's issues live |
| `«org»` | the GitHub org (or user) the watcher polls |
| `«owner»` | the pool owner: the one GitHub login whose assigned issues the pool executes (a machine user, or a designated member) |
| `«feature branch»` | the integration branch agent PRs merge into — never main/release |
| `«pool instance»` | the pool's own test instance: a folder, a database and a port that only the pool uses. QA gates run suites and live checks there |
| `«standing rulings»` | the human's rulings for routine pool work, recorded once at setup and added to later |

**Two distinct identities — do not conflate them:**
- **Reporter/author** — whoever's session files the issue: whichever GitHub
  account is authenticated locally on that person's machine. Any team member
  can operate a Manager session, filing issues as themselves.
- **`«owner»`** — the pool owner. A per-team constant, not derived from who
  reports.

**Assignment is the explicit routing decision, made per issue, by whoever files it:**
- Assigned to `«owner»` → the pool picks it up and executes it.
- Assigned to anyone else (including the reporter) → a human-owned issue; the
  watcher ignores it. This is an ordinary path — not every issue needs the pool.

## State model

**Native GitHub constructs carry these facts — never duplicate them in a label:**

| Fact | Native home |
|---|---|
| First-touch role for an issue | the issue's **type** (Requirements / Design / Build / Defect / Verify) |
| Queue order among ready issues | the native **Priority** field |
| How much judgment the work needs | the native **Effort** field — this, not type alone, decides the model tier |
| A genuine deadline (rare) | the native **Target date** field |
| Dependencies | native issue-to-issue **blocked-by** relationships |
| PR open / reviewed / merged | the **linked PR**'s actual state and its review comments |
| Human viewing surface | a **GitHub Project** — a view over the above; defines no fields of its own |

**Stored as labels — only what GitHub cannot yet derive:**

| Label | Meaning |
|---|---|
| `status:ready` | claimable now |
| `status:claimed` + `worker:<id>` | in progress; the claim mutex |
| `status:blocked` | on hold |

That is the entire stored state. (GitHub's issue-search API does not yet filter
by native field *value*, only by label — the sole reason lifecycle stays
label-based; see Roadmap.)

## Issue-type → role routing

| Native issue type | First-touch role (this plugin's agents) | Produces |
|---|---|---|
| Requirements | business analyst | gap/overlap analysis → a Design issue |
| Design | `moqui-architect` | an approved design → Build issue(s) |
| Build | builder | a PR → architect gate → merge → QA gate |
| Defect | builder | same as Build; originates from an RCA or a QA REFUTE |
| Verify | QA technician | ad-hoc verification/audit not tied to a specific merge |

One exception: a ready issue whose newest gate comment is
`QA GATE: REFUTED (manual)` goes to the business analyst, whatever its type
(see "Agent User Manual on the board").

No type set (custom issue types are an org-wide GitHub setting; until they
exist, GitHub's default `Task` type stands in) → treat as Build. Genuine bugs
found by a gate use the `Defect` type.

## Requirements definition-of-ready — the gate before Build (STANDING)

A **feature** enters the board through **Requirements**, never straight into
Build. Before filing any Build issue for a feature, the manager confirms the
business analyst has delivered — and the Expert User has signed — three things:

1. a business process story covering **every actor**, including the **internal
   operator class** (operations / account manager, administrator, support), not
   just the customer-and-capture happy path;
2. a **verified gap/overlap** (build scope = gaps only);
3. an **open-question list with no blocking opens**.

Missing any → the manager files a **Requirements** issue (→ business analyst),
not Build issues. "No type set → Build" (above) is a convenience for a lone
mechanical task, **not a bypass for a feature.** The gate is enforced at the
checkpoint — the manager reads the BA output — not left to a role remembering:
**enforcement, not discipline.** Its runtime companion is the **requirements
STOP tripwire** (Guardrails).

## Roles (separated on purpose — the tester is not the fixer)

- **MANAGER** — the main session, the human's conversational counterpart.
  Files + curates every issue (type, Priority when genuinely urgent, native
  blocked-by, assigned to `«owner»`, and on Build or Defect issues the Agent
  User Manual page or note), verifies outcomes. Never codes, never
  dispatches workers while the pool is on.
- **BUSINESS ANALYST / ARCHITECT / BUILDER / QA** — the role bench. Each claims
  one issue, works in its own git worktree/branch, and hands off through the
  issue/PR. Builders never test/certify; the architect never merges; QA never
  fixes.

## Lifecycle

```
manager files (type, blocked-by, Priority, assign «owner», manual page or note) → status:ready
   ──claim (+worker)──► status:claimed ──PR w/ "Closes #N"──► [PR open, derived]
   ──architect review──► [PR approved, derived] ──merge (merge-lock)──► [PR merged, derived]
        ↘ CHANGES-REQUESTED → builder fixes the SAME PR branch, pushes, posts FINDINGS RESPONSE
   [PR merged, issue still open] ──QA merge gate (suite run + non-hollow checks + manual check)──► verdict
        VERIFIED → issue CLOSED (native)      REFUTED → status:ready (+ RCA) for a fix cycle
        REFUTED (manual) → status:ready → business analyst fixes the page or the note
   issue body edited after a REFUTED ──► QA merge gate runs again
        REFUTED again: PR open → claim kept, that PR's merge re-gates; no PR open → status:ready
   closing an issue → its native blocked-by dependents become claimable
   stale claim (no PR within the TTL) → reverted to status:ready
```

## Claim protocol (GitHub Issues has no atomic compare-and-set on labels)

1. List `assignee:«owner» label:status:ready`, excluding `status:blocked`,
   within the WIP limit; order by Priority, then oldest.
2. Add `status:claimed` + `worker:<id>`, remove `status:ready`.
3. Re-read: if two `worker:*` labels appear, lowest worker-id wins; the loser
   reverts and retries.
4. Stale reclaim: `status:claimed` with no PR within the TTL reverts to
   `status:ready`.

*Zero-race upgrade, if ever needed:* an atomic lock file via the GitHub
Contents API with an expected blob SHA — a true compare-and-set; one writer
wins, the rest get 409.

## Coordination rules

- **WIP limit** ≤ 3 issues claimed/in-review at once — the top lever on cost
  and conflicts.
- **Dependencies** — native blocked-by; a worker skips an issue whose blockers
  aren't closed.
- **Serialized merge** — one builder merges at a time (merge-lock); rebase and
  resolve first.

## Server start before the PR (house rule T4)

When a change touches anything the server loads, the builder starts it on a
local server before it opens the PR, calls each new or changed service, view and
query once except a call that writes to an external system, and lists the calls
and answers in the PR body.

- **Whose server:** an instance of the builder's own, made the way setup made
  `«pool instance»`: its own folder, database and port. Not `«pool instance»`,
  because a gate may stop or reload it at any time.
- **The brief asks for it.** Whoever writes a builder's brief (the watcher, or
  the manager under direct dispatch) asks for this run and names the instance or
  how to make one. The brief never says "no server". It may keep the builder off
  a named instance and off external systems. "The QA gate runs the live check"
  does not replace this run.
- **A PR that was not started** says so in the first line of its body:
  `Not started on a server: <reason>`. The architect blocks on that line, or on a
  body with no list of calls. The QA gate makes the calls itself.
- A PR that changes nothing the server loads needs neither, and nor does one that
  changes only a knowledge page and its topic row.
- **Two reviews in a row that block on the same finding** stop the cycle, a
  missing server start included. The watcher spawns nothing for that PR and
  reports it. The manager settles the finding, or gives the builder an instance,
  in a PR comment that starts `MANAGER RULING:`, and the watcher goes on.

## Architect PR review (pre-merge gate)

Every PR is reviewed by the architect (this plugin's `moqui-architect` agent)
before merge:

- Scope: conformance to the approved design; native-first / reads-true (no
  reinvented facilities, no dead code, docs match behavior); the change stays
  within the issue's scope; citations anchor in framework/suite/project-other
  code, never only the diff under review. Not behavior testing — that is the
  QA gate's job.
- Server start: a PR that needs a server start (above) and was not started is a
  blocking finding (house rule T4). The fix is the builder's run, on the same
  PR. When that run needs no code change, there is no push: the builder adds the
  calls to the PR body and posts its `FINDINGS RESPONSE:`, and that comment asks
  for the re-review.
- Verdict: a structured PR comment (`ARCHITECT REVIEW: APPROVED` /
  `CHANGES-REQUESTED` + a findings table). The merge proceeds only once the
  newest such comment postdates the PR's last push and its last
  `FINDINGS RESPONSE:`.
- A re-review after a fix verdicts every prior finding explicitly
  (RESOLVED / UNRESOLVED against the builder's FINDINGS RESPONSE ledger)
  before approving.
- The architect is read-only: it never merges, never pushes fixes.

Why a comment convention instead of GitHub's native PR approval: when all
agents share one GitHub login, GitHub forbids self-approval. With a second
account in the pool, switch to native reviews (see Roadmap).

## QA merge gate (post-merge, pre-verify)

On a merged PR, the QA technician is the one role allowed to run the project's
exclusive test suite — one claim in flight at a time gives a shared DB/runtime
the exclusivity it needs. It first confirms an `ARCHITECT REVIEW: APPROVED`
comment predates the merge (a process-violation verdict if not, independent of
test results), then updates to the merged tip, runs the suite, and applies
non-hollow checks: **counts must match expectations exactly — a green-but-
shrunk suite is REFUTED, not VERIFIED.** When the PR was not started on a
server, the gate makes the builder's calls itself, except a call that writes to
an external system, and never says VERIFIED from
reading the code alone. Then it checks the Agent User Manual
(the QA technician's duty 8): the issue names its page in the component's
`knowledge/` folder and that page says what the merged code does, or the issue
carries the note `Agent User Manual: no claim altered`. Either one is enough,
but both are checked: a named page that is missing, false or in the wrong
place is REFUTED even when the note is there, and the note is false when the
merged change alters any manual claim. A false note, a new page without its
knowledge topic row, or an issue with neither is REFUTED too, even on a green
suite. Verdict: `QA GATE: VERIFIED` (close
the issue) or `QA GATE: REFUTED` (RCA comment, back to `status:ready` for a
fix cycle; a re-run after an issue edit follows rule 3 of the next section). When the only findings are about the manual, the verdict is
`QA GATE: REFUTED (manual)` (next section).

## Agent User Manual on the board (sponsor ruling, 2026-12-06)

Three rules carry the gate's manual check through the board:

1. **The manager states the manual on every Build or Defect issue it files.**
   The issue names the Agent User Manual page the change will touch, under the
   component's `knowledge/` folder, or carries the note
   `Agent User Manual: no claim altered`.
2. **A manual REFUTED goes to the business analyst, not a builder.** When the
   suite and the code pass and the only findings are about the manual (a named
   page that is missing, false or in the wrong place, a false note, a new page
   without its topic row, or neither a page nor the note), the gate's first
   line is
   `QA GATE: REFUTED (manual)` and the issue goes back to `status:ready` (a
   re-run after an issue edit follows rule 3 instead). The
   watcher routes it to the business analyst, whatever its type. For a page
   finding or a false note, the analyst fixes the page, or adds a missing topic
   row, through a pull request that closes the issue (a new page carries its
   `moqui.ai.AiKnowledgeTopic` row in that same pull request, identical in seed
   data and upgrade data: sponsor ruling, 2026-12-06), names the page on the
   issue and removes a false note. When the change alters no manual claim and
   the issue has neither, the analyst edits it to name the page or add the
   note. When the
   code or the suite also fails, the first line is plain `QA GATE: REFUTED`
   and a builder fix cycle runs first; the next gate checks the manual again.
3. **The gate runs again when the issue is edited after a REFUTED.** A merge
   normally gets one gate. When the issue body was edited after its newest
   `QA GATE: REFUTED` comment (the issue's `lastEditedAt` in the GitHub GraphQL
   API), the watcher dispatches the gate once more, at once: whether the issue
   is ready or claimed, and even while a pull request for it is open or a
   builder holds it (sponsor ruling, 2026-12-06: no wait). A failing re-run is
   expected; it stays visible on the issue until the fix merges. A page fixed
   through a pull request also gets its gate from that new merge, as usual.
   **What a failing re-run does to the claim** (sponsor ruling, 2026-12-06): if
   a pull request for the issue is still open, the claim stays with that pull
   request's author, and that pull request's merge runs the gate again. If no
   pull request for the issue is open, the re-run releases the claim (removes
   `status:claimed` and `worker:*`) and the issue goes back to `status:ready`.

## Guardrails

- Serialized mutation (merge-lock); one runtime for suite runs; fan-out is
  non-mutating.
- **Hard stops (never without explicit human ok):** merging `«feature branch»`
  into main/release; deploying; writing to any external system; touching
  another session's instance (its folder, database, port or server);
  destructive operations outside `«pool instance»`. Wiping, reloading or
  switching the pool instance itself is routine pool work. Git data that the
  pool's worktrees share with other checkouts (objects, remote-tracking refs)
  is not another session's instance: a `git fetch` is routine. A PR based on `main`/`master`/`release-*` is refused at three
  independent layers: a builder won't open one without asking, the architect
  auto-`CHANGES-REQUESTS` it, and the merge-step builder verifies the base
  before merging.
- **Asking the human.** Routine pool work never waits on the human: suites,
  live checks, restarts, data loads and branch switches on `«pool instance»`,
  and anything `«standing rulings»` covers. A ruling the manager session
  passes on, with the human's exact words quoted, is the human's answer for
  routine pool work. The manager records it in `«standing rulings»`, and no
  session asks it again.
  Only a hard stop needs the human's own answer, given to the session that
  asks. When the pool must ask, it asks once: one message that covers every
  waiting issue, and no new message while that question is open. The rest of
  the board keeps moving.
- **Honesty:** any role's "done" is a lead, not proof — the next gate down
  confirms before advancing.
- **Requirements STOP tripwire:** a new requirement surfacing *mid-build* — a
  builder or QA hitting an unspecified case — is a **named event with a fixed
  response**, not a judgment call: the manager halts new Build claims on that
  feature and files a **Requirements** issue for a fresh BA pass + gap/overlap;
  it is **never** patched ad-hoc into the current PR. Requirements surfacing
  during build is the HEMP signal the front-half was inadequate (the entry gate
  above was skipped or incomplete) — the business analyst raises it (its "churn
  signal"), the manager acts on it here. The fixed response is what makes the
  halt actually happen.

## Execution model

**Pool (the standard):** work passes agent-to-agent through GitHub Issues; the
manager files and verifies but does not call workers. A persistent **watcher
session** polls and spawns role workers:

- **Scope:** every repo in `«org»`, one search:
  `gh search issues --owner=«org» --assignee=«owner» --state=open --label=status:ready`.
  `status:ready` + assigned to `«owner»` is the universal go signal.
- **Routing:** native issue type → role (table above). No type → builder.
  A ready issue whose newest gate comment is `QA GATE: REFUTED (manual)` →
  business analyst; an issue edited after its newest REFUTED → the gate again
  ("Agent User Manual on the board").
- **Model tier:** derived per issue from (role, issue type, native Effort).
  Principle: pay for judgment (architect review, QA verification, ambiguous
  requirements), economize on retrieval and mechanical edits. Effort is the
  manager's one lever for an exception — set the native field; never invent a
  body-line convention.
- **Watcher mechanics:** one persistent session on a cheap model, polling
  every ~4–5 minutes. It re-reads its own prompt file every poll (protocol
  changes must reach a live watcher). Does no issue work itself; spawns a
  worker on the derived model, enforces the WIP limit, resumes watching.
- **The manager under the pool:** files and curates, verifies QA gate
  outcomes, handles escalations. Does not dispatch workers or work issues
  while the pool runs.

**Direct dispatch (fallback):** the manager dispatches role agents directly.
Use when the pool isn't running, for ad-hoc interactive work, or for
non-mutating research/verification fan-outs that never touch an issue.

## Roadmap

1. The day a second human account joins the pool: architect verdicts move to
   native PR reviews, and branch protection (require one approval, no
   self-merge) becomes enforceable.
2. The day GitHub's search API filters by native issue-field value:
   `status:ready`/`claimed`/`blocked` collapse into a native single-select
   Status field, and stored state drops to just the claim tag.
