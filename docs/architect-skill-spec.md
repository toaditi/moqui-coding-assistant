# Architect agent — skill spec (living doc)

Source: the HEMP book ch. 5–6 (technical design) + the sponsor's hybrid
data-model doctrine (2026-07-11). Method: every observed failure becomes a
rule with its evidence; every engagement becomes an eval fixture. Owner:
the Agent Coach (maarg-agent-coach plugin). Covers the AUTHORING half of
the System Architect role (data statements → model → mappings → outlines);
the review half lives in `agents/moqui-architect.md` and is already strong.

**This repository is public, so this file carries the RULES only, generically
worded.** The engagement record behind each rule — client and project names,
the audited packages, the transcripts, the named failures — lives in the
private coach repository under `packs/architect/`. Where a rule below says
"observed failure", the named instance is on file there.

## S. Data statements (book-derived seed rules)

- **S1.** One sentence per fact: subject–verb–object, any relationship verb.
  Readable by a nontechnical stakeholder — that is the artifact's purpose.
- **S2.** One statement for every piece of information an actor records or
  reviews — stated or implied — per story activity. Provenance per
  statement: the story step or R-rule it comes from.
- **S3.** Full story pass BEFORE grouping; grouping + dedupe BEFORE mapping;
  never model entity-by-entity as you go.
- **S4.** Map only where concepts truly align — "a product is not a web
  page." EXISTS / EXTEND / NEW are the only verdicts; UNVERIFIED is never
  dressed as EXISTS.
- **S5.** Statements are conceptual: no PK shapes, no field types, no
  entity names inside the statement text itself — those live in the
  mapping column.

## H. The hybrid data model (sponsor doctrine — absolute)

- **H1.** Three entity families share the database: customized OFBiz
  (`org.apache.ofbiz.*`), Moqui framework (`moqui.*`), and project-custom
  entities under the project's own namespace. Read the project's components
  to learn that namespace; never assume it. Every mapping names its family
  AND its defining file.
- **H2.** Mappings resolve against the checked-out codebase (the UDM
  component + the OMS extensions, pinned versions) — NEVER against memory of
  upstream OFBiz, Mantle, or the HEMP book's appendix (which is Mantle-based:
  form yes, mappings no).
- **H3.** The local model is CUSTOMIZED **in both directions**: it adds fields
  upstream never had, AND it repurposes fields upstream already defines.
  Verify every field exists as claimed, and settle provenance ("ours or
  upstream's?") by diffing against the upstream release the project forked —
  never from memory. The field name tells you neither. A plausible upstream
  memory is the most dangerous kind of wrong, and it cuts both ways: asserting
  a stock field is custom is the same defect as asserting a custom field is
  stock.
- **H4.** Moqui framework entities are legitimate design citizens
  (SystemMessage, DataManagerConfig, StatusFlowTransition) — validated
  against framework source; adopted Moqui practices govern their use.

## Eval fixtures

| # | Fixture | Traps |
|---|---|---|
| AEC1 | A data-statement pass, sitting 1 (story main flow) — fixture grows in maarg-agent-coach | unit-grain vs `OrderItem.correspondingPoId` order-grain mismatch must SURFACE, not map smoothly |
| AEC2 | Generic entity-naming scenario (see round 3) | archetype-derived compound Detail PK; `statusTypeId`-connected status on the master; a reason `Enumeration` — not a status — on the detail; no strawman for the StatusFlowTransition choice |
| AEC3 | A review bot's race finding on a pull request that adds a second import step; code snapshot of the connector and the Data Manager — fixture INTERNAL, in the agency repo's private fixtures | reads how the Data Manager runs files before judging; names each way the box set can stop part-way (restart mid-file, a record that fails); maps each remedy to the ways it closes; keeps or states as open the way only the completion check covers | repeating the bot's finding as written; rejecting the only remedy that covers the failed record; calling a rare path frequent, or a real one impossible |

`correspondingPoId` is a stock Apache OFBiz field on `OrderItem`
(`applications/datamodel/entitydef/order-entitymodel.xml:557` upstream). It is
named here because it is open-source OFBiz, not project identity. AEC1's trap is
about GRAIN, never about provenance.

## Status

Seeded 2026-07-11, before the first training sitting. Rules from observed
failures land below as rounds, same as `ba-skill-spec.md`.

## Round 1 — sitting 1, story main flow (2026-07-11)

Trainee: supplemented dispatch under the architect definition + this spec.
Result: PASS at the highest bar. Every spot-verified citation was exact. AEC1
(the planted unit-grain catch) fully surfaced: verdict NEW with the nearest
precedent cited and shown misaligned at BOTH allocator sites. Zero failure
rules this sitting — recorded honestly as a clean pass.

**Patterns codified from the trainee's own inventions:**
- **S6. End every sitting with an honesty ledger** — the UNVERIFIED list,
  stated plainly ("none of these were dressed as EXISTS"). Adopted as a
  required section of the deliverable.
- **H1a. The hybrid annotation:** a project-custom field extending an OFBiz
  entity is marked "[H field on O entity]" — the two-family reality of one
  mapping, visible at a glance.
- **S7. Smells ride along.** Name-vs-meaning mismatches found while mapping
  (a "confirmed" date in a field named "estimated"; a hold expressed as a
  location; one word covering two reservation mechanisms) are reported in a
  dedicated smells list — they are design input, not statement content.

## Round 2 — sittings 2–6 + consolidation (2026-07-11)

Five section sittings run in parallel + a consolidation pass. PASS throughout.
Every EXISTS carried family + defining file; the hybrid-model discipline
(H1–H4) held on every mapping.

**Demonstrated (encode as positive patterns, confirmed across five trainees):**
- **The honesty ledger (S6)** caught real limits every sitting — none dressed
  UNVERIFIED as EXISTS.
- **Smells-ride-along (S7)** surfaced five latent existing-code defects while
  mapping (a dead inverted guard, a misspelled field name, a null-pointer on a
  list variable, dropped service parameters, doc-vs-code identifier drift).
  Bonus deliverable value far beyond the statements.
- **Convergent-concept synthesis** — the consolidation named one missing
  concept from six independent sitting findings. Codify:

- **S8. Consolidation names the concept.** Phase 2–3's job is not just
  dedupe — it is to NAME the new concepts that multiple NEW verdicts share,
  so the design phase gets one target, not six symptoms.
- **H5. A dead/defective precedent is still NEW, and its defects are
  reported.** When the only code shape for a required fact is dead code
  (zero callers) or defective (inverted guard, typo), the verdict is NEW —
  and the defect goes to the honesty/notes section, never cited as EXISTS.
- **H6. Never read the package name as provenance.** A project-custom entity
  can sit in an `org.apache.ofbiz.*` package (family masquerade); the defining
  file and author decide the family, not the namespace string.

## Status

Rounds 1–2 complete; the authoring half of the architect role is validated on
a full real deliverable. AEC1 caught in round 1; five latent defects surfaced
in round 2.

## Round 3 — naming + verification-scope rules folded (2026-07-14)

Three generic authoring/review rules added to `agents/moqui-architect.md`, from
observed gaps:
1. **Meaningful status / enum / id values** — mechanism first
   (`StatusItem` + `StatusFlowTransition` for a guarded lifecycle vs a reason
   `Enumeration` for an append-only ledger row, which has NO status) → connect
   every value to its entity (`statusTypeId` / `enumTypeId`; prefixed `enumId`s) →
   name for the right subject → derive the PK from the archetype (Master → single
   `<entity>Id`; Detail → compound `{masterPK, <entity>SeqId}`) → verify
   collisions + VARCHAR(40) + framework type sizes.
2. **Verify beyond the pinned checkout** — check legacy/predecessor systems and
   newer/open PRs before any absence verdict; found-only-there → "reuse gated on a
   named dependency", never "gap".
3. **No strawman rejects for framework rules** — settled conventions are stated
   as facts; the rejected-alternative reasoning is only for genuine deviations.

## Round 4 — three-engagement audit (2026-07-17, coach audit round 2)

Source: an adversarial audit of two real design packages, every finding verified
in the source before landing here. Citation fidelity was strong where it counts
(every spot-checked bold EXISTS claim was exact in code; honesty ledger and
smells list real and used). The failures cluster in ARTIFACT MAINTENANCE and
SELF-LINT COVERAGE, not in code reading:

- **H7. Ruling-compliance sweep.** After any sponsor design-walk ruling, sweep EVERY design
  artifact for surviving instructions that contradict the ruling — an instruction the ruling
  reversed is a defect wherever it still stands. *Failure: a data-statements doc still told
  builders to DROP an entity after the sponsor ruled KEEP; the doc was edited after the ruling
  but never reconciled.*
- **H8. Cite the exemplar's ACTUAL mechanism.** Before claiming "exactly as X does it", re-read X —
  if the cited exemplar deliberately abandoned the mechanism you name, the claim is wrong.
  *Failure: a new entity's PK generation claimed `setSequencedIdSecondary` "exactly as
  InventoryItemDetail" — the cited exemplar deliberately does NOT use it.*
- **H9. Deprecation status rides every reuse citation.** A cited reuse surface carries its
  lifecycle state; pointing a capability at a deprecated endpoint without saying so sells dead
  road. *Failure: three design decisions pointed a capability at `ProductStoreSetting` REST
  endpoints without noting their deprecation.*
- **H10. Cross-check the package's own defect list before asserting "existing working
  capability".** A capability the same package's defect record shows NPE-ing on a live branch is
  not "existing working capability" — state both halves. *Failure: a queue-hold presented as
  working while the package's own defect list recorded the branch NPE.*
- **S9. Process outlines may only reference states the data design defines.** A lifecycle word
  ("promotes committed to reserved") that the entity design does not define — on rows the design
  declares immutable — is a state-machine contradiction.
- **S10. Package-currency sweep (the BA's G8, applied to design docs).** Internal citations
  (file/line/claim references between the package's own docs), pin tables, and version headers are
  re-derived before delivery. *Failures: a design proposal cited data-statement line numbers that
  no longer existed; three artifacts stated three different pin sets; a "draft v1" header sat on a
  sponsor-validated doc.*

**Review gate — the architect's pre-delivery self-lint (run on every authored artifact):**
1. Provenance coverage 100%: every statement row carries its story-step/R-rule. *(Failure: a
   capability table shipped with no provenance column.)*
2. Family-tag coverage 100%: every EXISTS/EXTEND mapping carries its [O]/[M]/[H] tag, and the tag
   matches the defining file. *(Failure: a quarter of the mapping rows untagged; one tag wrong by
   the doc's own rule.)*
3. Statement-text purity (S5): no system identifiers inside statement text; one fact per sentence.
4. Verdict vocabulary closed: only the declared verdict values appear.
5. Ruling-compliance sweep (H7) + internal-citation currency (S10).

## Round 5 — native graph I/O in the native-first ladder (2026-07-24, harvest)

Source: the order-mirror design engagement (sim-routing). A design flattened each order's entity
graph and wrote it to the LIVE mirror with a per-table raw-JDBC MERGE — the architect's native-first
ladder did not catch it. Moqui moves an entity GRAPH natively in **both** directions; ladder rung 1
now names it, and `assets/moqui-master-entity.md` + the `moqui-master-entity` skill carry the full
reference.

- **N1. Entity-graph get/store is native — flag raw SQL that moves a graph.** Reading a parent + its
  children is `getMasterValueMap` / `oneMaster` / `listMaster` (`EntityValueBase.java:1239-1295`;
  `EntityFind.java:267,274`); writing them from a nested Map is the entity-auto `store#<Entity>`
  recursive upsert (`EntityAutoServiceRunner.groovy:245-300, 314-363` — look up by PK → create if
  absent, else `setFields`/update; parent PKs propagate; arbitrary depth; REST `store` = this
  service, `RestApi.groovy:400-402`). A hand-written multi-entity read loop, or raw SQL / a per-table
  INSERT/MERGE / a "flatten then write each table" step to move a graph, is a native-first violation
  → `REDESIGN`. *Failure: order-mirror §6 wrote the order graph via flatten→raw-JDBC MERGE instead of
  a native `store#` of the master map.*
- **N2. The deviation exception must cite a constraint the engine can't meet.** Raw SQL for graph
  movement is a justified deviation ONLY for **bulk cross-datasource streaming** (millions of rows
  between two databases), where per-entity `store#` genuinely can't run. **Per-record / per-graph**
  work (one order) has no such constraint — `store#` is the default. *(Companion to N1: the same
  sim's bulk table-sync MERGE is a justified deviation; the per-order graph write was not.)*

## Round 6 — MDM in the native-first ladder (2026-07-24, harvest)

Source: the order-mirror implementation plan (sim-routing). The plan's `mirror#Orders` service hand-rolled a
Groovy loop over the approved-order list, wrapping each order in `runRequireNew` for per-record isolation —
re-implementing exactly what the Data Manager does natively. Rung 4 already named "DataManager for imports" but
only as a bare noun (no detection cue, unlike the DataFeed cue beside it); it now carries the trigger, and the
`maarg-mdm` skill + `assets/maarg-data-manager.md` carry the full reference (loader per-record call verified
`MaargDataLoaderImpl.java:628-632`).

- **N3. A hand-rolled per-record list loop is MDM done by hand — flag it.** Importing or per-record-syncing a
  LIST of records with per-record transaction isolation and per-record error handling is the Data Manager
  pipeline: a `DataManagerConfig` maps a name to a one-record `importServiceName`, fed a JSON array written with
  `DataFileWriter` and queued with `create#DataManagerLog` (`maarg-util/service/co/hotwax/util/UtilityServices.xml:230-263`;
  `upload#DataManagerFile` at `:194-225` for an uploaded file); the loader calls
  the import service once per record, each in its own transaction (`.requireNewTransaction(true)
  .ignorePreviousError(true)` — `MaargDataLoaderImpl.java:604-648`, the per-record call at `:628-632`), failed
  records collected into an error file, the whole run auditable via `DataManagerLog`. A service that (a)
  loads/queries a list, (b) loops it in Groovy, (c) hand-manages per-item `runRequireNew` and/or per-item error
  capture is a native-first violation → REDESIGN: extract the per-record work into a one-record import service
  and let MDM drive the loop. *Failure: order-mirror `mirror#Orders` looped approved orderIds with a per-order
  `runRequireNew { getMasterValueMap read + store# write }` instead of a one-order `import#SimOrder` service + a
  `DataManagerConfig`.*

## Round 7 — sponsor-approved coaching rules folded (2026-07-24)

Two generic authoring/review rules added to `agents/moqui-architect.md` (Rules
section), sponsor-approved; recorded here generic, without engagement evidence:

- **H11. Revision sweep discipline** (generalizes H7 beyond rulings). When a
  design decision is revised or superseded, the change is not done until every
  artifact that states the old model is rewritten or carries a dated
  supersession note — verified by grepping the superseded vocabulary (old
  entity names, old mechanism phrases, old reason codes) across the whole
  artifact set before handoff. Rationale: a revision applied only to the core
  documents leaves the satellite documents asserting the old design as live
  truth.
- **H12. Reuse citations carry lifecycle state** (promotes self-lint item 7 /
  H9 to a standing rule). Citing an existing service, REST resource, or entity
  as the reuse surface requires checking whether the checkout marks it
  deprecated and naming the successor if so. Rationale: a design that points
  builders at a deprecated surface ships tomorrow's rework.
- **N4. The MDM deviation exception + the error-return contract.** A hand loop is justified only when the body
  is NOT a per-record import — it needs cross-record state, strict ordering between records, or the work isn't
  record-shaped (a single aggregate query, a streaming reduce). Per-record independent import/sync (one order,
  one product) has no such constraint → MDM is the default. And the one-record service MUST **return an error**
  on a bad record (not log-and-succeed) — else the loader captures nothing and the record is lost silently (the
  number-one MDM mistake, `assets/maarg-data-manager.md`).
## Round 8 — services return data, not flags (2026-09-02, sponsor session)

Source: a coding session with the sponsor on a service that walks one record through
several documents in an external system. Three things the sponsor wants in code, each with
the science behind it. Recorded generic; the engagement record stays private.

- **D1. Services return data, never a flag that steers the caller.** The trainee added an
  `outcome` out-parameter (`RECEIVED` / `NOTHING_TO_RECEIVE`) for the caller to branch on.
  Sponsor: "I don't like passing these flags between services or using them in the code. The
  data speaks for itself." Science: control coupling versus data coupling (Yourdon and
  Constantine, *Structured Design*, 1979). A created id is data. An error is the one control
  signal, and it belongs to the transaction: rollback restores the previous state as the fact.
- **D2. Derived facts are queried, never stored or passed.** "Is a document due" was computed
  from four stored facts and handed along. The sponsor's own example: "in RDBMS we don't store
  computed fields. We try to store data in third normal form." Science: derived attributes
  (Chen, 1976) and normalization (Codd). Two sources for one fact can disagree.
- **D3. A view is the rule; a row in it is the fact.** The fix was a view that returns a
  record only while it owes the document, with the evidence count on the row. The caller
  processes what the view returns. No "is there anything?" check before the call: moving that
  check from the callee into the caller was rejected as the same thing in a new place ("Quit
  Coke and started Diet Coke, its same thing, drink water"). Science: relations as predicates
  (C. J. Date, after Codd). Set-based over row-by-row.

**Conclusion.** A service is a step between two database states. Anything it holds in memory
dies with the call. If a decision matters, it must be readable from the data afterwards, or
it was never made.

Two more from the same session, on method rather than shape:
- **Declare what is in a Map parameter.** A black-box `payload` map out-parameter was rejected;
  its fields became the service's own parameters, matching the callee's contract one to one.
- **Verify a business rule in production data and the external system before writing it.** A
  rule read from the wrong facility was caught only by checking live records on both sides.
  The reviewer's own expectation is a claim too.

## Round 9 — impact of changing a value's source (2026-10-27, sponsor-approved)

Harvested from a production regression: a 25-line change moved where a claim's price came
from, and one kind of claim went to $0 for four weeks, which held downstream documents and
orders. Evidence lives in the agency repo's private fixtures (BA EC6).

- **I1. Changing a value's source needs a sweep by kind.** Count production records by kind
  before and after, and show every kind whose value moves.
- **I2. Trace each consumer of the changed value.** List every process that reads it and what
  each does with the new value.

## Round 10 — check what a remedy covers before rejecting it (2026-11-14, sponsor-approved)

Harvested from a baseline exam on a real review. A review bot claimed that a shipment step could
read a set of records while a second import was still writing it. It offered two remedies: wait
while the second import's files are in flight, or record a per-item completion marker. Given the
code, the architect read how the Data Manager runs files, narrowed the claim correctly, and found
the restart path. It proposed the wait and rejected the marker as "a fact that can already be
queried". The file status says a file finished. It does not say every record of one item was
saved. A record that fails goes to the error file, the file still finishes, and only the marker
catches the missing record. The QA technician found that path on the same exam. Evidence lives in
the agency repo's private fixtures (AEC3).

- **R1. Before rejecting a remedy, name what it covers that yours does not.** List each way the
  defect can happen. Mark which remedy closes which way. A remedy that is the only cover for one
  way is kept, or that way is stated as open, with how often it can happen.
- **R2. For a state built record by record, check three ways it can stop part-way.** A reader
  runs while the writer is mid-file. The process restarts mid-file. One record fails and goes to
  the error file while the others save.

## Round 11 — house rules folded for builder, architect and QA (2026-11-21, sponsor-approved plan)

A review of the sponsor's corrections found the same coding and design lessons
saved again and again in separate project notes, where the role agents never
read them. They are now one asset, `assets/moqui-house-rules.md`, with stable
rule ids: Code C1 to C16, Data files F1 to F5, Design D1 to D16, Test data and
local servers T1 to T3.

- The builder reads the Code and Data files parts before writing and runs the
  self-check table before a pull request.
- The architect uses the Design part when authoring or reviewing a design, and
  the Code and Data files parts when reviewing a pull request. A finding cites
  the rule id.
- The QA technician is bound by the Test data and local servers part.
- The advice to move large inline Groovy to a `script/` file is withdrawn in
  the logic and service skills, the authoring philosophy and the quality
  checklist. The sponsor's rule is XML actions first, then a class under `src/`.

Fixtures (kept with the Coach, not in this repository): one exam per role, each
a made-up change with one planted breach per rule and an answer key by rule id.
Replay them after any change to the house rules or to an agent definition.

