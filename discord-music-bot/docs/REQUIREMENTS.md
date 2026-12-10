# Bot behavior contract

## Place in the requirements hierarchy

[Root Requirements.md](../Requirements.md) is the user-authored high-level intent.
[LOW_LEVEL_REQUIREMENTS.md](LOW_LEVEL_REQUIREMENTS.md) derives numbered program
requirements for every parent and records implementation differences/decisions.
[REQUIREMENTS_GAPS.md](REQUIREMENTS_GAPS.md) maps existing behavior without a parent
and retains a cross-reference for every legacy ID below.

This document remains the detailed implementation baseline and registered-command
inventory used by existing tests. Its `REQ-*` IDs are retained for compatibility.
Where new intent differs from current behavior, the difference is open work, not
proof of compliance and not authorization to invent missing game rules. See the
new low-level document's maintenance procedure for future requirements changes.

Version 1, reviewed 2026-11-09. This is the behavior baseline for future changes.
Existing user instructions take precedence. Changes to behavior must update the
affected requirement, command inventory, tests, and checks together.

**Status:** Covered = relevant offline tests pass, not proof of live integration.
Gap = confirmed or identified implementation limitation. Live = requires a human
Discord/host check. Requirements with gaps remain requirements, not accepted defects.

## Requirements and evidence

| ID | Required outcome / acceptance criterion | Evidence and remaining limits |
|---|---|---|
| REQ-CORE-01 | Campaign state and music queues are isolated by Discord server. Shared configuration/Sheet/catalog/Spotify account are explicitly installation-wide. | Covered: tracker/core/sign-in tests. Live two-server check remains. |
| REQ-CORE-02 | Long operations acknowledge first; expired interactions are logged without retrying a dead response. Validate prerequisites before mutations; distinguish committed changes from failed delivery. | Covered: command-error tests. Gap F03; ability-menu handler bypasses expired-interaction guard. |
| REQ-SHEET-01 | Read Sheets only; validate IDs, headers, references and whole numbers; bounded fetches; invalid refresh must not publish partial cache data. Character-only operations should not fail on unrelated ability data. | Covered: ability/skill/reference tests. Gap F06: character service is coupled to all ability tabs. |
| REQ-ACCESS-01 | `/session start`, `/session end`, `/kickout` require Manage Server at discovery and runtime. Other campaign edits currently remain available to server users. | Covered: sign-in tests and contract permission guard. A named DM role alone is insufficient. |
| REQ-CHAR-01 | One user/character and one character/user per server. `/signin` saves default; explicit choices override it for that command only. Sign-out/kickout frees the slot and preserves arrival history. | Covered: sign-in tests. Wrong-character historical corrections are not implemented. |
| REQ-ATT-01 | Start timestamp comes from the command; record first successful arrival per user/session, with elapsed seconds. Re-sign/switch must not move arrival. End closes attendance, signs out roster, cancels timer, preserves history. | Covered: sign-in tests. No automatic penalties, scheduled start, or grace period. |
| REQ-LOOK-01 | Skill/ability/weapon/relic/loadout lookups preserve campaign text and support private-by-default Show/Hide output, autocomplete and long text. No standard D&D rules are inferred. | Covered: respective parser/command tests. |
| REQ-ROLL-01 | Skill roll uses the server's one shared d10 pool + selected skill modifier. All 10s add one die for future party rolls; all 1s remove one with floor 1. Total uses dice actually rolled. `/restore` sets shared pool to 2 without Sheet/sign-in dependency. | Covered: skills/tracker tests. Pool persists; legacy individual pools ignored. Growth/message limit has no explicit cap. |
| REQ-DICE-01 | `/dice` requires damage_healing selection, accepts 1–100 dice and 2–1000 faces, shows values/sum, and does not change the party d10 pool or apply damage. | Covered: dice tests. |
| REQ-SHIN-01 | Damage/healing rolls with any maximum die award at most one saved point (cap 1); ordinary rolls do not. Spending consumes exactly one and reports the outcome. Sheet failure must not silently consume it. | Covered: dice tests except known gap F03, tracked as expected failure. |
| REQ-STAT-01 | Track Health/Armor/Stamina by character/server as current + baseline. Initialize only missing baselines from numeric Sheet values. Add/subtract changes current; baseline explicitly changes baseline and current; reset restores saved values. | Covered: tracker tests. Negative current is allowed; missing is distinct from zero. |
| REQ-PARTY-01 | `/stats party` shows all current server roster characters' Health and Stamina together as current/baseline, sorted by name; missing values are explicit and viewing does not reset existing values. | Covered: party tracker tests, including empty/removed characters. |
| REQ-ENEMY-01 | Create named enemies, record positive damage by character/actor, show aggregate contributions and remaining health when initialized; reset removes damage history for that enemy. No implicit stat/damage linkage. | Covered: tracker tests and concurrent updates. |
| REQ-INIT-01 | Roll exactly 2d10 + Willpower for every signed-in character after validating all participants. Sort descending; ties alphabetically/ID. Save order until reroll; never change Cool/Drool or advance turns. | Covered: initiative tests. |
| REQ-TIME-01 | Roll exactly 2d10 + higher of Decipher/Reflex per signed-in character, independent of Cool/Drool. Minutes = max(1, 1 + floor((total−14)/4)): <=17:1, 18–21:2, 22–25:3, etc. Save results until reroll. | Covered: timer threshold/roll tests. |
| REQ-TIME-02 | One countdown per server, using saved duration and current signed-in user. Start/10-second/end text and voice alerts. Replace/stop/end/shutdown cancel old task; running countdowns do not survive restart. Failure of one notification channel should not suppress the other. | Covered: timer tests except gap F05. Live timing/audibility checks remain. |
| REQ-VOICE-01 | Music/timers share one coherent voice lifecycle. No music-triggered disconnect of a running timer, no chime-triggered song skip; cleanup must respect both users of voice. | Gaps F01/F02 and idle/remove interactions. Mocked reproduction exists; live coexistence not accepted. |
| REQ-AUDIO-01 | Sound test distinguishes generated audio, send attempts, and audible receipt; provide reference WAV and actionable mute/Speak/connection failures. Do not claim packet counters prove listener delivery. | Covered: timer audio/diagnostic tests. PC chime heard by user; Pi audio unresolved. |
| REQ-MUSIC-01 | Resolve approved local titles/playlists/URLs and direct YouTube URLs; uploaded TXT/JSON uses local exact match first, then deferred YouTube search. Plain title queries stay local-only. Validate files/URLs and preserve order/duplicates. | Covered: core, YouTube and playlist tests. 256 KiB, 1–500 entries/import. |
| REQ-MUSIC-02 | Per-server queue up to 1000 upcoming tracks. Controls require same voice channel; skip advances playing/paused track; shuffle/removal preserve current song. Idle disconnect after 600 s including paused playback. Queues reset at restart. | Covered: queue/skip/shuffle/disconnect tests, except cross-feature gaps F01/F02. Queue is a snapshot, indices are upcoming-only. |
| REQ-MUSIC-03 | Skip recognized music-video uploads in search, direct links and playback revalidation. Prefer official audio/Topic matches; skip/report missing matches rather than substitute unrelated recordings. | Covered: YouTube tests. Strict "never any music video" remains a gap: title metadata cannot classify unlabelled content. |
| REQ-SPOT-01 | Only application owner uses the installation's Spotify account. PKCE state validation; private sign-in link; no Spotify audio. Reuse refresh token across restart, persist rotation, delete only on explicit disconnect or confirmed invalid authorization. | Covered: Spotify tests except gap F04: transient refresh HTTP failures delete cache. |
| REQ-SPOT-02 | Reject overlapping Spotify exports clearly; provide 3-minute browser callback flow; preserve playlist order/duplicates; export chunks and optional autoplay; callback/tunnel instructions match host. | Covered: Spotify tests. Live account/tunnel/rebuild acceptance remains. |
| REQ-UX-01 | Reference, roster, attendance, help, queue and owner Spotify output follow documented privacy; mutating/roll/timer results are normally public. Suppress unwanted mentions; timer alerts intentionally ping only current player. | Covered in command tests. Consult inventory below for exceptions. |
| REQ-OPS-01 | Run one instance per token; preserve SQLite/token data on host migration/rebuild; verify running code/config/version before diagnosis. Never infer success from connection logs alone. | Live operational contract. No startup singleton/release fingerprint enforcement exists. |
| REQ-OPS-02 | PC, WSL, direct Linux and Docker procedures must be explicit and reproducible. Do not require a venv merely to stop an already-running direct process. Keep archived features disabled. | Gap F07: launcher precheck; Docker files absent in checkout. Disabled-image tests cover command absence. |

## Command inventory

This table is checked against the registered command tree by `tests/test_contract.py`.
Options are documented in Discord `/help` and the setup guides. "Any" means an
ordinary server user; "DM" means Manage Server; "Owner" means application owner.

| Command | Requirement | Access | Normal response |
|---|---|---|---|
| `/abilities` | REQ-LOOK-01 | Any | Private; Show optional |
| `/attendance` | REQ-ATT-01 | Any | Private; Show optional |
| `/damage` | REQ-LOOK-01 | Any | Private; Show optional |
| `/dice` | REQ-DICE-01 | Any | Public |
| `/session end` | REQ-ATT-01 | DM | Public |
| `/enemy create` | REQ-ENEMY-01 | Any | Public |
| `/enemy damage` | REQ-ENEMY-01 | Any | Public |
| `/enemy reset` | REQ-ENEMY-01 | Any | Public |
| `/enemy view` | REQ-ENEMY-01 | Any | Public |
| `/help` | REQ-UX-01 | Any | Private; Show optional |
| `/initiative` | REQ-INIT-01 | Any | Public |
| `/kickout` | REQ-CHAR-01 | DM | Private |
| `/loadout` | REQ-LOOK-01 | Any | Private; Show optional |
| `/party` | REQ-CHAR-01 | Any | Private; Show optional |
| `/pause` | REQ-MUSIC-02 | Same voice | Public |
| `/play` | REQ-MUSIC-01 | Same voice; Owner for Spotify | Public; private Spotify |
| `/queue` | REQ-MUSIC-02 | Any | Private snapshot |
| `/relic` | REQ-LOOK-01 | Any | Private; Show optional |
| `/remove` | REQ-MUSIC-02 | Same voice | Public |
| `/removeall` | REQ-MUSIC-02 | Same voice | Public |
| `/removeindex` | REQ-MUSIC-02 | Same voice | Public |
| `/restore` | REQ-ROLL-01 | Any | Public |
| `/resume` | REQ-MUSIC-02 | Same voice | Public |
| `/roll` | REQ-ROLL-01 | Any | Public |
| `/shinobi` | REQ-SHIN-01 | Any; spend own signed-in point | Private; Show optional |
| `/shuffle` | REQ-MUSIC-02 | Same voice | Public |
| `/signin` | REQ-CHAR-01 | Any | Private |
| `/signout` | REQ-CHAR-01 | Any; self | Private |
| `/skills` | REQ-LOOK-01 | Any | Private; Show optional |
| `/skip` | REQ-MUSIC-02 | Same voice | Public |
| `/spotifydisconnect` | REQ-SPOT-01 | Owner | Private |
| `/spotifyplaylist` | REQ-SPOT-02 | Owner; voice for autoplay | Private |
| `/session start` | REQ-ATT-01 | DM | Public |
| `/stats add` | REQ-STAT-01 | Any | Public |
| `/stats baseline` | REQ-STAT-01 | Any | Public |
| `/stats party` | REQ-PARTY-01 | Any | Public |
| `/stats reset` | REQ-STAT-01 | Any | Public |
| `/stats subtract` | REQ-STAT-01 | Any | Public |
| `/stats view` | REQ-STAT-01 | Any | Public |
| `/turnorder` | REQ-INIT-01 | Any | Public |
| `/turnstart` | REQ-TIME-02 | Any; same voice | Public, target ping |
| `/turnstop` | REQ-TIME-02 | Any | Public |
| `/turntimer roll` | REQ-TIME-01 | Any | Public |
| `/turntimer sound` | REQ-AUDIO-01 | Same voice | Private result/WAV; playback errors may be public |
| `/turntimer view` | REQ-TIME-01 | Any | Public |
| `/volume` | REQ-MUSIC-02 | Same voice | Public |

## Decisions to confirm before changing policy

1. Should only the DM reset the party pool, edit stats/enemies, or start/stop/reroll
   turns? Current code allows ordinary users. Do not silently tighten permissions.
2. Should `/session end` or `/session start` reset combat state? Current behavior preserves
   all state except roster/current countdown. No automatic reset is approved.
3. Should DM kickout/correction change the historical character but preserve arrival?
   Current history deliberately preserves the original character and arrival.
4. Should unlabelled YouTube uploads be rejected to approximate strict audio-only
   selection, at the cost of more missing songs? Current policy is title-based filtering.
5. Is a maximum party dice pool/turn duration needed? Only the minimum dice count
   is specified; no upper gameplay cap is approved.
