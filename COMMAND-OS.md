# HOLOVERSE Command OS / Operations guide

## Publish
The static portal lives in `docs/`. After the profile PR is merged, enable Pages in this repository's Settings → Pages → Deploy from a branch → master → /docs. The intended URL is https://rodorin-lab.github.io/rodorin-lab/ (verify after deployment). Existing user-site repository is untouched.

## Public data contract
- `docs/agents.json`: owner-approved public role descriptions and dated reports, not real-time agent state.
- `profile-data/lab-benchmarks.json`: measured owner-reported inference results. Preserve methodology, hardware, units and model details; do not invent results.
- `docs/benchmarks.json`: generated copy for the browser portal.
- No passwords, API keys, private repository names, internal addresses, prompts, personal records or machine logs in these files.

The portal fetches public GitHub repositories directly in the visitor's browser and falls back to curated projects if the API is unavailable. It can load the two public JSON files when hosted. The terminal is a local command simulation and cannot access a real shell. The pet is a game simulation with localStorage persistence, not an AI model or conscious being. Clearing site storage resets the pet.

## Automation
`python3 scripts/refresh_profile.py --check` validates SVGs, JSON, public repository filtering, JavaScript syntax and relative README links (Python 3 and Node.js required).
`python3 scripts/refresh_profile.py` regenerates public cards and preserves the previous radar on API failure.
The profile workflow validates PRs and attempts a daily refresh at 03:17 UTC (12:17 JST), or on manual dispatch. Schedule timing is not guaranteed. Default-branch write permission and Actions must be enabled. Commits made by the Actions token do not trigger branch-based Pages builds; the portal uses live public GitHub data, and manual changes to agent/benchmark JSON trigger a Pages build. To publish newly generated benchmark JSON immediately, run a Pages build or commit the generated file manually if needed.

## Commands
`help`, `whoami`, `status`, `agents`, `benchmark`, `radar`, `life`, `worlds`, `clear`, `secret`.

## Rollback
Revert the profile PR's merge commit if necessary. Previous profile assets remain in the repository.

## ABYSS OVERDRIVE V4
The portal retains the original public data and local pet save key. V4 adds five color themes, optional motion, procedural Web Audio effects (off by default), a skippable boot sequence, an SVG orbital gate with pointer parallax, a selectable Familia role map, expandable repository cards, battle-mode effects, and pet traits and evolution visuals. Decorative waveforms and network lines are not telemetry. Motion preferences and themes are local to each browser. The visitor pet is still a simulation. No external scripts or audio assets are required.

New commands: `scan`, `summon nova` (or another callsign), `status all`, `warp arena` (or another sector), `open gate`, `evolve pet`, `theme abyss` (or neon, aurora, crimson, gold), `unlock secret`.
