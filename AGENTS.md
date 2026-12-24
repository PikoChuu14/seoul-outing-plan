# AGENTS.md — Seoul Outing Plan

These standing rules apply to every Codex chat and agent working in this repository.

## Goal and source of truth

Build a low-cost, cross-platform Seoul outing planner that discovers pop-ups and other events automatically, then presents them on a map and in a list. Organizer outreach and mandatory user submissions are not dependencies.

Read `README.md` for the project vision and [`docs/HANDOFF.md`](docs/HANDOFF.md) for the current integration contract, known limitations, and changes. Read that handoff at the start of a task and before changing an integration boundary. Do not assume the handoff is newer than the code: verify the relevant branch/commit and report discrepancies. Do not copy entire chat transcripts.

## Parallel work and ownership

| Workstream | Owns | Does not change without coordination |
| --- | --- | --- |
| Discovery engine / backend | `seoul_events.py`, `EVENT_IMPORT.md`, root `tests/`, root `output/` (untracked), future `backend/` and discovery/API/database code | `mobile/` |
| Mobile frontend | `mobile/`, including Expo app, UI, location/map services, event adapter, local synthetic fixtures, frontend-specific tests, configuration and documentation | Discovery engine, root Python tests, backend/API/database code |
| Shared | Root `AGENTS.md`, `docs/HANDOFF.md`, root README, shared contracts and root infrastructure/configuration | Coordinate edits first; keep shared changes small and avoid overlapping edits |

- Use separate Git branches and separate local worktrees/checkouts for concurrent chats. Do not switch branches in a checkout another chat is using.
- The existing discovery branch is `feat/seoul-event-import` (draft PR #1); preserve it. Use `feat/mobile-map` for the initial mobile work (or a unique related branch if already in use).
- At task start, run `git status --short --branch`, `git remote -v`, and `git fetch origin` when networking is available. Read the checked-out `AGENTS.md` and handoff. Integrate the latest `origin/main` safely on the feature branch when clean. If there are uncommitted changes, divergent history or shared-file conflicts, stop and coordinate rather than discarding or overwriting work.
- Never force-push, reset another worktree, merge another agent's PR, or commit/push unrelated changes. Keep commits focused. Do not merge to `main` without the user's review/approval; small shared coordination-doc commits may be placed there when explicitly requested.
- Inspect existing files before scaffolding. Do not create a second implementation of the same subsystem. Do not assume another chat's local/unpushed work is accessible.
- End each work session with a concise report: branch/commit or PR, files changed, commands/tests run, limitations, and next step. Mark planned work as planned.

## Integration and handoffs

- The discovery/backend stream owns the published event payload and API; the mobile stream owns its consumer adapter and presentation. Keep transport/provider-specific code behind small interfaces.
- Keep `docs/HANDOFF.md` the single shared handoff. When a producer or consumer changes an API, event fields, coordinate semantics, commands, or other cross-stream dependency, update the relevant contract and add a short dated delta with the affected files, branch/commit, old/new shape, migration/consumer action and status. Avoid routine progress notes and full transcripts.
- For breaking changes, coordinate before implementing; prefer additive, backwards-compatible fields. Keep a representative sanitized/synthetic payload and contract tests where practical. If the other chat cannot yet access a newly committed or local change, paste only the relevant delta **on demand**. No constant transcript syncing.
- Do not invent unavailable backend endpoints, coordinates, costs, opening hours, or supposedly live events. Distinguish implemented, proposed, mock, and verified data. The mobile app must operate against synthetic fixtures until a real feed is ready.
- Keep source attribution and original event link. Treat date-only event ranges as inclusive in Asia/Seoul; do not invent hours. Unknown values stay unknown.

## Commands and validation

From repository root (discovery commands require the discovery code to be present on the checked-out branch):

```sh
python3 seoul_events.py --input tests/fixtures/seoul_sample.json --as-of 2026-12-23
python3 -m unittest discover -s tests -v
```

For mobile after scaffolding, use a single npm lockfile inside `mobile/`:

```sh
cd mobile
npm ci                 # after package-lock.json exists; npm install for initial setup
npm run typecheck      # establish a stable TypeScript check script
npm test               # establish a non-interactive test script when adding tests
npx expo start
```

Only run scripts that exist; implement/document missing scripts rather than reporting a pass. Record the actual map-provider setup, Expo SDK, dev-build vs Expo Go requirements, and device/simulator commands in `mobile/README.md`. Test offline where possible. Never pretend a live network, device or API check was performed.

## Engineering conventions

- Frontend: React Native + Expo, TypeScript, a small data adapter, reusable components, accessibility labels, safe-area handling, loading/empty/error and permission-denied states. Use an original map-first visual design (familiar interactions, not a proprietary UI clone).
- Discovery: Python; retain existing convention and standard-library prototype unless changes are justified. Keep raw source ingestion, normalized data and presentation separate.
- Keep dependency additions intentional; verify current provider documentation, Korea map coverage, licensing, platform compatibility and quotas before selecting a map/geocoding service. Do not enable billing or use paid services without the user's approval. Design for a replaceable provider.
- WGS84 latitude/longitude in decimal degrees; never swap axes. A pin or distance requires validated coordinates. Events lacking valid coordinates remain listable and visibly unlocated. Do not silently use a district/venue centroid or repeated raw source coordinates.
- Request foreground location permission contextually; display a live user marker and recenter affordance when granted, and a Seoul overview fallback if denied/unavailable. Keep precise location on device by default; do not store or transmit it without explicit need and user consent. No background tracking in the MVP.
- Never commit credentials, production keys, private location, raw API dumps, or generated artifacts. Use local env files and non-secret examples; any client-visible provider key must be restricted as documented. Preserve attribution and respect source/map terms.
