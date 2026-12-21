---
name: moqui-agent-team
description: Set up and operate the agent-team orchestration — a manager + worker pool coordinated over GitHub Issues with label state, an architect PR gate, and a QA merge gate. Use when the user asks to enable team mode, set up the agent board, start the watcher, or check why the pool is not picking up an issue.
---

# Moqui Agent Team

Sets up the coordination model described in
`../../assets/moqui-agent-orchestration.md` (read it first — it is the
normative document; this skill only automates its setup).

Background reading (why this exists, and the evidence):
`../../docs/the-supervision-bottleneck.md` (the story),
`../../docs/agent-team-position.md` (the position),
`../../docs/prior-art-agent-teams.md` (verified sources).

## Quick start

```bash
# the three lifecycle labels (idempotent — safe to re-run)
gh label create "status:ready"   --repo "<issue-repo>" --color 0E8A16 --description "claimable by the agent pool" --force
gh label create "status:claimed" --repo "<issue-repo>" --color FBCA04 --description "in progress; paired with worker:<id>" --force
gh label create "status:blocked" --repo "<issue-repo>" --color D93F0B --description "on hold" --force
```

## Procedure

1. **Collect the four config values** (ask the user; write them into the
   project's `PROJECT.md` or CLAUDE.md so every future session sees them; steps
   2 and 3 add two more entries there):
   - `«issue repo»` — where the pool's issues live
   - `«org»` — the GitHub org (or user) the watcher polls
   - `«owner»` — the pool owner login; issues assigned to it are the pool's
     work queue
   - `«feature branch»` — the integration branch agent PRs merge into
     (never main/release)
2. **Give the pool its own test instance.** QA gates stop the server on their
   port, move their folder to the merged tip and write test data. So the pool
   gets a folder, a database and a port that only the pool uses. Never a
   folder, database or port that another session uses: two servers from one
   folder share their files (house rule T3), and a gate would stop or rewrite
   the other session's server and data. Propose the values yourself, for
   example `<project folder>-pool`, `<database>_pool` and the next free port,
   and record them as `«pool instance»`. The user may change them; do not
   wait on them. Then create it: a git worktree of each repository the
   project checks out, detached at the tip of `«feature branch»` (git will
   not check out one branch in two worktrees), the database, the runtime
   configuration that points the server at that database and port, and the
   project's data load. Check it starts on its port.
3. **Record the standing rulings** as `«standing rulings»` in the same file,
   once. At least: "QA gates run live checks on the pool instance, and may
   stop, restart, reload and switch it as often as they need." Add any ruling
   the user gives for routine pool work. The watcher reads them every poll
   and never asks them again.
4. **Create the three labels** in `«issue repo»` (Quick start above).
5. **Check issue types.** The routing uses native issue types
   (Requirements / Design / Build / Defect / Verify). These are an
   organization-wide GitHub setting. If they don't exist, tell the user how to
   add them (org Settings → Planning → Issue types) — and note the fallback:
   no type = treated as Build.
6. **Verify access.** Confirm `gh auth status` works, the authenticated
   account can label issues in `«issue repo»`, and `«owner»` exists.
7. **Dry-run the watcher search** and show the user the result:
   `gh search issues --owner="«org»" --assignee="«owner»" --state=open --label=status:ready`
   An empty list is a correct result on a fresh board.
8. **Start the watcher** when the user says go: a persistent session on a
   cheap model running the full operating prompt at
   `../../assets/moqui-pool-watcher-prompt.md` — it polls every ~4–5 minutes,
   routes each hit by issue type to the matching agent of this plugin,
   handles the PR-state sub-cases (review / fix-cycle / merge-step / QA
   gate), enforces the WIP limit (≤ 3 claimed at once), and does no issue
   work itself.
9. **File the first issue** with the user: title, type, assign to `«owner»`,
   add `status:ready`. A Build or Defect issue also names its Agent User
   Manual page, or carries the note `Agent User Manual: no claim altered`. Watch the pool claim it.

## Operating checks (when "the pool is stuck")

- Issue not picked up → is it assigned to `«owner»`? Does it have
  `status:ready`? Is it `status:blocked` or blocked-by an open issue?
- Claimed but no PR → past the claim TTL, revert to `status:ready`
  (remove `status:claimed` + `worker:*`).
- Two `worker:*` labels on one issue → the claim race: lowest worker id wins;
  revert the other.
- Merged but not closed → the QA merge gate has not run or REFUTED; read the
  issue's `QA GATE:` comment. The gate refutes a failing or shrunk suite, and
  also an Agent User Manual page the issue names that is missing or does not
  match the merged code, a false `Agent User Manual: no claim altered` note, a
  new page without its knowledge topic row, or an issue with neither a named
  page nor the note (either one is enough). `QA GATE: REFUTED (manual)` goes to
  the business analyst, and the gate runs again at once when the issue is
  edited. A re-run that refutes keeps the claim while a pull request for the
  issue is open, and releases it to `status:ready` when none is (orchestration
  asset, "Agent User Manual on the board").

Full health criteria, check commands, the real-incident failure-mode table,
and the branch-protection trade-off:
`../../assets/moqui-pipeline-health-runbook.md`.

## Guardrails

- The plugin hook `scripts/model_routing_guard.py` enforces model routing (watcher rule 4) on every team agent call, the watcher's and the manager's alike. Each review and each QA gate is a fresh worker; the hook blocks resuming a worker for another issue or PR. When the message names no full ref, a short `#123` is read as an issue or PR in the repo the worker was started for. It blocks the resume only when GitHub confirms that number is an issue or PR there that is not the worker's own and does not close the worker's issue. A number GitHub does not find, or a lookup that fails, never blocks it.
- Never merge `«feature branch»` into main/release, deploy, write to any
  external system, touch another session's instance, or run a destructive
  operation outside `«pool instance»` without an explicit human ok. These are
  the hard stops.
- Routine pool work never waits on the human: suites, live checks, restarts,
  data loads and branch switches on `«pool instance»`, and anything a standing ruling covers. Ask only
  for a hard stop, in one message for all waiting issues, and not again while
  it is open (orchestration
  asset, "Asking the human").
- One status label per issue at any time; the label IS the state.
- Do not invent extra labels for facts GitHub already stores natively (type,
  priority, dependencies, PR state) — see the asset's state model.
- The watcher spawns workers; it never works an issue itself. The manager
  files and verifies; it never codes while the pool runs.

## References

- Orchestration model (normative): `../../assets/moqui-agent-orchestration.md`
- Watcher operating prompt: `../../assets/moqui-pool-watcher-prompt.md`
- Pipeline health runbook: `../../assets/moqui-pipeline-health-runbook.md`
- Architect PR gate: `../../agents/moqui-architect.md`
