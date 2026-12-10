# High-level coverage gaps and implementation differences

Source review: 2026-11-15. Parent: [root requirements](../Requirements.md).
Detailed derivation: [low-level requirements](LOW_LEVEL_REQUIREMENTS.md).

An implementation detail beneath an existing parent is not automatically a new
high-level feature. The entries below distinguish extra user-facing capabilities
and cross-cutting policy from ordinary implementation details. Suggested additions
are **proposals**, not edits to the user's approved intent. No runtime change is
authorized or implied by this report. Status is from source inspection, not a new
test run; existing audit defects remain open.

## Implemented behavior without an explicit high-level parent

| Gap | Current behavior and source | Suggested high-level requirement, if retained |
|---|---|---|
| GAP-01 | `/dice damage_healing:true` awards a persistent, character-owned shinobi point when any die reaches its maximum; balance capped at one. `/shinobi` displays balances and can spend the caller's signed-in character's point. `dnd/dice.py`, `Tracker.award_shinobi/use_shinobi/party_points`; tests: `test_dice.py`, F03. | The system shall award, display and spend campaign shinobi points according to the campaign's approved rules. Custom dice alone does not specify this economy. |
| GAP-02 | `/restore` resets the whole server's shared skill pool to 2d10 without Sheet/sign-in dependency. `dnd/skills.py`, `Tracker.restore_skill_dice`; `test_skills.py`, `test_tracker.py`. | The system shall allow an authorized user to restore the party's skill pool to its starting value. HLR-GEN-02 covers Cool/Drool but does not define this manual override or its access. |
| GAP-03 | Stats have manual add/subtract/baseline/reset commands, retain baselines and allow negative/above-baseline current values. They do not apply roll damage automatically. `Tracker.resources`; `test_tracker.py`. | The system shall allow authorized users to adjust and restore character resources while preserving explicit baselines. HLR-PTY-03 covers tracking/display, but edit authority/reset policy is unstated. |
| GAP-04 | `/enemy damage/view/reset` records hits with character and actor attribution, sums contributions, subtracts totals from optional starting health, permits negative remaining health, and clears hits on reset. `Tracker.enemy`; `test_tracker.py`. | The system shall track and display damage, remaining health and contributions for enemies and support authorized resets. HLR-DM-02 covers generation, not this combat ledger. |
| GAP-05 | `/attendance [session]` exposes current/historical arrival timestamps and lateness; first arrival is retained across switching/sign-out. `dnd/signin.py`, `Tracker.attendance`; `test_signin.py`. | The system shall retain and display session attendance history independently of penalties. HLR-GEN-01 needs arrival evidence but does not explicitly require a history interface. |
| GAP-06 | `/signout` releases one's roster selection; `/kickout` lets Manage Server users release another player's selection. Session end clears all selections and stops the active timer without resetting stats/points/initiative. `dnd/signin.py`; `test_signin.py`. | The system shall support leaving, correcting and closing the party roster without deleting attendance or campaign state. HLR-PTY-01 and HLR-DM-01 do not define these additional lifecycle effects. |
| GAP-07 | `/damage` reads weapon melee/ranged ranges and damage-roll text; it does not roll or apply damage. `dnd/damage.py`; `test_damage.py`. | The system shall provide weapon range and damage references from the campaign data. |
| GAP-08 | Saved campaign state is guild-scoped; config/Sheet/catalog/Spotify account are installation-wide. `Tracker`, `Bot.players`, `TurnTimers`; tracker/sign-in/core tests. | The system shall isolate each server's campaign state and playback while explicitly identifying installation-wide shared resources. Broad database intent alone does not define tenancy. |
| GAP-09 | Spotify commands are application-owner-only; session controls/kickout require Manage Server; most tracker edits, rolls and timers are available to ordinary users. `main.spotify_request/spotifydisconnect`, `dnd/signin.py`, command inventory. | The system shall apply an explicit actor/permission policy to every command and credential. Existing owner-only Spotify scope and broad editing access need approval; DM-only statements already conflict for initiative/timers/enemy generation. |
| GAP-10 | `/help` provides a topic menu; `/skills` displays all modifiers/notes without rolling. Most references/roster/help offer Hide by default and optional Show; queue/Spotify are private, rolls/mutations usually public. Mentions are suppressed except the timer's target. `dnd/help.py`, `skills.py`, `visibility.py`, `main.py`; help/skills/command tests. | The system shall provide command/reference help and an explicit privacy/mention policy for shared and private output. Ability Show/Hide alone does not cover other features. |
| GAP-11 | `/play` supports approved local catalog queries/playlists/URLs, direct YouTube links and UTF-8 TXT/JSON uploads, not just Spotify. Imports allow 1–500 entries/256 KiB; queue permits 1000 upcoming songs. Local required attribution is published before playback. `music/resolver.py`, `playlist_import.py`, `providers/licensed_audio.py`, `Player.run`; core/import/attribution/YouTube tests. | The system shall support approved local and direct/uploaded music sources with source attribution and input limits. These extra input paths are not specified by Spotify-fetch intent. |
| GAP-12 | `/resume`, `/volume`, explicit stop/clear/disconnect via current `/remove`, upcoming-only clear via `/removeall`, and automatic disconnect after 600 seconds idle including pause exist. Queue views are requester-only paginated snapshots. `main.py`, `music/player.py`; core/shuffle/skip/disconnect tests. | The system shall define playback resume, volume, stop/disconnect and idle behavior. Pagination/limits can remain LLR details under HLR-MUS-04; existing controls absent from the root list need endorsement. |
| GAP-13 | `/spotifyplaylist autoplay:false` exports metadata files without voice; a standalone CLI exports JSON/TXT; `/spotifydisconnect` deletes the saved connection. `spotify_export.py`, `music/spotify_session.py`, `main.py`; Spotify tests. | The system shall allow the authorized account owner to export playlist metadata separately from playback and explicitly disconnect the account. Connection retention does not itself specify export-only tooling. |
| GAP-14 | `/turntimer sound` plays a diagnostic chime and returns a WAV plus frame/peak/packet/encryption diagnostics; start chime and text alerts supplement the requested deadlines. Music/chimes can share a PCM source, but F01/F02/F05 remain. `dnd/turntimer.py`; timer/audit tests. | The system shall support timer sound diagnostics and reliable simultaneous music/timer alerts. Diagnostic counters do not establish audibility. Start/text alerts are additional behavior to retain or change explicitly. |
| GAP-15 | Campaign state persists in SQLite while active timers/music queues are in memory. Host migration requires deliberate database/credential handling. Foreground startup checks token/FFmpeg; `bot.sh` controls direct processes; offline CI and manual live checks exist. `config.py`, `main.py`, `bot.sh`, `.github/workflows/checks.yml`, `docs/CHECKLIST.md`. | The system shall support documented PC/Pi startup, shutdown, backup/restore and reproducible verification with an explicit restart-state policy and one active instance per token. These are operating constraints, not proof that singleton/deployment enforcement exists. |
| GAP-16 | Deferred interaction responses, expired-interaction handling, validation before mutation, bounded Sheet reads and atomic cache publication are existing safeguards, with F03/F06 and ability-menu gaps. `main.command_error`, Sheet services, tracker transactions; command-error/parser/audit tests. | The system shall handle invalid input, external failures and response-delivery failures without silent data loss, duplicate mutations or credential disclosure. Gameplay parents need this cross-cutting reliability policy. |

Archived image generation is deliberately disabled and is **not** an active
user-facing capability requiring an active feature parent. Any restoration should
first introduce a high-level requirement and access/billing policy. Unused provider
interfaces, obsolete tables and write-only fields are cleanup candidates, not new
product requirements. See the prior code review before removing them.

## Requested behavior absent, incomplete or conflicting with code

| Parent | Difference requiring implementation or a decision |
|---|---|
| HLR-MUS-01 | F04 can delete saved authorization on temporary HTTP failure. |
| HLR-MUS-02 | No-input `/play` fails validation; no playlist menu or radio integration. |
| HLR-MUS-03 | One selected recording is skipped on failure; no different-candidate fallback. Unlabelled music videos can pass. |
| HLR-MUS-04 | `/rewind` and `/skipall` absent; requested numbered `/remove` conflicts with current stop/clear/disconnect command. |
| HLR-DATA-01 | Hybrid Sheets/SQLite already exists, but future reference-store migration and administration are undefined; F06 blocks some character-only requests. |
| HLR-DATA-02/03 | No halfway alert, current-turn indicator or explicit turn-progress model; current saved initiative list is not current-turn tracking. |
| HLR-DATA-04 / HLR-PTY-07 | Holdings are not joined to a validated available pool; no ownership transaction or swapping. |
| HLR-GEN-01 | Arrival timing exists; automatic penalties and penalty rules do not. |
| HLR-GEN-02 | Cool/Drool exists; advantage/disadvantage/general statuses do not. |
| HLR-PTY-01 | `/signin` exists, `/signing` does not; mandatory sign-in policy is unclear for explicit-character commands. |
| HLR-PTY-02 | Browsing is substantially implemented, subject to Sheet coupling and menu error handling. |
| HLR-PTY-03/04 | Stamina exists, Chakra does not; `/party` and `/stats party` split the requested output and omit some requested fields. |
| HLR-PTY-05/06 | Single-character `/loadout` and `/relic` exist; all-party holdings/sign-in markers and requested command names do not. |
| HLR-PTY-08/10/11 | Current `/roll` is skills and `/dice` is custom dice. Requested `/skill` and custom `/roll` require an intentional interface migration. Skill ordering is currently alphabetic. |
| HLR-PTY-09 | No ability-roll command or ability modifier schema. |
| HLR-DM-01 | Session timestamps are implemented by `/session start` and `/session end`. |
| HLR-DM-02 | Manual enemy creation exists; no grunt/boss difficulty or damage generation. |
| HLR-DM-03 | No configured theme playlists or theme commands. Optional number versus name is ambiguous. |
| HLR-DM-04/06 | Calculations exist; initiative/duration rolls are not DM-restricted. |
| HLR-DM-05 | Current stop cancels rather than pauses; no resume/remaining-time model, requested names or DM guards. |

Discord chat-input command names must be lowercase where lowercase variants exist.
CamelCase spellings in the root are retained as user intent, not silently registered
aliases. Resolve names before implementation; do not document future names as live.

## Existing command coverage cross-reference

Every currently documented registered leaf command appears below. This is a
traceability map, not a second command inventory: registration, access and response
details remain in [the existing inventory](REQUIREMENTS.md#command-inventory).
Mapping a command to a parent means related intent, **not full compliance**.

| Existing commands | Parent or missing-parent entry |
|---|---|
| `/abilities` | HLR-PTY-02 |
| `/attendance` | GAP-05; supports HLR-GEN-01 / HLR-DM-01 |
| `/damage` | GAP-07 |
| `/dice` | HLR-PTY-11; GAP-01 for shinobi side effects |
| `/session end`, `/session start` | HLR-DM-01; GAP-06 for roster effects |
| `/enemy create` | HLR-DM-02 partial |
| `/enemy damage`, `/enemy reset`, `/enemy view` | GAP-04 |
| `/help` | GAP-10 |
| `/initiative`, `/turnorder` | HLR-DM-04; no current-turn tracking implied |
| `/loadout` | HLR-DATA-04 / HLR-PTY-05 partial |
| `/party` | HLR-PTY-04 partial |
| `/pause`, `/queue`, `/removeindex`, `/shuffle`, `/skip` | HLR-MUS-04; command-name differences remain |
| `/play` | HLR-MUS-02/03 partial; GAP-11 for other sources |
| `/relic` | HLR-PTY-06 with name difference |
| `/remove`, `/removeall`, `/resume`, `/volume` | HLR-MUS-04 related; GAP-12 / unresolved control semantics |
| `/restore` | GAP-02; supports HLR-GEN-02 |
| `/roll` | HLR-PTY-08/10 and HLR-GEN-02; conflicts with HLR-PTY-11 naming |
| `/shinobi` | GAP-01 |
| `/signin` | HLR-PTY-01 with name difference |
| `/signout`, `/kickout` | GAP-06 |
| `/skills` | GAP-10; supports HLR-PTY-08 |
| `/spotifydisconnect`, `/spotifyplaylist` | HLR-MUS-01/02 related; GAP-13 for disconnect/export-only |
| `/stats add`, `/stats baseline`, `/stats reset`, `/stats subtract` | HLR-PTY-03 related; GAP-03 for editing/reset rules |
| `/stats view` | HLR-PTY-03 with resource/name differences |
| `/stats party` | HLR-PTY-04 partial |
| `/turnstart`, `/turnstop` | HLR-DATA-02 / HLR-DM-05 partial |
| `/turntimer roll`, `/turntimer view` | HLR-DM-06 |
| `/turntimer sound` | GAP-14 |

## Legacy low-level contract coverage

No existing `REQ-*` ID is discarded. This table records its primary new traceability
destination, including cases where a high-level parent is still missing.

| Legacy ID | New parent / gap |
|---|---|
| REQ-CORE-01 | HLR-DATA-01; GAP-08 |
| REQ-CORE-02 | GAP-16 |
| REQ-SHEET-01 | HLR-DATA-01 |
| REQ-ACCESS-01 | HLR-DM-01; GAP-09 |
| REQ-CHAR-01 | HLR-PTY-01/02; GAP-06 |
| REQ-ATT-01 | HLR-DM-01 / HLR-GEN-01; GAP-05/06 |
| REQ-LOOK-01 | HLR-PTY-02/05/06/08; GAP-07/10 |
| REQ-ROLL-01 | HLR-GEN-02 / HLR-PTY-08/10; GAP-02 |
| REQ-DICE-01 | HLR-PTY-11 |
| REQ-SHIN-01 | GAP-01 |
| REQ-STAT-01 | HLR-PTY-03; GAP-03 |
| REQ-PARTY-01 | HLR-PTY-04 |
| REQ-ENEMY-01 | HLR-DM-02; GAP-04 |
| REQ-INIT-01 | HLR-DM-04 |
| REQ-TIME-01 | HLR-DM-06 |
| REQ-TIME-02 | HLR-DATA-02 / HLR-DM-05; GAP-14 |
| REQ-VOICE-01 | HLR-DATA-02 / HLR-MUS-03; GAP-14 |
| REQ-AUDIO-01 | GAP-14 |
| REQ-MUSIC-01 | HLR-MUS-02/03; GAP-11 |
| REQ-MUSIC-02 | HLR-MUS-04; GAP-12 |
| REQ-MUSIC-03 | HLR-MUS-03 |
| REQ-SPOT-01 | HLR-MUS-01; GAP-09/13 |
| REQ-SPOT-02 | HLR-MUS-02; GAP-13 |
| REQ-UX-01 | HLR-PTY-02; GAP-10 |
| REQ-OPS-01 | GAP-15 |
| REQ-OPS-02 | GAP-15 |
