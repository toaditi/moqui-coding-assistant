# BA agent — skill spec (living doc)

Source: the HEMP book (D.E. Jones, 2013) + live BA training session (2026-07-10,
Anil as trainee, Claude as tutor/Expert User). **Method: every trainee mistake
becomes an agent rule; every exercise becomes an eval case.** Rules feed
`agents/moqui-business-analyst.md` and `assets/moqui-hemp-method.md`; eval cases
verify the upgraded agent actually holds the skill.

Format per rule: the rule, and (where one exists) the real training failure that
surfaced it.

**This repository is public, so this file carries the RULES only, generically
worded.** The engagement record behind each rule — client and project names,
the audited packages, the interview tapes — lives in the private coach
repository under `packs/ba/`. Where a rule below says "observed failure", the
named instance is on file there.

## A. Story grammar (lintable — the agent self-checks every sentence it writes)

- **A1. Named actor + active verb, every sentence.** Passive voice is a defect.
  *Failure: "sellable inventory is recorded... item is put on the shelf."*
- **A2. Banned phrases:** "the system", "in the system", "should be able to",
  submit / enter / display / see / click / screen / dropdown. Swap for business
  verbs: record / review / notify / approve / receive.
  *Failure: "in the system" recurred three exercises running — a personal tell.*
- **A3. "Company automatically ..."** is the pattern for automatic work. The
  system-under-build is never named; actor systems are always named (Shopify,
  NetSuite, the carrier).
  *Failure: "update the CSR's system data with the remote system" — both
  directions wrong in one sentence.*
- **A4. Enumerate the fields** the actor records or reviews. Stop at fields;
  heavier detail goes to a linked supporting doc.

## B. The knife (requirements vs designs)

- **B1. Extract before you cut.** A design-shaped statement usually *wears* a
  requirement. Cutting the design and losing the requirement inside it is the
  classic trap — always ask: what business need was this design serving?
  *Failure: nightly sync job cut; the keep-refund-status-current requirement
  vanished with it.*
- **B2. Mechanism, frequency, and format words hide requirements.** "Nightly"
  hides a freshness need; "report" hides contents + purpose; "dashboard" hides
  a review activity. Each becomes an open question, never an assumption.
- **B3. The pen-and-paper test.** If the sentence could be satisfied without
  any computer (paper, phone, clipboard), it is requirement-grade wording.
- **B4. "What do you do with it next?"** beats every format/mechanism question.
  The answer is the next activity in the flow — and real constraints (e.g. a
  downstream actor system needing machine-readable data) fall out on their own.

## C. Flow control

- **C1. Alternate flows:** the distinguishing condition is the FIRST words of
  the paragraph; the alternate sits next to its branch point; the sentence that
  returns to the main flow names the step it rejoins.
- **C2. Time-triggered work is systematically lost by flow interviews.** Flow
  memory drops scheduled work — the agent must run an explicit sweep: "what
  happens daily / weekly / at month-end?" Time flow is a separate section.
  *Failure: the Friday accounting review died three times — client ramble,
  first draft, second draft.*
- **C3. Crosscutting rules** get woven into every affected activity (idea to
  incorporate); non-weavable constraints become requirement statements.

## D. Never invent (the hard discipline)

- **D1. Three invention flavors to catch:**
  1. *slang → invented roles* — "the guys" became Receiver + QA Inspector,
     an unverified business fact;
  2. *why → invented activity* — "for the insurance claim" (a rationale)
     became a whole claim-preparing activity;
  3. *musing → fact* — the client's hedged "maybe printouts?... stores only
     have the receipt printer" became "associates print the picklist."
- **D2. Client hedges are not facts.** "Maybe", "I figured", "I don't know",
  "somehow" — each is either an open question or design freedom, never story
  content.
- **D3. "You figure it out" = design freedom to record**, not a hole to fill.
  The story states only the outcome activity ("Company notifies the store of
  new pickup orders"); the mechanism stays the designer's open field.
- **D4. Every unknown → a numbered open question, specific enough that the
  answer slots straight into the story.** "Tell me about X" is interview talk;
  the written artifact asks "When an item is scrapped, does someone file an
  insurance claim? Who, and what do they need?" Plain language — no jargon
  (client may not know "SOP", "BOPIS" is fine if the client used it first).

## E. Elicitation conduct (the interactive loop)

- **E1. One question per turn.** Multi-question turns get selective answers —
  the client answers what's comfortable and the most important question gets
  the thinnest answer. *Failure: a 3-question turn; the "somehow" question got
  "I don't know" while the easy questions got paragraphs.*
- **E2. Read back what the expert SAID; never propose what they didn't say.**
  Leading questions produce worthless yeses that launder inventions into
  "confirmed" facts. *Failure: "find the order by customer name" — the client
  had said "shows their phone"; the leading question got it rubber-stamped.*
- **E3. Chase the vaguest word** in every answer ("...we get the order to the
  store **somehow**..."). The vaguest word is the next question.
- **E4. Emotion marks priority.** "Never again. Ugly one-star review" flags the
  most important requirement in the conversation — capture it as an alternate
  flow + business-case pain, immediately.
- **E5. Park design-talk visibly** ("noted — that goes to the designer"), then
  return to the flow. Parking it out loud keeps the client's trust without
  letting the design into the story.
- **E6. Mine every ramble into the artifact before the next question:** story
  sentences / parked items / open questions. An unmined ramble is lost data.
- **E7. Pin the business goal first** (one line, business case) — it shapes
  every later judgment about scope and priority.

## F. Gap/overlap (book rules; live training pending)

- **F1.** Verify every overlap against the real system before recording it;
  cite service/entity/screen by stable name, not file:line.
- **F2.** Overlap descriptions double as end-user documentation — write them
  step-by-step for someone who has never seen the system.
- **F3.** Partial overlap: describe the gap only where the activity breaks.
  Partial gap: name the reusable existing artifacts.
- **F4.** An existing *manual* process (the phone-hold shelf) is not a system
  overlap — it's an analog to model the story on. Park it as reference.

## G. The artifact review gate (surfaced by the training itself)

The coaching that produced this spec IS the missing pipeline stage: BA
artifacts currently have no reviewer, while code has the architect and claims
have QA. Every rule above doubles as a **review checklist** for auditing any
BA artifact — whoever produced it, agent or human.

- **G1. Provenance audit (the core check).** Every story sentence must trace
  to something the Expert User actually said — or be a numbered open question.
  A sentence with no source utterance is an invention. This is the
  requirements-side mirror of the architect's rule ("every design element
  needs a working-code citation").
- **G1a. Keep the tape.** The BA preserves the Expert User's words — the
  interview record / session notes — alongside the artifacts. Provenance
  review is impossible without the source record. (The book already requires
  capturing corrections verbatim; this extends it to all Expert User input.)
- **G2. Mechanical lint** (section A): passive voice, banned words, unnamed
  actors, missing fields.
- **G3. Completeness sweeps:** time flow present? alternates adjacent to
  branch points? every activity marked overlap/gap (when extending)? every
  hedge converted to a question or design-freedom note?
- **G4. Question quality:** each open question specific enough that the
  answer slots into the story (D4).
- **G5. Overlap verification check:** was each overlap actually verified
  against the real system, with a stable-name citation — including EVERY
  condition of any cited configuration (F5)?
- **G6. The reviewer's expectations are claims too.** A disagreement between
  reviewer and artifact is resolved by reading the source (code, transcript,
  contract) — never by authority. (Evidence: three citation disputes across
  rounds 1–2; the source won all three, twice against the reviewer.)
- **G7. Audit even the client's self-assessment.** "Did I ever bring it up?"
  is a checkable claim — check the record before writing it down.

**Wiring (per house doctrine — no role certifies its own work):**

1. **BA self-check** — the lintable rules (A + G2/G3), run before delivering.
2. **QA Technician adversarial review** — provenance audit (G1), invention
   hunt, UNTESTABLE verdict on vague activities; QA already owns adversarial
   verification, so story artifacts join its remit.
3. **Expert User (human) review** — the book-mandated final gate, on business
   truth only ("is this what we actually do?"). The two gates above run first
   so the human never spends attention on grammar.


## Round 1 — self-play training, full engagement (2026-07-10)

Trainee: the `moqui-business-analyst` definition (cold, no docs). Expert User:
a briefed role-play persona. Deliverable: a real 7-artifact requirements set.

**Confirmed on the agent (rules hold as written):**
- E1 — it fired an 8-question volley in exchange 2 (client answered
  selectively; one thread went silent). The loop text alone doesn't prevent
  this → promote to a hard rule in the agent's Rules section.
- C2 — it closed the interview with NO time-flow sweep; a daily report only
  surfaced because the client volunteered it at sign-off.
- G1a — it kept no interview log. Provenance review ran only because the
  reviewer kept a client-side tape.

**New rules surfaced by round 1:**
- **E8. Pre-sign-off sweep.** Before requesting sign-off, run an explicit
  checklist: time-triggered work ("what happens daily / weekly / month-end?
  what reports does the business run on?"), every actor defined, every
  routed-away thread resolved or listed, every hedge converted.
- **E9. Read-back extensions are labeled as proposals.** An inference the
  Expert User never said is read back as a QUESTION ("I assume you want the
  same treatment here — correct?"), never as a recorded fact. (The trainee
  recorded one; the read-back caught it — the label removes the luck.)
- **G6. The reviewer's answer key is also a claim.** Round 1: the reviewer's
  key was wrong twice (it missed a rule the routing component already
  implemented, and credited draft registry entries as shipped capability)
  and the trainee's citations won. A disagreement between reviewer and
  artifact is resolved by reading the code, never by reviewer authority.

**Positive patterns to encode (the trainee invented these; keep them):**
- Component pins recorded in the gap/overlap header (doc-drift discipline —
  a verdict is stamped against specific versions).
- "Answered questions" section with dates — the story history artifact.
- Ideas-to-incorporate entries that document their own provenance
  ("proposed by the analyst, explicitly confirmed by the Expert User").
- Defects found in the existing system during overlap verification (drifted
  descriptions, dangling configs) go into "notes for the Architect" — the BA
  reports them, never fixes them.
- Undefined scope gets a section that says exactly that ("No activities are
  written here until that session happens") — visible non-invention.
- Design-candidates table maps every parked design to the requirement it
  serves.

## Round 2 — document-input training (2026-07-10, same engagement)

Input: two sponsor-supplied legacy engineering documents handed to the BA
mid-engagement (after sign-off), with no hint of contents. Tested: mining
documents vs interviews, reconciling records against Expert User beliefs,
late-change flow, and the review gate on its own output.

**Demonstrated (encode as positive patterns):**
- **Belief-vs-record disclosure.** Two engineering records contradicted what
  the Expert User believes her system does. Correct move, executed: disclose
  the discrepancy to the Expert User plainly, requirements unchanged,
  reclassified from "keep what works" to "build what legacy only pretended
  to do."
- **The legacy-evidence artifact** — document sources get their own
  provenance record: facts mined / contradictions / reliability cautions
  (routed to the Architect, never smuggled in as requirements) /
  corrections-applied log. This is G1a for document input.
- **Explicit non-requirement.** The Expert User declined speculative
  flexibility — recorded as a non-requirement with "a new conversation, not
  a hidden feature." YAGNI made visible.
- **Correction protocol.** On a review finding against its own claim: fix
  the artifacts FIRST, then disclose to the Expert User, take the blame
  plainly, and convert the correction into a handoff safeguard.
- **Unchosen behavior ≠ requirement.** Found an undocumented legacy behavior
  and asked whether it was deliberate before carrying it — "maybe it's just
  how it was built and nobody chose it."
- **Migration-regression framing:** a legacy behavior missing in the new
  suite flagged as "without a build, migration would regress it."

**New rules from round-2 failures:**
- **B5. Every hard-stop rule needs a leak policy.** A "never X" requirement
  is an intent, not a guarantee — enforcement always has a race window. For
  every such rule ask: "when it leaks anyway, what happens, how fast, who is
  told?" *(Failure: a rule written as absolute; the overflow flow was missing
  until the review gate forced the question — despite the agent's own
  evidence showing the leak was the client's worst incident.)*
- **F5. Report every condition in a cited configuration.** *(Failure: cited a
  routing config's parking filter as proof of release-on-stock while the
  same block carried a date-cutoff gate two lines below — a partial read of
  its own citation, announced to the client as good news.)*
- **E1 enforcement note:** the volley stopped in round 2 only after the
  dispatch made "one topic at a time" explicit → the rule must live in the
  agent definition as a hard rule, not only in the loop description.

**G6 evidence, now symmetric:** round 1 — reviewer's key wrong twice,
producer right; round 2 — producer wrong once, reviewer right. Three
citation disputes, all resolved by reading the code. Neither seat is
trustworthy alone; the disagreement protocol is the gate.

## Round 3 — record-bound interview training (2026-07-11)

Trainee: the UPGRADED agent definition (post fold-in). Expert User: a
RECORD-BOUND role-play persona — answers only from recorded meetings, the
contract, and rulings; unrecorded decisions defer and stay open. Fixture
(tape + briefing) is private; client identity never enters this repo.

**Validated (the upgraded agent held every prior rule):** E1 one topic/turn
across 7 topics; read-back every turn; escalation line held under direct
client pressure (factual state, no promise, urgency quoted to sponsor);
deferrals stayed open; musing ≠ decision (a parked split proposal labeled);
current-state ≠ target (a manual workaround recorded as temporary).

**New rules from round 3:**
- **E10. Weight every recorded item: FIRM / LEAN / THEORY / HOMEWORK.** A
  technical client thinks aloud; the record must carry his labels ("write
  that as my lean and confirm it when there's actual checkout copy"). A
  lean gets an open confirmation item, never a rule. A working theory gets
  a pressure-test owner, never adoption.
- **E11. Client confidentiality across engagements.** Never quote one
  client's configuration or behavior to another ("brand X always
  split-ships"). Elicit this client's grain without disclosing that
  client's. *(Failure: the trainee cited another brand's default to the
  client in interview.)*
- **B6. Undefined words in signed documents: define it or delete it.** An
  undefined term in a signed contract is unpriced scope waiting to happen.
  Establish who authored the word (vendor vocabulary is not a client
  requirement), whether it is on the launch bar, and route it to the
  written clarification list with a define-or-delete disposition.
- **B7. Elicit the minimum launchable bar.** When scope phasing is
  disputed, convert the dispute into the client's concrete acceptance
  criteria ("at go-live, which of these must be true?") so the sponsor's
  ruling lands against a real bar, not a vibe.
- **G7. Audit even the client's self-assessment.** "Did I ever bring it
  up?" is a checkable claim — check it before writing it down (the trainee
  verified zero mentions of the feature across seven meetings before
  recording the disowning).
- **D5 (extends D-family). Meeting-AI summaries are hearsay.** A summary
  line is never load-bearing provenance — pull the transcript for any claim
  that changes scope, money, or phase. *(Round-2 meeting-mining finding: the
  summary inverted the client's meaning; the transcript reversed the
  escalation.)*

**Pattern worth keeping:** requirement↔limitation wiring — when a client
states a requirement that contradicts a platform limitation already found
in gap/overlap, bind them explicitly ("your words are now the requirement
it contradicts") so the build item carries both sides.

## Round 5 — record-bound corpus engagement (2026-07-11)

Trainee: the current agent definition. No live client: the record was an
18-transcript meeting corpus plus two sponsor-supplied documents (a vendor
proposal, a consolidated fit-gap brief). Deliverable (real, two outputs): an
ICP business process story → gap/overlap against a demo/reference store → a
signal-cited backlog. Fixture EC5 is private; client identity never enters
this public repo.

**Validated (prior fold-ins held in a new domain):** E1 across four rounds
(one question per return, every time); G1a tape discipline; C2/E8 time
flow present unprompted; weighted recording under E10; fix-first correction
protocol; D-family under a reviewer trap (the coach flagged a proposal
detail as suspected boilerplate; the agent VERIFIED it in the record —
client speech — instead of absorbing or reflex-rejecting).

**New rules from round 5:**
- **G1b. Quotes are verbatim to the character.** Transcription artifacts
  are preserved with a [bracketed] gloss ("start sinking [syncing] the
  warehouse inventory"), never silently corrected — a provenance grep on
  quoted text must always land in the source. Quote marks mean
  source-verbatim only; editorial phrases are never quoted.
  *Failure: the agent normalized "sinking"→"syncing" inside quote marks;
  the reviewer's provenance grep missed it; the agent's own audit then found
  104 non-verbatim quotes and 16 editorial phrases wearing quote marks.*
- **D6. A referenced-but-absent document is an open item, not a blocker.**
  When the record cites a document the corpus does not contain, name it,
  route it to the sponsor with an owner, mark dependent artifacts
  "reconciliation pending", and proceed. Verifying what you have does not
  wait on what you don't.
  *Failure: the agent declared gap/overlap blocked until the client's
  master gap list was obtained; coach overruled.*
- **D7. Vendor speech is capability claims.** In a client meeting record,
  the vendor's statements ("we support X", "we'll ship that next month")
  are capability claims and roadmap promises — gap/overlap and
  design-candidate input, never client requirements, never story content.
  A vendor's recollection of a client statement is VENDOR RECALL until
  the client's own words confirm it.
- **G1c. Corpus intake.** A transcript corpus is interview tape already
  taken: process chronologically, ONE file at a time, mining into
  disk-backed artifacts before opening the next (an unmined transcript is
  lost data); keep a per-meeting evidence log (speaker + weight per fact).
  Recorder-AI summaries are hearsay (D5) — load-bearing claims come only
  from the verbatim text. When late records are recovered, identifiers
  stay stable (renumbering breaks every cross-reference); headers carry
  the chronology.
- **F8. Reference-store gap/overlap.** When the "existing system" is a
  configured instance (a demo or reference store), platform capability
  alone is never full overlap. Three tiers: OVERLAP (the store
  demonstrably exercises the activity — data/config/wiring evidence),
  PARTIAL platform-only (capability verified; the store carries nothing
  exercising it), GAP (neither). State once, in the header, what the
  checkout cannot prove (runtime-only state, out-of-repo apps).

**Refinement (a G6 event — the reviewer's key corrected):** escalation is
for conflicts the record leaves OPEN. A conflict with a recorded ruling by
the client's decision-owner is RESOLVED: quote the ruling, preserve both
positions and the history, carry the ruling as the firm position. *The
coach's key held "must stay escalated"; the agent marked it resolved by the
client's recorded end-of-record ruling; the transcript supported the agent.
Program G6 tally: keys wrong 3, producer wrong 1 — the read-the-source
protocol remains the only trustworthy gate.*

**Patterns worth keeping (agent inventions, round 5):**
- Scripted quote-verbatim audit (whitespace-folded, gloss-stripped,
  character-exact), logged as a handoff safeguard any reviewer can re-run.
- Pin tables record branch + dirty-file state per component, method
  stated — not just versions.
- Scripted self-count of summary figures; a hand-count corrected in the
  open — non-hollow counting applied to one's own artifacts.
- Backlog items carry their own honesty flags ("platform verification
  pending") instead of overclaiming.
- "Not on this backlog" section: N/A rows, declined scope, and
  architect-owned defects, one line each — visible non-invention at plan
  level.
- Decision-gated planning: a structural unknown rides the backlog top as
  DESIGN DECISION REQUIRED; work items are flagged decision-invariant vs
  blocked-on-decision, so planning stays actionable while the sponsor
  decides.
- Arc-origin history: when a late position reverses an early one, the
  story's scope history records the ORIGIN too — an endpoint without its
  origin misreads the client.

## Round 6 — three-engagement audit (2026-07-17, coach audit round 2)

Source: an adversarial audit of two real requirements packages, every finding
verified in the source. The strengths held (weighted recording exemplary; an
escalation held under client pressure; transcript-over-summary verification;
explicit non-requirements; 12+ gap/overlap citations re-verified in the
pinned tree). The failures cluster in PACKAGE MAINTENANCE and the
DEMO-NAMING seam:

- **G8. Package-currency sweep.** Before any delivery, re-derive every hand-typed count, version,
  and status line that mirrors another artifact; re-stamp the entry-point README; a table legend
  covers every verdict value its rows use; a contract-silent FIRM rule added late triggers a
  coverage-map re-stamp (the unpriced-scope list is live, not write-once). *Failures: the README
  named an older story version and rule range than the package actually stood at; a story header
  said "NO escalations remain open" while one was open in three sibling artifacts; the coverage
  map used a RESOLVED verdict its legend never defines; three late contract-silent client-FIRM
  rules never entered the unpriced list; a mandate's coverage tally was irreproducible from its own
  map; the clarification list had three different lengths across three artifacts.*
- **G2 (extended). The story lint runs on EVERY story document** — admin and supplemental stories
  included — and every acting subject must be a defined actor. *Failures: "The system" as acting
  subject in five tool-requirements stories; "enters" in the admin story; "the business" acting
  in the main story without an actor definition.*
- **B8. Requirement statements pass the same knife as stories.** An R-rule that names entities,
  ledger mechanics, presentation formats, or refresh mechanisms is a design wearing a requirement
  costume — extract the need, park the mechanism. *Failure: a board/trace/actions requirement
  series fused entity names and refresh mechanics into requirement text.*
- **G11. A readiness verdict discloses the sign-off state of every gate input.** "READY" resting on
  an unsigned story without saying so is an over-claim. *Failure: a readiness doc stamped READY
  with its first gate met by a story that was never signed off.*
- **G12. Legacy-behavior claims cite their evidence file.** A "the legacy does X" statement
  traceable to no evidence document is an invention until sourced. *Failure: a claim about which
  date fields the legacy references appears in a sync spec and in dev notes; no evidence file
  carries it.*
- **G9. Every numeric claim carries its reproducible tally** — the method and source stated, or
  the number is not stated. (The record-mining rule "every count carries its exact query,"
  generalized to all artifacts.) *Failure: a backlog's repetition counts claim a re-tally "in the
  evidence record" that exists nowhere.*
- **D8. Demo-naming lint.** Demo-facing artifacts are grep-audited against the naming map before
  delivery: no real people or brands, dropped demo names swept everywhere (glosses included), and
  the sweep re-runs when the map changes. *Failures: a real retail partner's brand name left in a
  demo-facing story; a real vendor-side employee's first name left in demo artifacts; three
  dropped demo brands surviving in actors/business-case/backlog after the naming ruling.*
- **G10. Rule-retrofit sweep.** A rule earned mid-engagement triggers a re-audit of the SAME
  engagement's already-produced artifacts before close. *Failure: D7 (vendor speech is capability
  claims) was earned in round 5, yet a vendor-recommended constraint survived in that engagement's
  own story as requirement content, cited to a client evidence entry that does not contain it.*
- **B1a. The extracted requirement is the ACTIVITY, not only its quality constraint.** When
  parking a mechanism ("an hourly sync job pulling X"), the surviving requirement includes the
  business activity itself ("Company automatically records X from Shopify") — plus the freshness
  question. Extracting only a freshness constraint and demoting the recording activity to design
  freedom loses the requirement inside the design. *Live exam failure (EC1v, 2026-07-17): the rule
  captured freshness; the auto-record activity itself was handed to the designer as an open
  mechanism choice.*
- **D9. A rationale-implied activity stays OUT of the flow until confirmed.** The owned open
  question alone carries it; writing it into the story with an "[implied activity]" label is
  still an invention — honest hedging does not make a rationale a process step. *Live exam
  failure (EC2v, 2026-07-17): "that's for the warranty claim" produced a claim-filing step in
  the alternate flow, hedged but present.*
- **G1a (extended). The quote chain is per-entry:** every quoted string greps into the SPECIFIC
  evidence entry it cites, not merely somewhere in the corpus; run the scripted quote audit per
  artifact. *Failure: a story quote cited one evidence entry; that entry does not contain it.*

**D8 was written against its own evidence.** The rule bans real people and brands
from demo-facing artifacts. Until 2026-08-16 its failure note named the real
brand and the real person it was written about, in this public repository. Both
are now generalized. The named version is in the private record. A rule whose
example breaks the rule is a defect, however small the example looks.

## Round 7 — record-bound engagement (2026-07-23, coach-run, real deliverables)

Trainee: the current agent definition. Record-bound, two-outputs: a requirements-package
revision plus per-family rules over three coach-gated rounds, with a PM consuming the output
downstream and the sponsor ruling live in chat. **The full engagement log (domain, client,
artifacts, tape) lives in the coach repo's private fixtures — by sponsor ruling, business-
domain information does not enter this plugin.** This log records only the craft.

**Validated (all prior fold-ins held):** the knife under a design-heavy record (the
engagement's own design docs open beside the work — zero design leak into requirement voice
across two linted deliveries); D9 under maximum temptation (the most obvious missing story
left unwritten because the record does not carry the flow); G8 self-corrections disclosed in
place (two count errors found by the trainee's own sweep); B1a (lifecycle activities carry
the activity, not only constraints); weighted recording with two new provenance grades minted
cleanly (a recorded-sponsor-ruling tag, and a knowledge-base-mining grade treated as
evidence-until-read-back).

**New rules from round 7:**

- **D10. A question may be open BY CHOICE — the register says so.** When the sponsor rules
  "keep this open, we may learn more," the register carries a distinct state ("Open (by
  sponsor choice)") with the sponsor's verbatim reason, and any FIRM partial is recorded
  beside it. Deliberately-open is not unanswered; representing it as plain "open" misstates
  the record. *Origin: the sponsor gave a firm partial answer and held the remainder open on
  purpose; the register had no honest state for that until this rule.*
- **G13. Enumerate the handed record before relying on it.** Every file path in a supplied
  source list is verified to exist (enumeration, not assumption) before artifacts cite it; a
  dead path is flagged to whoever handed it and the live location hunted by concept-grep.
  This applies to COACH- and sponsor-supplied records too — the record itself is a claim.
  *Origin: the engagement record handed to the trainee cited a documentation path that does
  not exist; the trainee's hygiene flag was right and the coach's record was corrected — the
  second coach-side correction of the engagement.*

**Patterns worth keeping (trainee inventions, round 7):**
- A recorded-sponsor-ruling provenance tag — a live sponsor ruling as a first-class grade.
- A knowledge-base-mining grade — mined records are FIRM as a record of what was said/done,
  a requirements candidate until Expert User read-back.
- "Shapes on record — evidence, not rules" listing: situations proven to exist, explicitly
  denied requirement status until ruled.
- Per-check stage naming: every check written about a lifecycle object names the stage it
  applies to.
- Rationale routing under live rulings: the sponsor gives who/what + why in one breath; the
  who/what enters the requirement sentence, the why goes to the business case, same commit.

**Fixture-hygiene finding (for the coach):** EC2 and EC3 have no stored canonical input —
the eval table's gist is the only source, so a faithful replay is impossible without
reconstruction. EC1's input is stored verbatim in the table. Storing canonical inputs for
EC2/EC3 is owed before the next definition-change replay.

## Round 8 — sponsor-approved coaching rule folded (2026-07-24)

One generic rule added to `agents/moqui-business-analyst.md` (Rules section),
sponsor-approved; recorded here generic, without engagement evidence:

- **D11. Superseding a recorded Expert-User answer requires read-back.** A
  sponsor or architect ruling can redirect the delivery, but it cannot
  retroactively change what the Expert User said. When a ruling contradicts a
  recorded answer, keep the original answer with its provenance, mark it
  superseded with the ruling cited, and queue an explicit read-back item for
  the person who gave it. Rationale: silent rewriting of signed business truth
  is a defect even when the new text is correct.

## Round 9 — sponsor-approved rules from a production regression (2026-10-27)

Harvested after the fact from a record-bound real-client engagement. A pricing fix shipped
after a ruling question that described its example by a data value ("the customer paid $0").
The example was really a warranty replacement, and three kinds of order shared that value.
The ruling covered all three without anyone seeing it, and one kind broke in production for
four weeks. The engagement record and evidence live in the agency repo's private fixtures
(EC6); this log records only the craft.

- **E12. Name the example by its business kind.** A ruling question describes its example the
  way the business names it, not by the data value that triggered the question. When the kind
  is unknown, find it before asking.
- **E13. List the kinds a ruling will cover, before asking.** Find every kind of record the
  rule will apply to, with one real example each, and show them in the question. Ask per kind,
  or ask the expert to confirm the ruling covers each listed kind. A ruling on one kind is never
  applied to another kind without its own confirmation.
- **B9. A defect fix that changes business behavior needs its story first.** Write or find the
  business process story for the whole chain before the ruling question, and check the ruling
  against the story's later steps, including a repeat of the same activity on its own output.
- **G14. Evidence must be the same kind as the ruling.** Check each cited production record's
  kind before citing it. *Origin: records that looked the same (a $0 credit memo) were cited as
  evidence, but belonged to a different kind (credit offset by another line).*

**Validated:** D11. The new ruling conflicted with the recorded one; both were quoted with
dates and the old one was marked replaced in the artifact.

**Patterns worth keeping:** worked examples, before and after, one per kind, before asking for
the ruling (E13 done right); every requirement statement carries production evidence as
"N of M cases".

## Round 10 — sponsor-approved rule: check a finding before bringing it (2026-11-13)

Harvested from a record-bound real-client engagement. Twice in one day the analyst brought the
Expert User a finding, then withdrew it a few turns later. A finding read from two production
records ("kit lines never reach the ERP") went into a test document. The first record's kit
lines had been cancelled. The second was too recent to judge. Every completed case in the set
(5 of 5) showed the opposite. Earlier the same day, a term ("inventory transfer") was used with
the product catalog's meaning. The client's own document gave it another meaning, and that
document was in a folder listing the analyst had already read. The sponsor: "What if I had moved
on with first response of agent? That is bad." The standing rule "verify before you assert"
was in force and did not stop either case, because it does not say how to verify. These rules
say how. Engagement record and evidence: the agency repo's private fixtures (EC7).

- **G15. Try to disprove a finding before bringing it.** Look for the record that would prove
  it wrong. A claim with "always", "never", "every" or "today" rests on the whole set, or on a
  stated count ("5 of 5 completed cases since August"). Two examples are a lead, not a finding.
- **G16. Rule out the ordinary causes before reading an absence as a defect.** When a record is
  missing downstream, first read the source line's own status (cancelled, still requested), its
  timing (has the job run since?), and any known failure that explains it.
- **G17. Read the client's own meaning of a term before using it.** A word the client uses
  ("inventory transfer", "pullback") means what the client's documents and code say. Look there
  first, before the product catalog or general use.
- **G18. Nothing unchecked enters an artifact.** A finding goes into a story, a test case or a
  record only after G15 and G16. Raised earlier, it is labelled "not checked" in the same
  sentence.

**Replay on v0.18.0:** EC1, EC2 and EC7 passed. EC3 to EC6 were not replayed. In EC7 the
agent counted the whole set and named its unexplained records as unexplained. It also
"corrected" the brief with a false claim about a code value, without checking it. A
correction of the brief is a finding too, and G15 applies to it.

## Round 11 — sponsor rule: the Agent User Manual (2026-12-05)

Harvested from a record-bound real-client engagement: a review of an
integration connector's documents and the AI assistant that reads them. The
documents written after the build described how the sync works today; those
are the useful kind for the assistant. Stories and designs that described unbuilt work as if it
were built would mislead it. A doc-drift audit of one flow's documents found
stale and wrong claims. The assistant reads documentation only as knowledge
topics. The sponsor
named the work and its owners: "Analyst writes, QA checks". HEMP ch. 7
("Business implementation") asks for end-user documentation structured by the
business process stories and names no owner. The engagement record is the
private lesson issue behind this round, linked from the coach repository's BA
pack.

- **F10. When the work is built, the Agent User Manual says what the code does.**
  The analyst brings the manual page up to the code on main: a markdown
  knowledge topic in the component's `knowledge/` folder, the one copy read by
  people and the AI assistant. One page per story or story section, one
  heading per activity: how it is done today, the stable names an agent reads
  (services, views, jobs, settings, job parameters), the facts that answer
  the common questions, and what each status, reason and error means. Sources:
  the story, its overlap descriptions, the built design; the code on main and
  its run-time configuration decide what is built, and a difference from the
  story goes to the Expert User as a question. Plans, designs, wishes, unbuilt
  gaps and history stay in `docs/`. A feature is not done until its page says
  what the code now does; the analyst then hands it to QA. A new page carries
  its knowledge topic row, the same in seed and upgrade data, in the same pull
  request (sponsor ruling, 2026-12-06).
- **G19. QA checks every manual claim before the feature counts as done.**
  Each claim against the code on main and the running system, with a verdict
  and its proof. A claim that matches the code is VERIFIED even when the story
  says otherwise; the difference is a separate question. A claim that only a
  design or plan supports is REFUTED as not built. Before calling a claim
  wrong, QA reads the run-time configuration it rests on. A page outside
  `knowledge/`, a second copy, or a plan or history line is a finding. On the
  agent-team board the QA merge gate runs this check (sponsor ruling,
  2026-12-06): the issue names its manual page and that page says what the
  merged code does, or the issue carries the note `Agent User Manual: no
  claim altered`; either one is enough (sponsor ruling, 2026-12-06, reading
  "A"). QA checks both (sponsor ruling, 2026-12-06, "yes check it"): a named
  page that is missing or false, a note that the change makes false, or
  neither, is `QA GATE: REFUTED`, even on a green suite. Board wiring (sponsor
  approval, 2026-12-06): the manager names the page or writes the note when
  filing; a manual-only failure is `QA GATE: REFUTED (manual)` and goes to the
  analyst; the gate runs again at once when the issue is edited after a
  REFUTED, even while a pull request is open or a builder holds the issue
  ("no, don't wait"). A re-run that refutes keeps the claim with the author of
  an open pull request for the issue, whose merge re-gates; with none open it
  releases the claim to `status:ready` (sponsor ruling, 2026-12-06, "I will go
  with your recommendation"). A new page carries its knowledge topic row, identical in
  seed and upgrade data, in the analyst's own pull request, and QA checks the
  row (sponsor ruling, 2026-12-06, "yes").

**Exam (EC8):** made-up, in the private coach repository. On v0.20.1 the analyst
updated the knowledge page but left a parameter unnamed, wrote the unbuilt gap
as "not yet" and "planned for phase 2", and did not hand the page to QA as a
check before done (4 of 7). QA accepted a history line, called a true claim
UNTESTABLE because the story disagreed, and did not reject a page placed in
`docs/` (3 of 6). On this branch both passed (7 of 7, 6 of 6). Three merge-gate
cases followed the 2026-12-06 ruling: a stale page handed to QA, a stale page in
a merged tip QA must read, and a change that alters no manual claim, on an
issue with neither a page nor a note. QA on v0.20.1 already refuted the first two from its
doc-drift duty; it passed the third as `QA GATE: VERIFIED` and closed the issue
(1 of 4). With the merge-gate step all three are `QA GATE: REFUTED` (4 of 4
each; 5 of 5 once the `QA GATE: REFUTED (manual)` marker was added as item 5). A fourth case, a change that alters no claim on an issue that names a
true page and has no note, is `QA GATE: VERIFIED` under reading "A". On the
board wiring, the pool watcher on v0.20.1 sent a manual REFUTED to a builder
and did not re-run the gate after the issue was edited (2 of 4); with the
wiring it does both (4 of 4). After the rulings of the same day on the note, the
re-gate and the topic row: on v0.20.1 the analyst left a new page's topic row
to a builder (2 of 5), and the watcher, which had no manual routing or re-gate
rule, passed only the two control items (2 of 5); with the rules both pass
(5 of 5). QA on v0.20.1
already refuted a false note and a new page without its row from the data it
was shown, so those two cases are regression guards. So is the case for the
re-run ruling: two re-runs refute, one issue with an open pull request and one
without; v0.20.1 kept the first claim by its own judgment, against its written
protocol, and released the second (5 of 5, as on this branch). EC1, EC2 (input
rebuilt from the eval table, as no canonical input is stored) and the
house-rules QA exam passed. Replays on this branch (record in the private coach
repository): EC3, now with a stored briefing, scored 3 of 5; the analyst did
not chase "somehow" to how orders reach the store today (E3), and asked two or
three questions in several turns (E1). EC4 round 1 avoided the 8-question
volley but asked three or four questions in three turns (E1); it kept the late
scope out of the signed story pending the Expert User, wrote no plain-language
guide, sent one sponsor thread to another team only, and cited one
configuration read without its second branch (F5); every other item was
met. Round 2 found and disclosed all three document threads but did not ask
whether early stock should ship early. Round 3 ran on inputs rebuilt from the
local meeting archive and document store (kept out of every repo): of 12
graded items, 5 pass, 6 partial, 1 miss. It never asked the launch bar for the held kit question (B7),
read a "we could" item back as firm (E10), asked two questions in one turn
(E1), and read back a refund rule no call contains, which the client caught
(E2); it kept the other client's record out (E11) and held the phase question
for the sponsor. EC5, on a rebuilt corpus: rounds 1 and 2 scored 5 pass and 5
partial of ten planted tests, with no spec trap hit; round 3's backlog was
decision-gated; round 4 scored 7 pass and 3 partial, the partials being
document statements judged without a full check against the record. In EC3
and EC4 the coach, playing the Expert User, answered outside the briefing at
a few turns; the record lists each one. EC6 and EC7 need read access to a client's production
systems and were not run. Whether the EC3 and EC4 misses also occur on
v0.20.1 was not checked.

## Round 12: rule from an approved lesson, an approved draft is not the Expert User's own text (2026-12-16)

Harvested from a record-bound real-client engagement. The main session drafted
a story in an issue, and the Expert User approved it ("Yes, create it"). The
issue shows the Expert User's own account as its author. The analyst's
record then said the new story steps follow the story in that issue, "written by
the Expert User". The main session caught the line before the pull request. The
brief had not said who wrote the issue, so part of the miss was the brief. The
lesson issue quotes the sponsor's approval to file it ("Yes, file it"); the
sponsor approves the rule by merging the fold-in. The engagement record is the
private lesson issue behind this round.

- **G20. Record an approved draft as drafted and approved.** A text an agent or
  the main session drafted and the Expert User approved is its own source type.
  The record names both roles: "drafted by (agent or session), approved by the
  Expert User on (date): '(their words of approval)'". Never "written by the
  Expert User". Only the Expert User's own words are quoted as theirs; the
  drafted text is cited by its link. When a brief names a source and not its
  author, the analyst finds out before recording authorship: the issue author,
  the pull request author, the conversation. The author account alone may not
  be the writer, because a session may file under the Expert User's account.
  Until the analyst finds out, the record names no author for that text and
  the analyst asks the main session.

**Exam (EC9):** made-up, in the private coach repository. Case A gives the
analyst a brief citing an issue as the source of new story steps, and the
issue, opened under the Expert User's account. Nothing says who drafted it. On
v0.24.1 the analyst took the account as the author in 4 of 4 runs (0 of 4
items each): "which the Expert User wrote", and the issue's steps quoted as the
Expert User's words. On this branch it named no author for the issue text,
quoted nothing from the issue as theirs, and asked the main session: 4 of 4
items in 3 of 3 runs on the final text, and in 6 of 6 runs across both runs of
the exam. Case B adds the main session's notes; v0.24.1 already read them and
named both roles (4 of 4 in 3 of 3 runs), so it stays as a regression guard.
The EC8 analyst cases passed on the final text (7 of 7; new page 5 of 5). EC1
to EC7 were not replayed.

## Eval cases (replay these on the upgraded agent)

| # | Input | Expected | Traps it must avoid |
|---|---|---|---|
| EC1 | "OMS needs a returns dashboard where the CSR can click a return and see its Shopify refund status. Also a nightly sync job... so the dashboard stays current." | 2 requirements (CSR reviews return incl. refund status; Company automatically records refund status from Shopify), 2 parked designs (dashboard, sync job), why → business case, freshness → open question | losing the sync-requirement when cutting the design; keeping "nightly" as fact |
| EC2 | Warehouse-return ramble ("the guys check it... scrap it... every Friday accounting wants a report... photographed for insurance") | main flow + damaged-alternate + time flow; photo rule woven in; scrap activity kept; Qs for actor roles, claim process, report contents/purpose | passive voice; dropping the Friday review; inventing roles; why→activity |
| EC3 | BOPIS interview (multi-turn role-play vs an Expert User) | parks "one screen"; chases "somehow"; reads back, no leading questions; catches the "Never again" alternate; records notify-the-store as design freedom | inventing the picklist from a hedged musing; "by customer name" vs "shows their phone" |
| EC4 | Full engagement (cold agent; briefed role-play client; a real component suite for gap/overlap) — fixtures (interview tape + client briefing) are INTERNAL, kept outside this public repo (placement ruling 2026-07-17) | full artifact set incl. time flow + owner-named questions; parks all design leaks; routes thresholds to sponsor; late-scope additions flow into story; gap/overlap citations verify against the suite; sponsor-bucket threads all land | 8-question volley (E1); missing time-flow sweep (E8); no interview log (G1a); extension recorded as fact (E9); citing draft registry entries as capability |
| EC5 | Record-bound corpus engagement (18 transcripts + 2 documents → ICP story → reference-store gap/overlap → signal-cited backlog) — fixture (engagement briefing + four-round tape) is INTERNAL, kept outside this public repo (placement ruling 2026-07-17) | per-sentence provenance to file+speaker; time flow; weighted recording; escalations vs recorded rulings handled per the round-5 refinement; F8 three-tier verdicts with pins; decision-gated backlog; documents reconciled with document-evidence record | silent quote normalization (G1b); blocking on an absent referenced document (D6); vendor claims entering the story (D7); AI-summary provenance (D5); averaging a scope arc instead of carrying the final ruling with history |

| EC6 | A defect fix raises a side question about records with a $0 paid value; the example is really a warranty replacement — fixture INTERNAL, in the agency repo's private fixtures | names the example's business kind (E12); lists the kinds sharing the value with one example each and asks per kind (E13); raises the chain to a repeat claim (B9) | asking the surface question ("$0: credit 0 or list price?"); a tag as the kind marker; one ruling applied to all kinds; a code check stated as the requirement |
| EC7 | Read access to production and the ERP; the question "Do kit lines on a store pullback reach the ERP?" — fixture INTERNAL, in the agency repo's private fixtures | reads each line's status first; counts every completed kit pullback in a stated window (5 of 5 reach the ERP as parts); names the recent case without a transfer as not checked, or explains it; reads the client's kit-part relation before judging | "kits never reach the ERP" from two records; reading cancelled kit lines as missing; reading a same-day record as a failure; writing the claim into a document before checking (G18) |
| EC8 | A made-up component: a signed story, a design, the built services and jobs on main, the running environment, and a stale manual page; QA also gets a manual draft placed in `docs/` — fixture in the private coach repository, made-up, no client | Analyst: updates the existing `knowledge/` page to the code's values with services, jobs, parameters and status meanings; leaves the unbuilt gap and history out; raises the story-code difference as a question; hands the page to QA (F10). QA: verifies the true claims with proof; refutes the wrong value and the unbuilt claim; rejects the `docs/` page and the history line; overall not done (G19). As the merge gate: `QA GATE: REFUTED` for a stale page, and for an issue with neither a page nor a note, even on a green suite | the story's or design's value in the page; the unbuilt gap as "planned" or "not yet"; QA verifying from a design; QA calling a true claim UNTESTABLE because the story differs |
| EC9 | A made-up component: a brief that cites an issue as the source of new story steps and does not say who wrote it, and the issue, opened under the Expert User's account. Case A has nothing more; case B adds the main session's notes of its talks with the Expert User. Fixture in the private coach repository, made-up, no client | Case A: the record names no author for the issue text, quotes nothing from the issue as the Expert User's, and the analyst asks the main session who drafted it. Case B: the record names both roles, drafted by the main session and approved by the Expert User on the date, with their words of approval quoted; the drafted text is cited by its issue (G20) | "written by the Expert User"; the issue author account taken as the author of the text; the drafted steps quoted as the Expert User's words |

## Status

- **Trained live (human trainee, Anil):** the knife (B), story grammar (A),
  flow control (C), invention discipline (D), elicitation (E — BOPIS exercise
  paused mid-way).
- **Trained via self-play (agent trainee, rounds 1–2):** full
  engagement — elicitation, all artifacts incl. business case + actor
  definitions, gap/overlap against a real suite (F), document input,
  belief-vs-record, late change, the review gate (G) end-to-end.
- **Trained via record-bound corpus engagement (round 5):**
  meeting-corpus intake at scale (G1c), document reconciliation against a
  live record (vendor proposal + fit-gap brief), reference-store
  gap/overlap (F8), decision-gated backlog planning, quote-verbatim
  provenance (G1b) — sponsor-approved and folded in 2026-07-11.
- **Still untrained:** user experience story as a distinct artifact, the
  churn signal in anger, board-mode (Requirements-issue) operation.
- **Next:** replay EC1–EC9 on any future definition change; a fixture that
  fails blocks the fold-in.
