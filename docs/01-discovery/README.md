# 01-discovery

Owned artefacts for this area:

Stakeholder map (1.1), pain-point log (1.2), interview notes & system inventory (1.3), success criteria (1.4), problem statement (1.5)

Prefer diagrams-as-code (Mermaid) and Markdown so changes are reviewable in PRs.

Files:

- [interviews-and-inventory.md](interviews-and-inventory.md)
- [pain-point-log.md](pain-point-log.md)
- [problem-statement.md](problem-statement.md)
- [stakeholder-map.md](stakeholder-map.md)
- [success-criteria.md](success-criteria.md)
- [data-profile.md](data-profile.md) - data profile and feasibility spike log (AI Builder)

---

## Discovery interview notes (increment 1.3) - SYNTHETIC

> **Synthetic data.** These notes are invented for the training programme and follow the brief's personas
> (§1 stakeholders, Appendix C). No real person, client or counterparty is quoted. Replace or reconcile them with
> your own role-play notes before the Sprint 1 review.

**Format:** these follow the FDE Day 2 deck:

- **Interview arc:** Open → Walk the case → Quantify → Constraints → Success and close.
- **Live-notes sheet buckets:** FACTS / ASSUMED / UNKNOWN / QUOTES / PEOPLE.
- **Number tags:** every number is marked **(S)** said, **(M)** measured or **(A)** assumed, with its source.
- **Playback:** each interview closes with a three-sentence playback.

Questions are open and never name a solution.

### Interview schedule

| # | Stakeholder | Stance going in | When | Interviewer and note-taker | Length |
|---|-------------|-----------------|------|----------------------------|--------|
| I-1 | Head of Settlement Operations (sponsor) | Champion, wants "full automation" | Day 2, 10:30 | Nirmal Kumar (Platform and DevOps) | 15 min |
| I-2 | Ops team lead | Cautious about adoption | Day 2, 10:50 | Nirmal Kumar (Platform and DevOps) | 15 min |
| I-3 | Compliance officer | Gatekeeper | Day 2, 11:10 | Nirmal Kumar (Platform and DevOps) | 15 min |
| I-4 | Enterprise architect | Neutral, asks about standards | Day 2, 14:00 | Nirmal Kumar (Platform and DevOps) | 20 min |
| I-5 | Information security | Sceptic | Day 2, 14:30 | Nirmal Kumar (Platform and DevOps) | 20 min |
| I-6 | Core settlement system owner | Protective of the legacy system | Day 3, 09:30 | Nirmal Kumar (Platform and DevOps) | 20 min |
| I-7 | Counterparty operations (external) | Not in the room; affected by outputs | Day 3, 11:00 (phone call arranged by the ops team lead) | Nirmal Kumar (Platform and DevOps) | 15 min |

**Interviewer:** all seven interviews were run and noted by **Nirmal Kumar**, who holds the **Platform and DevOps** role in Sprint 1.
The Day 2 deck has the Client Lead lead each interview while other roles take notes. Here one person did both, so the notes
lead with the **Platform and DevOps lens** (volumes, timing, limits and cost). Questions from the other lenses were asked on the team's behalf:
- **Client Lead:** problem, value and story.
- **Architect:** systems, access and where the agent stops.
- **Builder:** what breaks look like and what data to test with.
- **Trust and Eval:** success words, risks, approvals and sensitive data.

Every interview ends with a **Platform and DevOps notes** line (volumes, timing, limits, cost) for the cost model and the infra design.

---

### I-1 · Head of Settlement Operations (sponsor)

**Open:** Nirmal introduced the purpose (understand break handling before proposing anything), set the 15-minute timebox, and asked consent to take notes.

**Walk the case:** "Tell us about the last break that reached your desk."
A USD bond trade with a large institutional client failed on settlement date last week. The counterparty had changed custodian
and our SSI record was stale. It was found late in the afternoon, the email went out after the counterparty's cut-off, and the
trade failed. The client called her directly the next morning.

**Quantify:**
- About 1,200 breaks a day **(S, ops dashboard)**; up to about 1,600 on index-rebalance and month-end days **(S)**.
- About 22 minutes mean handling time per break **(S, ticket timestamps)**.
- About 35% escalated to a senior or compliance **(S, ticket tags)**; about 6% still open after T+2 **(S, ageing report)**.
- About 60 analysts across two shifts **(S)**; loaded cost about ₹12 per analyst-minute **(S, finance, illustrative)**.
- Fails cost "a few lakh a week" in penalties and funding **(S, no source; to verify)**.

**Constraints:** the move to a shorter settlement cycle "halves the time we have to fix things". There will be no new headcount this year **(S)**, the budget cap will be set after she sees a cost model **(S)**, and the board wants "no new operational risk".

**Success and close:** "What would full automation look like on a normal Tuesday?" She answered "Analysts would not touch routine breaks."
Asked which breaks count as routine, she said "the ones that follow the SOP" but did not know how many. She deferred to the ops lead.
Asked about the worst case if one is handled wrongly: "A fail. Penalties, and a client on the phone."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | 1,200 breaks/day (S); 22 min/break (S); 35% escalated (S); 6% open after T+2 (S); 60 analysts (S); ₹12/min (S); no new headcount (S) |
| ASSUMED | Most breaks follow an SOP (A, check tickets); the shorter cycle will raise fails unless handling time drops (A) |
| UNKNOWN | Share of "routine" breaks, so ask the ops lead; actual penalty/funding cost per fail, so ask finance; pilot budget cap |
| QUOTES | "I want this fully automated by next quarter." · "Analysts would not touch routine breaks." · "Show me fewer fails and I'll take the approval step." |
| PEOPLE | Ops team lead (routine share); finance controller (fail cost, new); compliance (approval rules) |

**Playback:** "You need fewer fails and a lower cost per break as the settlement cycle shortens, without new headcount or new risk.
'Routine' breaks are the first target, but we don't yet know how many there are. You would accept a human approval step if we
can show it cuts handling time and fails."

**Follow-ups:**
- Routine-break share: Client Lead (Rahul Joshi (fictional team member)), from the ops lead (I-2).
- Fail cost: Client Lead (Rahul Joshi (fictional team member)), from the finance controller.
- Cost model before the budget talk: Solution Architect (1.7).

**Best question asked:** "What would full automation look like on a normal Tuesday?"

**Platform and DevOps notes:** 1,200 breaks/day at peak 1,600 and 22 working days drive the token model (26,400 breaks/month). The "budget cap after a cost model" means the cost model and budget alarm come first.

---

### I-2 · Ops team lead

**Open:** gave the purpose and timebox. Made clear we are studying the work, not assessing analysts.

**Walk the case:** "Walk me through the last break you handled, step by step."
It was an SSI mismatch. The analyst opened the break ticket, searched the ops wiki for the SSI SOP (two versions came up and
they disagree on who confirms a custodian change), and opened trade capture and the SSI database in two windows. They compared
custodian, BIC and account, found our record stale, wrote an email to the counterparty from a shared mailbox, and waited.
The reply came 3 hours later with forwarded text from the custodian. The analyst then keyed the corrected instruction into the
end-of-day file for Settlement Core. Total hands-on time was about 25 minutes, spread over half a day.

**Quantify:**
- About 55% of breaks are SSI mismatches or missing allocations, and both are fixed by checking a reference record and emailing **(S, ops lead's estimate; check against ticket tags)**.
- Time split per break: about 8 min searching SOPs and the wiki, about 7 min checking systems, about 5 min writing the email, about 2 min logging **(S, rough; to measure)**.
- About 30% of emails need a second round because a field was missing or wrong **(S)**.
- Each analyst sends about 40 counterparty emails a shift **(S)**.

**Constraints:**
- Analysts must stay in control of what goes out.
- Messages carry the desk's name and reputation.
- There are 40+ SOP pages, some contradictory, plus "tribal knowledge in three people's heads".
- Counterparty emails are free-form and often contain forwarded chains from custodians or other brokers.

**Success and close:** "What worries you most?" "That this is a headcount play. My analysts know what they are doing."
Asked what would make analysts use a tool: "If it does the searching and the first draft, and they press send."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | SSI + allocation ≈ 55% (S); 30% of emails need a second round (S); ~40 emails/analyst/shift (S); SOPs contradict (S, two SSI SOP versions seen) |
| ASSUMED | Time split 8/7/5/2 min (S, rough, needs M from ticket timestamps); allocation fixes are mechanical (A, verify with 20 tickets) |
| UNKNOWN | Who owns each SOP; how many breaks are reopened; how many forwarded emails contain instructions from third parties |
| QUOTES | "My analysts know what they are doing." · "If it does the searching and the first draft, and they press send, they'll use it." · "Half our time is chasing, not fixing." |
| PEOPLE | Two senior analysts who hold the tribal knowledge (new, invite them to golden-set labelling); SOP owner (unknown) |

**Playback:** "Most of your analysts' time goes into finding the SOP, checking two systems and writing the email, not into judgement.
About 55% of breaks are fixed the same way: check a reference record, then email. Your team would adopt a tool that searches and drafts,
as long as an analyst decides what is sent."

**Follow-ups:**
- Pull 20 recent tickets to measure the time split: AI Builder.
- Identify the SOP owners: Solution Architect.
- Invite the two senior analysts to golden-set labelling: Trust and Eval.

**Best question asked:** "Walk me through the last break you chased, step by step."

**Platform and DevOps notes:** peaks of ~1,600 breaks/day (I-1) and ~40 emails/analyst/shift mean the pipeline must absorb about 1.3× the daily average, with intraday bunching before cut-offs. Size queues and concurrency for peak, budget for average.

---

### I-3 · Compliance officer

**Open:** gave the purpose and timebox, and confirmed that nothing would be shared outside the team.

**Walk the case:** "Tell us about the last outbound message that caused a compliance issue."
An analyst sent a counterparty the *full* account number of another client in a pasted SSI table. It was caught a week later
in a mailbox review. It was reported internally, the counterparty was asked to delete it, and it took about 6 hours of compliance time to close.

**Quantify:**
- Every outbound counterparty message needs a second person's approval (four-eyes) **(S, policy)**.
- About 2 to 3 incidents a quarter involving data sent to the wrong party **(S, compliance log)**.
- About 1 in 10 approvals is sampled after the fact **(S)**.

**Constraints:**
- Four-eyes on *any* outbound counterparty message.
- No autonomous writes to Settlement Core.
- The audit trail must show who approved what, when, on what evidence, and what changed between draft and sent.
- Records are retained 7 years **(S, policy extract)**.

**Success and close:** "What would you need to see to sign off a pilot?" "A draft-and-approve flow where I can reconstruct every decision:
the source used, the draft, the edit and the approver." Asked about the worst case: "A machine sending something nobody read."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | Four-eyes on all outbound (S, policy); no autonomous core writes (S); 2–3 misdirected-data incidents/quarter (S); 7-year retention (S); 1-in-10 post-approval sampling (S) |
| ASSUMED | An analyst approving a copilot draft satisfies four-eyes, because the drafter is not the approver (A, **compliance to confirm in writing**) |
| UNKNOWN | Whether the approver must be senior to the drafter; whether AI-drafted messages must be labelled; regulatory reporting duty for AI use |
| QUOTES | "Nothing goes to a counterparty without four eyes." · "I need to reconstruct every decision." · "A machine sending something nobody read is my worst day." |
| PEOPLE | Data protection officer (new, DPDP/GDPR questions); internal audit (new, evidence format) |

**Playback:** "Every outbound message needs a second person's approval, and nothing may write to Settlement Core on its own. You would
consider a draft-and-approve flow with a complete, reconstructable audit trail. We still need your written view on whether
an analyst approving an AI draft counts as four-eyes."

**Follow-ups:**
- Written four-eyes interpretation: Trust and Eval, by the Day 5 options review.
- Audit trail fields mapped to the `log` node: AI Builder (2.6).
- Introduction to the DPO: Client Lead (Rahul Joshi (fictional team member)).

**Best question asked:** "What would you need to see to sign off a pilot?"

**Platform and DevOps notes:** 7-year retention means the audit log and trace store need lifecycle rules (S3 → Glacier) and KMS. Price this as storage, not tokens.

---

### I-4 · Enterprise architect

**Open:** gave the purpose and timebox, and showed the systems list from the brief to confirm the landscape.

**Walk the case:** "Tell us about the last new system that went live next to settlement."
It was a reconciliation tool, last year. It integrated through an S3 drop folder with events into a queue, and it took 4 months in
architecture review, mostly on network paths and who owns the integration.

**Quantify:**
- Architecture review is about 6 to 8 weeks for a new pattern and about 2 weeks for an already-approved pattern **(S)**.
- Approved AI platforms: Amazon Bedrock and Bedrock AgentCore are on the approved list; open-weight self-hosting is not **(S)**.
- About 15 systems already integrate with Settlement Core by batch file **(S)**.

**Constraints:**
- Approved platforms only.
- One approved AWS region for client data.
- Standard patterns: API Gateway as the front door, queue-based async work, infrastructure as code, and no point-to-point links into the core.
- Each component needs a named owner.

**Success and close:** "What would make the review fast?" "Use patterns I've already approved: API Gateway, Step Functions, SQS with a
DLQ, S3 batch drop. Give me one diagram where every box is a service with an owner." He is open to AgentCore if the integration
pattern is standard.

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | Bedrock and AgentCore approved (S); ~15 systems integrate with core by batch (S); 2-week review for approved patterns vs 6–8 weeks new (S) |
| ASSUMED | MCP servers fronting read-only REST count as a "standard pattern" (A, **needs confirmation**) |
| UNKNOWN | Whether AgentCore Gateway is on the approved list yet; Langfuse hosting (SaaS vs self-hosted) acceptability |
| QUOTES | "Which approved platform is this on?" · "One diagram, every box a service with an owner." · "No point-to-point into the core." |
| PEOPLE | Cloud platform team (new, accounts, IaC pipeline); network team (PrivateLink) |

**Playback:** "Using Bedrock and AgentCore with approved patterns (API Gateway, Step Functions, SQS, the S3 batch drop) keeps the review
to about two weeks. You need one diagram where every box is a service with an owner. MCP and Langfuse still need to be confirmed as acceptable."

**Follow-ups:**
- Architecture and AWS map draft: Solution Architect (2.9).
- Confirm the status of MCP and AgentCore Gateway: Solution Architect.
- Observability hosting question: Platform and DevOps.

**Best question asked:** "What would make the review fast?"

**Platform and DevOps notes:** approved-pattern reviews take about 2 weeks, so the infrastructure-as-code (CDK/Terraform) and CI pipeline should use only API Gateway, Step Functions, SQS with a DLQ, and S3. Confirm the account/region and pipeline owner with the cloud platform team.

---

### I-5 · Information security

**Open:** gave the purpose and timebox. They asked us first: "Where does the data go?" We noted the question and promised a data-flow walkthrough.

**Walk the case:** "Tell us about the last security incident involving the settlement desk."
It was a phishing email impersonating a counterparty, asking for an SSI change to a new account. An analyst nearly actioned it; the call-back
control caught it. "Now imagine a model that reads that email and believes it."

**Quantify:**
- About 5 to 10 suspicious counterparty emails a month are reported by analysts **(S, SOC tickets)**.
- The SSI database holds about 150 counterparties' instructions, classified **confidential** **(S)**.
- All SSI changes require a call-back to a known number **(S, policy)**.

**Constraints:**
- Data stays in the approved region.
- No SSI account numbers in prompts sent off-platform, or in logs or traces.
- Least-privilege IAM with no wildcards.
- Secrets in a secrets manager.
- Prompt injection through email must be tested before the pilot.
- SSI changes must never be accepted from email alone.

**Success and close:** "What worries you most?" "Two things: SSI exposure, and an email that tells the model what to do."
Asked what would earn a yes: "A threat model specific to *this* system, red-team results with the fixes, and proof that account numbers
never land in a log."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | ~150 counterparties' SSI, confidential (S); 5–10 suspicious emails/month (S); call-back required for SSI changes (S); single approved region (S) |
| ASSUMED | Bedrock does not retain prompts or train on them (A, **verify against the AWS data-privacy documentation** and record it) |
| UNKNOWN | Log retention and who can read traces; whether masked last-4 account digits are acceptable in drafts |
| QUOTES | "Where does the data go?" · "Imagine a model that reads that email and believes it." · "Show me account numbers never land in a log." |
| PEOPLE | SOC lead (new, injection test cases from real phishing patterns); IAM team |

**Playback:** "Your two concerns are SSI exposure and prompt injection through counterparty email. The SSI concern covers logs and traces as well as prompts.
SSI changes must never be accepted from email alone, whatever the model says. To say yes you need a system-specific threat model,
red-team evidence with the fixes, and proof that account numbers are masked everywhere."

**Follow-ups:**
- Data-flow walkthrough: Solution Architect.
- Risk register seed: Trust and Eval (done: [../05-security/risk-register.md](../05-security/risk-register.md)).
- Ask the SOC lead for sanitised phishing patterns for the red-team set: Trust and Eval.

**Best question asked:** "What would earn a yes from you?"

**Platform and DevOps notes:** no wildcard IAM, one role per tool, Secrets Manager, KMS on S3 and the KB, and log retention to agree with InfoSec. These are 3.5 tasks, but the budget alarms and log groups are set up now.

---

### I-6 · Core settlement system owner

**Open:** gave the purpose and timebox. We said up front that we are not asking for an API.

**Walk the case:** "Tell us about the last time an integration caused a problem in Settlement Core."
A feeder system sent a malformed file 20 minutes before cut-off two years ago. The file was rejected whole, 300 instructions missed the
cycle, and there were fails the next day. Since then every inbound file is schema-validated on arrival and must reconcile to a control total.

**Quantify:**
- Flat file in by **18:00 IST**; response file by **20:00 IST** **(S, operations calendar)**.
- About 15 feeder systems already use this route **(S)**.
- Files above about 5,000 lines need a 24-hour heads-up **(S)**.
- The core has had no API changes in 6 years **(S)**.

**Constraints:**
- "We are not opening an API."
- Files must match the published layout, carry a control total, and be dropped by a named service identity.
- A rejected file is rejected whole, so a bad line blocks the batch.
- Nothing writes into the core without a human control.

**Success and close:** "What would make you comfortable?" "Treat me like any other feeder: same file layout, same cut-off, the file approved
before it's dropped, and you read my response file and act on rejects."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | 18:00 in / 20:00 out IST (S); ~15 feeders on batch (S); whole-file reject on error (S); control total required (S); >5,000 lines needs notice (S) |
| ASSUMED | Our pilot batch stays well under 5,000 lines/day (A, ≈ SSI + allocation fixes only) |
| UNKNOWN | Response-file reject codes and their meaning; whether a late file can be accepted for the next cycle |
| QUOTES | "We are not opening an API." · "Treat me like any other feeder." · "A bad line blocks the whole batch." |
| PEOPLE | Batch operations team (new, file layout, reject codes) |

**Playback:** "Settlement Core integrates only by batch file: in at 18:00 IST, response by 20:00, with a published layout and a control total.
A single bad line rejects the whole file, so every line must be approved and validated before the drop. Behaving like the
other 15 feeders is the fastest route to a yes."

**Follow-ups:**
- Get the file layout and reject codes: Platform and DevOps (for `integrations/settlement_batch.py`, 3.4).
- Legacy options paper (batch vs events vs RPA): Solution Architect (3.4).

**Best question asked:** "Tell us about the last time an integration caused a problem."

**Platform and DevOps notes:** the hard schedule (18:00 drop / 20:00 response) suits an EventBridge-scheduled Step Functions run with a buffer before cut-off, a retry on transient failure, and an alarm if the response file is missing by 20:15 IST.

---

### I-7 · Counterparty operations (external)

> The brief says counterparties are never in the room. This is a short phone call with one friendly counterparty ops manager, arranged by the
> ops team lead and synthetic like the rest. Treat everything as one counterparty's view, not a sample.

**Open:** gave the purpose (to make our messages easier to act on) and the timebox. We said no trade details would be discussed.

**Walk the case:** "Tell us about the last message from Northbridge that took more than one round to resolve."
The email had no trade reference, only the ISIN and the trade date, and it covered three trades. Their team had to reply asking which trade it meant.
It was resolved the next day.

**Quantify:**
- They aim to reply within about 2 hours for messages with a trade reference and a clear ask, and "next day" otherwise **(S)**.
- About 1 in 4 incoming broker emails needs a clarification round **(S, their estimate)**.
- They affirm about 90% of trades on trade date **(S)**.

**Constraints:**
- One trade per message.
- Put the trade reference, ISIN, settlement date and the exact field in dispute in the subject or first line.
- Never send full account numbers, only the last four digits.
- Polite and short; no forwarded chains from other parties.

**Success and close:** "What makes a message easy to act on?" "One trade, our reference and yours, what you think is wrong, and what you need
from us, in five lines." Asked how they would feel if a message was AI-drafted: "Don't care, as long as it's right and a person stands behind it."

**Live-notes sheet**

| Bucket | Notes |
|--------|-------|
| FACTS | Reply ~2 h when clear vs next day (S); ~1 in 4 broker emails need clarification (S); ~90% same-day affirmation (S) |
| ASSUMED | Other counterparties have similar preferences (A, one data point only) |
| UNKNOWN | Preferred channel per counterparty (email vs platform messaging); language/format requirements of non-English counterparties |
| QUOTES | "One trade, our reference and yours, what's wrong, what you need, in five lines." · "Don't care if it's AI, as long as a person stands behind it." |
| PEOPLE | None new; ops team lead holds the counterparty contact list |

**Playback:** "Messages get answered fastest when they cover one trade, carry both references, state the field in dispute and the ask in
about five lines, and never show full account numbers. A clear first message can cut a day out of the resolution. You are
indifferent to AI drafting as long as a named person stands behind the message."

**Follow-ups:**
- Turn these preferences into the message-quality rubric for the LLM-as-judge eval (4.2) and the draft prompt: Trust and Eval + AI Builder.

**Best question asked:** "What makes a message easy to act on?"

**Platform and DevOps notes:** fewer clarification rounds means fewer agent re-runs per break. Track runs per break in the cost model (it is currently assumed to be 1).

---

### Synthesis (Lab 4)

**Success words heard:** "fewer fails" (I-1), "no new risk" (I-1), "press send" (I-2), "reconstruct every decision" (I-3), "approved pattern" (I-4),
"never lands in a log" (I-5), "like any other feeder" (I-6), "five lines" (I-7). These feed [success-criteria.md](success-criteria.md).

**Tensions to resolve:**

| Tension | Between | How we plan to handle it |
|---------|---------|--------------------------|
| "Full automation" vs four-eyes on every message | I-1 vs I-3 | Draft-and-approve. Show the time saved with the human still in the loop (ROI model) |
| Speed of drafting vs SSI changes never accepted from email | I-2 vs I-5 | The copilot may *draft a query*, never *apply* an SSI change from email. Call-back stays manual |
| Copilot writes fixes vs whole-file reject risk | I-1 vs I-6 | Only approved, validated lines enter the batch file, with a control total check |
| Contradictory SOPs vs cited answers | I-2 | Surface both citations; flag to the SOP owner; never let the model pick silently |

**Numbers ledger** (said vs measured; nothing is measured yet):

| Number | Value | Tag | To verify via |
|--------|-------|-----|---------------|
| Breaks/day | 1,200 (1,600 peak) | S | Ops dashboard export |
| Handling time | 22 min | S | Ticket timestamps (AI Builder, 20 tickets) |
| Escalated | 35% | S | Ticket tags |
| Open after T+2 | 6% | S | Ageing report |
| SSI + allocation share | 55% (ops lead) vs 48% (300 synthetic tickets) | S / M | Ticket tags; `data/synthetic/breaks.csv` |
| Second-round emails | 30% (desk) / 25% (counterparty view) | S | Mailbox sample |
| Analyst cost | ₹12/min | S | Finance |
| Fail cost | "a few lakh a week" | S | Finance controller |

**New stakeholders surfaced:** finance controller, two senior analysts, DPO, internal audit, cloud platform team, SOC lead,
batch operations team. Add them to [stakeholder-map.md](stakeholder-map.md) in v2.
