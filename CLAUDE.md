# Project instructions: Settlement Desk Copilot (FDE Group 10)

## Source of truth

For **every** project task, refer to the project brief first:
`docs/00-program/Evolving_Project_Settlement_Desk_Copilot.pdf`. All program PDFs live in `docs/00-program/` only; don't add copies elsewhere.

- Increments, acceptance criteria, sprint exit gates and role deliverables come from the brief
  (§2 sprint map, §3 "Who owns what", sprint pages, §4 engineering conventions, Appendix A/B).
- Day decks in `docs/00-program/` add detail on *how*. If a deck and the brief disagree, follow the brief and flag it.
- Appendix C is facilitator-only. Its facts may appear in synthetic role-play notes, but they must be labelled synthetic.

## Team context

- The user is **Nirmal Kumar (M4)**, **Platform and DevOps** in Sprint 1. All other seats are Not available.
  Credit Solution Architect (M2) and Trust and Eval (M5) work to the role and seat, not to a person, except the options matrix,
  ADR-001, cost model, success criteria and baseline, risk register and data-sensitivity inventory, which Nirmal drafted as cover (inputs from the sponsor interview, I-1). The rotation is in `README.md`.
- Client Lead (M1) is **Rahul Joshi (fictional team member)**. Always label him as a fictional team member. Nirmal drafted the Client Lead
  deliverables as cover; Rahul Joshi is the Client Lead reviewer and readout presenter.
- AI Builder has no available owner in Sprint 1: flag, don't assign.
- Sprint 1 Platform and DevOps deliverables (brief §3): repo and CI skeleton; budgets and cost alarms.

## Conventions (brief §4)

- Folder layout: `docs/01-discovery … 07-runbook`, `data/`, `backend/src/sdc/…`, `infra/`, `evals/`, `.github/workflows/`.
- Small PRs, one per increment, reviewed by someone in a different role. Disclose AI-assisted commits.
- No real client data, secrets or model keys in the repo, notebooks or logs. Data stays in the approved region.
- Mark every number as said (S), measured (M) or assumed (A), with its source.
- Generated content: `make data` (synthetic pack + success-criteria baseline), `make value-model` (cost tables in
  `docs/03-options/README.md` and baseline/ROI tables in `docs/02-value/README.md`). Edit the scripts' inputs, not the tables
  between `<!-- cost-model:… -->` / `<!-- value:… -->` markers. Rebuild the readout deck with
  `uv run --with python-pptx python docs/03-options/readout/build_deck.py` when the headline numbers change.
- Run `make check` before committing. PRs that change prompts or retrieval report eval before and after.
