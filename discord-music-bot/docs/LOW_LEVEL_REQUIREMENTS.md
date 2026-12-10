# Low-level requirements

Reviewed against source on 2026-11-15. Parent document: [Requirements.md](../Requirements.md).
The parent's original wording is retained there. Each section below derives from
one parent statement; numbered LLRs are individually traceable and verifiable.

These are specifications, not a claim that the program already satisfies them.
**Current** describes inspected code; **Gap** identifies a difference; **Decision**
marks an unresolved rule. A proposed verification is not an existing passing test.
Existing test references identify relevant coverage only; tests were not rerun to
assign these statuses. Offline tests do not prove live Discord/Spotify behavior.

The older [behavior contract](REQUIREMENTS.md) retains its `REQ-*` IDs, command
inventory and test links. It is the implementation baseline, not a replacement
for the user's high-level requirements. See [coverage gaps](REQUIREMENTS_GAPS.md)
for functionality without a high-level parent and unresolved contract differences.

## HLR-MUS-01 — Remember the Spotify connection

- **LLR-MUS-01.1:** The system shall authorize a Spotify account through a private browser authorization flow and reuse the connection on later requests and restarts.
- **LLR-MUS-01.2:** The system shall persist the refresh token, persist token rotation, keep access tokens in memory, and avoid exposing credentials in responses or logs.
- **LLR-MUS-01.3:** Temporary network, rate-limit or server failures shall preserve saved authorization. Explicit disconnect or confirmed invalid authorization shall invalidate it.
- **Current:** `music/spotify_session.py`, `spotify_export.py`; application-owner-only account, PKCE, 180-second callback window, client-ID-bound token file. F04 violates transient-failure preservation. One account is shared installation-wide, not one per server/player.
- **Verification:** `tests/test_spotify_command.py`, `tests/test_spotify_export.py`, F04 in `tests/test_audit_regressions.py`; live checks S01–S06. Account ownership scope needs a high-level policy decision (GAP-09).
- **Legacy:** REQ-SPOT-01/02.

## HLR-MUS-02 — Select Spotify playlists/radios without command input

- **LLR-MUS-02.1:** `/play` with no arguments shall initiate selection of Spotify playlist/radio content rather than fail for missing input. The selection shall identify the chosen source before queuing.
- **LLR-MUS-02.2:** The selected source shall be converted into ordered title/artist metadata usable by YouTube matching; unavailable entries shall be reported without silently changing their order or duplicating successful entries.
- **LLR-MUS-02.3:** Authorization or source-fetch failure shall not partially append the requested collection to the queue.
- **Current:** `main.play`, `spotify_request`, `queue_spotify_export` require a query or file. Spotify playlist URLs can autoplay or export metadata; radio selection is absent. Export preserves source order and duplicates.
- **Decision:** Define the no-input menu/default playlist, what counts as a Spotify radio source, how sources are configured, and whether radio is a finite snapshot or continuously replenished queue. Do not assume an external API supplies these sources.
- **Verification:** Existing playlist/export tests cover conversion only. Add no-input selection, radio-source failure, cancellation and queue-integrity tests after decisions.
- **Legacy:** REQ-MUSIC-01, REQ-SPOT-02; partial implementation.

## HLR-MUS-03 — Find playable recordings, avoid videos, try alternatives

- **LLR-MUS-03.1:** Each metadata entry shall resolve to a sufficiently matching recording for its title/artist. Recognized music-video labels shall be excluded; official audio/Topic evidence shall be preferred.
- **LLR-MUS-03.2:** Queued remote stream information shall be refreshed before playback and revalidated against the content policy.
- **LLR-MUS-03.3:** Repeated failure of one candidate shall trigger a different matching candidate under a bounded retry policy; exhausting candidates shall report the failed song and continue to the next queued song.
- **Current:** `providers/youtube.py` selects one match from up to ten search results and excludes recognized video labels; `music/player.py` skips a failed track. Extractor retries exist but do not implement fallback to another recording. Unlabelled videos can pass (F09).
- **Decision:** Define retry count/delay, eligible failure types and strictness of audio evidence. Metadata filtering cannot guarantee the actual content has no music video.
- **Verification:** `tests/test_youtube.py`, `tests/test_youtube_search.py`; add different-candidate retry/exhaustion tests and live V03/V07.
- **Legacy:** REQ-MUSIC-01/03.

## HLR-MUS-04 — Music controls and queue

- **LLR-MUS-04.1:** `/pause`, `/skip`, `/rewind`, `/shuffle`, `/queue` and `/skipall` shall operate without required arguments. `/remove` shall accept a queued-item number.
- **LLR-MUS-04.2:** Shuffle and numbered removal shall preserve the currently playing song. Queue positions shall be defined and out-of-range input shall leave state unchanged.
- **LLR-MUS-04.3:** Queue displays shall identify the current song separately from upcoming songs. Skip shall work for playing and paused playback.
- **Current:** Pause/skip/shuffle/queue exist. `/removeindex index` removes a 1-based upcoming item; `/removeall` clears upcoming songs while retaining current audio; `/remove` stops, clears and disconnects. `/resume` exists. `/rewind` and `/skipall` do not.
- **Decision:** Define rewind (restart track, seek backward or previous track), skip-all behavior, and whether old names remain aliases. Define whether `/remove`'s number is required and what replaces its current stop/disconnect action.
- **Verification:** `tests/test_core.py`, `test_skip.py`, `test_shuffle.py`, `test_disconnect.py`; add new-command/alias and rewind tests once semantics are approved.
- **Legacy:** REQ-MUSIC-02; command conflicts remain open.

## HLR-DATA-01 — Sheet-backed data and later database storage

- **LLR-DATA-01.1:** Character, ability, skill, weapon and relic references shall be loaded from configured campaign Sheet tabs with validated headers, IDs, references and values. Invalid refreshes shall not publish partial data.
- **LLR-DATA-01.2:** Current operational state shall persist across restarts independently of cached Sheet references; reads shall not edit the Sheet.
- **LLR-DATA-01.3:** A future reference-data migration shall preserve stable character/item identities and saved campaign state and include backup, validation and rollback steps before replacing the authoritative source.
- **Current:** `dnd/abilities.py` and derived services read Sheets with 60-second caches; `dnd/tracker.py` already persists operational state in SQLite. This is a hybrid implementation, not exclusively Sheets now. F06 couples character-only requests to ability tabs.
- **Decision:** Define the future database, authoritative editing interface and migration scope; the root requirement does not yet specify these.
- **Verification:** Parser/cache tests across abilities/skills/damage/relics/loadout; tracker/sign-in persistence tests. Add migration tests when a migration design exists.
- **Legacy:** REQ-SHEET-01, REQ-CORE-01; operational policies need GAP-08/13.

## HLR-DATA-02 — Current-player tracking and audible deadlines

- **LLR-DATA-02.1:** The system shall associate the active turn with its server, character and Discord user and track whether that turn has started.
- **LLR-DATA-02.2:** A running timer shall issue distinct audible alerts at halfway through its duration, ten seconds remaining, and expiry, using elapsed-time deadlines rather than accumulating sleep drift.
- **LLR-DATA-02.3:** Replacement, stopping and session closure shall prevent stale alerts. Failure of text delivery shall not suppress independent audio alerts.
- **Current:** `TurnTimers` has one countdown task per guild and receives a selected row. It emits start, ten-second and expiry chimes; no halfway deadline, durable current-turn state or automatic turn advancement exists. F05 interrupts alerts; F01/F02 affect shared voice.
- **Decision:** Specify whether expiry advances turns, behavior when deadlines coincide, and whether paused/active turns resume after restart. Current timers disappear on restart.
- **Verification:** `tests/test_turntimer.py`, F01/F02/F05; add halfway, active-state and cancellation tests; live V01–V06.
- **Legacy:** REQ-TIME-02, REQ-VOICE-01.

## HLR-DATA-03 — Current-turn indicator

- **LLR-DATA-03.1:** The requested `/currentTurn` interface shall display the current character and whether the turn has started, including an explicit no-current-turn state.
- **LLR-DATA-03.2:** The indicator shall use the same state as player start/stop and timer execution; reading it shall not roll, start or advance a turn.
- **Current:** No current-turn command/state model exists. `/turnorder` displays a saved initiative snapshot; `/turntimer view` displays saved durations. Neither establishes whose turn it is.
- **Decision:** Choose a valid Discord slash-command name (for example `/currentturn`); define paused, expired and session-ended display states and who selects/advances the current player.
- **Verification:** New state-transition/display tests required; `test_initiative.py` and `test_turntimer.py` are supporting coverage, not current-turn acceptance.

## HLR-DATA-04 — Record party relic holdings against the relic pool

- **LLR-DATA-04.1:** Each recorded holding shall identify its character and a relic in the campaign pool. Invalid references shall be rejected before publishing holdings.
- **LLR-DATA-04.2:** Reads shall preserve campaign item names/descriptions. Holdings and availability shall agree after any authorized transfer.
- **Current:** `parse_loadouts` validates character IDs but reads relic names from Character Relics independently of `parse_relics`; there is no validated pool join, availability model or write operation.
- **Decision:** Define whether pool entries are unique items or relic types with quantities, whether duplicate ownership is possible, and the authoritative write store. These decisions also govern HLR-PTY-07.
- **Verification:** `tests/test_loadout.py`, `test_relics.py`; add pool-reference, quantity/ownership and transaction tests after the model is specified.
- **Legacy:** REQ-LOOK-01 partially covers read-only holdings.

## HLR-GEN-01 — Penalize late arrivals

- **LLR-GEN-01.1:** Lateness shall be calculated from the session start and the player's first successful arrival for that session, preserving that arrival on repeated sign-ins or character switches.
- **LLR-GEN-01.2:** Once a penalty rule is approved, the system shall compute and record its result without applying it twice for the same arrival. The response shall show the reason and affected value.
- **Current:** `Tracker.signin` records first arrival and `/attendance` shows elapsed time. No automatic penalty exists.
- **Decision:** Define grace period, penalty formula, affected resource, absent players, corrections/exemptions and authorization. A recorded late arrival alone must not be described as an applied penalty.
- **Verification:** `tests/test_signin.py` covers arrival history only. New penalty boundary, idempotency, correction and persistence tests required.
- **Legacy:** REQ-ATT-01 supplies prerequisite timing.

## HLR-GEN-02 — Apply campaign roll/status modifiers

- **LLR-GEN-02.1:** Skill rolls shall use the server's shared d10 pool, initially two dice, and add the selected character's numeric skill modifier to the actual dice total.
- **LLR-GEN-02.2:** All dice showing 10 shall add one die to future party skill rolls; all showing 1 shall remove one, with a minimum pool of one. Changes shall persist per server and shall not retroactively alter the triggering roll.
- **LLR-GEN-02.3:** Advantage/disadvantage and additional statuses shall be applied only to approved roll types using an explicitly specified combination/precedence rule. No standard D&D rule shall be inferred for this homebrew campaign.
- **Current:** Cool/Drool exists in `Tracker.roll_skill`; initiative, turn duration and custom dice are separate systems. Advantage/disadvantage and general status effects do not exist.
- **Decision:** Define each status, targeting, stacking/cancellation, duration/expiry and whether it changes dice, rerolls, selection or flat modifiers. Define applicability to ability rolls.
- **Verification:** `test_skills.py`, `test_tracker.py`; new status and interaction cases required. `/restore` policy is separately uncovered (GAP-02).
- **Legacy:** REQ-ROLL-01.

## HLR-PTY-01 — Character sign-in and saved selection

- **LLR-PTY-01.1:** The sign-in interface shall offer campaign characters through autocomplete/dropdown selection and save the selected stable character ID for that Discord user and server.
- **LLR-PTY-01.2:** Each server shall allow only one selected character per user and one user per character. Switching shall validate the new selection before replacing the previous one.
- **LLR-PTY-01.3:** Commands supporting defaults shall resolve an omitted character from saved sign-in; missing or removed defaults shall produce an actionable error. Selection shall survive restart.
- **Current:** `/signin character` implements these rules; `/signing` in the parent is not registered. Explicit character selection currently also permits some commands without sign-in.
- **Decision:** Confirm `/signing` is a requested rename or a spelling correction; decide which actions require sign-in even with an explicit character.
- **Verification:** `tests/test_signin.py`, `test_tracker.py`; F06 remains open.
- **Legacy:** REQ-CHAR-01.

## HLR-PTY-02 — Browse abilities with defaults and visibility

- **LLR-PTY-02.1:** `/abilities` shall accept an optional character; it shall use saved sign-in when omitted and require an explicit character when no valid default exists.
- **LLR-PTY-02.2:** The user shall select only abilities assigned to the selected character and receive original description, type when present, and character-specific notes.
- **LLR-PTY-02.3:** Show/Hide shall control public/private output, defaulting to Hide. Only the requester shall control the menu. More than 25 abilities shall paginate; long descriptions shall remain available in full attachments.
- **Current:** `dnd/commands.py` implements browsing, five-minute menu timeout and refresh. It does not roll abilities. Its menu error handler lacks the global expired-interaction guard.
- **Verification:** `tests/test_abilities.py`, `test_signin.py`; add menu error delivery coverage and perform two-account visibility acceptance.
- **Legacy:** REQ-LOOK-01, REQ-CHAR-01, REQ-UX-01.

## HLR-PTY-03 — Track Health, Armor and Chakra

- **LLR-PTY-03.1:** The requested current-stats interface shall display each character's current and baseline Health, Armor and Chakra, resolving the requested character without mixing server state.
- **LLR-PTY-03.2:** Initialization shall copy only missing numeric baselines; later Sheet edits shall not overwrite saved current values. Updates shall be transactional and survive restart.
- **LLR-PTY-03.3:** Missing values shall be distinguished from zero. Reads shall not reset existing state.
- **Current:** `/stats view/add/subtract/reset/baseline` track Health, Armor and **Stamina**. `/currentStats` is absent. Current values may exceed baseline or be negative; data is capped at ±1,000,000,000.
- **Decision:** Is Chakra a rename of Stamina or a separate resource? Specify migration of existing Stamina values before changing schema/keys. Choose valid lowercase command naming and aliases. Existing edit/reset rules need explicit endorsement (GAP-03).
- **Verification:** `tests/test_tracker.py`, `test_signin.py`; add Chakra compatibility/migration cases if approved.
- **Legacy:** REQ-STAT-01.

## HLR-PTY-04 — Combined party roster and stats

- **LLR-PTY-04.1:** `/party` shall show each signed-in user, selected character, and that character's current Health, Armor and Chakra in one party response.
- **LLR-PTY-04.2:** Removed characters or missing stats shall be labelled explicitly; one unavailable value shall not silently reset other characters' state. Large parties shall remain readable within Discord limits.
- **Current:** `/party` shows user/character pairs privately with optional Show. `/stats party` separately shows Health/Stamina current/baseline, excluding Armor. Neither delivers the complete requested combined output.
- **Decision:** Resolve Chakra/Stamina under HLR-PTY-03 and whether the separate stats-party interface remains.
- **Verification:** `test_signin.py`, party tests in `test_tracker.py`; add combined-output/privacy/missing-data tests.
- **Legacy:** REQ-PARTY-01, REQ-CHAR-01.

## HLR-PTY-05 — Whole-party relic loadout and sign-in indicator

- **LLR-PTY-05.1:** The requested no-input relic-loadout interface shall enumerate all campaign party characters, including those not signed in, and list each character's holdings.
- **LLR-PTY-05.2:** Each character shall carry an explicit signed-in/not-signed-in indicator based on this server's roster. Empty holdings shall be distinct from unavailable data.
- **Current:** `/loadout [character]` reads one character's holdings with default sign-in resolution. No whole-party `/relicLoadout` command or sign-in markers exist.
- **Decision:** Define whether every Characters row is a party member or a separate membership filter is required; choose lowercase command spelling and visibility policy.
- **Verification:** `test_loadout.py`, `test_signin.py` are supporting tests; add all-character, roster-marker, empty-holdings and long-output tests.
- **Legacy:** REQ-LOOK-01 partial support.

## HLR-PTY-06 — Read relic information

- **LLR-PTY-06.1:** The requested relic-info interface shall suggest relic names and resolve an exact chosen relic without changing ownership or inventory.
- **LLR-PTY-06.2:** It shall display the campaign name and full description, including a full attachment when the description exceeds embed limits; unknown selections shall produce an actionable error.
- **Current:** `/relic relic` accepts name or ID, supplies autocomplete and Show/Hide, and defaults private. `/relicInfo` is absent.
- **Decision:** Choose lowercase command spelling and whether `/relic` remains an alias. A name mismatch is not missing parsing/display functionality.
- **Verification:** `tests/test_relics.py`; add registration/alias tests if renamed.
- **Legacy:** REQ-LOOK-01.

## HLR-PTY-07 — Exchange a held relic for an unclaimed relic

- **LLR-PTY-07.1:** The requested relic-switch interface shall require both an unclaimed pool relic and the caller's held relic to surrender, resolved by stable item identity.
- **LLR-PTY-07.2:** Before mutation it shall validate caller sign-in, ownership of the surrendered item and availability of the requested item. Invalid input shall leave holdings unchanged.
- **LLR-PTY-07.3:** The exchange shall commit both ownership changes atomically, return the surrendered item to availability and prevent concurrent users claiming the same available item. Successful changes shall persist and be reported.
- **Current:** No transfer command, mutable relic inventory or pool availability model exists; current Sheet services are read-only.
- **Decision:** Resolve pool identity/quantity and authoritative storage under HLR-DATA-04; define permission overrides and what happens if confirmation delivery fails after commit. Choose lowercase command spelling.
- **Verification:** New ownership, contention, rollback, restart and delivery-failure tests required. Existing read-only loadout tests do not verify exchange behavior.

## HLR-PTY-08 — Skill checks show modifiers and use a defined order

- **LLR-PTY-08.1:** A character skill check shall select a skill belonging to the resolved character and display the dice, signed modifier and resulting total.
- **LLR-PTY-08.2:** Blank/conditional nonnumeric modifiers shall remain viewable but shall not be offered as rollable skills. Invalid selection shall not consume randomness or mutate the dice pool.
- **LLR-PTY-08.3:** Skill choices and reference displays shall follow the campaign's approved order consistently.
- **Current:** `/roll skill [character]` implements character-specific numeric rolls; `parse_skills` sorts alphabetically. Explicit character input permits rolling without sign-in.
- **Decision:** Supply the required skill ordering (Sheet row order, configured rank or alphabetic); confirm whether sign-in is mandatory. Share the roll engine with HLR-PTY-10 rather than create divergent rules.
- **Verification:** `tests/test_skills.py`, `test_signin.py`; add campaign-order and approved sign-in policy tests.
- **Legacy:** REQ-ROLL-01, REQ-LOOK-01.

## HLR-PTY-09 — Ability rolls

- **LLR-PTY-09.1:** `/ability` shall require a valid signed-in character and offer that character's rollable abilities by name.
- **LLR-PTY-09.2:** A valid ability roll shall generate exactly two d10s, add the ability's numeric modifier and show both dice, modifier and total. Invalid/missing modifier data shall fail before rolling.
- **Current:** Ability data contains ID, name, description, type and assignment notes; there is no roll modifier field or `/ability` command. Ability browsing is not a roll implementation.
- **Decision:** Define modifier source/schema, whether each ability is rollable and interaction with HLR-GEN-02. The parent explicitly says 2d10; do not automatically substitute the variable skill pool.
- **Verification:** New schema, autocomplete, sign-in, calculation and invalid-data tests required; existing `test_abilities.py` covers browsing only.

## HLR-PTY-10 — Named skill-roll command

- **LLR-PTY-10.1:** `/skill` shall offer the signed-in character's rollable skills and execute the character-specific skill check defined by HLR-PTY-08 and HLR-GEN-02.
- **LLR-PTY-10.2:** Skill lookup, numeric validation, dice-pool mutation and response shall use one shared behavior so aliases cannot calculate differently.
- **Current:** `/roll skill [character]` provides skill checks; `/skill` is not registered. Explicit character selection currently bypasses a sign-in requirement.
- **Decision:** Confirm `/skill` replaces the current `/roll` skill command, leaving `/roll` for custom dice under HLR-PTY-11. Decide old-command compatibility and whether an explicit character override remains.
- **Verification:** Existing `test_skills.py`/`test_tracker.py`; add interface/permission/alias tests after resolution.
- **Legacy:** REQ-ROLL-01.

## HLR-PTY-11 — Custom dice

- **LLR-PTY-11.1:** The requested `/roll` custom-dice interface shall accept dice count and face count and show each generated die and the sum without applying an unrelated skill modifier.
- **LLR-PTY-11.2:** Counts/faces shall be validated before rolling, with explicit limits and actionable errors; a custom roll shall not change the party skill pool or automatically apply damage/healing.
- **Current:** `/dice dice faces damage_healing` accepts 1–100 dice and 2–1000 faces. Ordinary rolls need no sign-in; damage/healing rolls require a signed-in character and may award shinobi points. `/roll` currently means a skill check.
- **Decision:** Confirm limits for “any dice,” resolve the command collision with HLR-PTY-10, and decide whether `damage_healing` remains part of this interface. Shinobi behavior has no high-level parent (GAP-01).
- **Verification:** `tests/test_dice.py`; add renamed-interface and limit cases if changed.
- **Legacy:** REQ-DICE-01.

## HLR-DM-01 — Session start and stop timestamps

- **LLR-DM-01.1:** The DM session-start action shall save the command timestamp as a new server-scoped session and preserve prior session history.
- **LLR-DM-01.2:** The DM session-stop action shall save the end timestamp, expose a clear no-active-session result and preserve recorded arrivals. Repeated closure shall not rewrite the original end time.
- **LLR-DM-01.3:** Both actions shall enforce the approved DM permission at execution, not just hide the command from other users.
- **Current:** `/session start` and `/session end` implement Manage Server guards. Starting closes older sessions; ending signs out the roster and cancels the timer but does not reset other combat state.
- **Decision:** Confirm aliases and whether Manage Server defines DM. Roster-clearing and attendance interfaces need explicit high-level coverage (GAP-05/06).
- **Verification:** `tests/test_signin.py`, `test_contract.py`; live C01/C03.
- **Legacy:** REQ-ATT-01, REQ-ACCESS-01.

## HLR-DM-02 — Grunt and boss creation from difficulty

- **LLR-DM-02.1:** Separate grunt/boss creation interfaces shall accept the approved difficulty-roll input, validate it and create the appropriate enemy record.
- **LLR-DM-02.2:** Enemy difficulty modifier and any generated damage rolls shall be calculated from explicitly approved campaign tables/formulas and reported with enough input detail to verify the result.
- **LLR-DM-02.3:** Invalid inputs shall not create partial enemies, and creation shall enforce the approved DM permission.
- **Current:** `/enemy create name [health]` creates a named enemy, optionally with health. It has no difficulty/class generation and is not DM-restricted. `/gruntCreate` and `/bossCreate` are absent.
- **Decision:** Provide input ranges, difficulty formulas/tables, grunt/boss distinctions, damage/health generation, naming and persistence policy; choose lowercase command names.
- **Verification:** `tests/test_tracker.py` covers existing manual enemies only. New generation and access tests required. Damage tracking itself is GAP-04.
- **Legacy:** REQ-ENEMY-01 partial overlap.

## HLR-DM-03 — Themed encounter playlists

- **LLR-DM-03.1:** DM commands for fight, boss fight, exploration and sad/death music shall resolve their configured Spotify/catalog playlists, shuffle the selected collection and begin playback.
- **LLR-DM-03.2:** An optional selector shall select a configured collection or starting song according to one approved interface. A named start shall resolve a matching entry or return an explicit no-match/ambiguous-match result.
- **LLR-DM-03.3:** Missing configuration or source failure shall leave existing playback/queue unchanged. Access shall enforce the approved DM permission.
- **Current:** General playback/import/shuffle exists; there are no themed commands or theme-to-playlist registry.
- **Decision:** Parent mentions both optional number and name: define accepted options, shuffle versus selected-first behavior, queue replacement versus append, and ambiguous names. Choose valid lowercase command spellings.
- **Verification:** New theme selection, permission, ordering, shuffle and failure tests required; existing playlist/shuffle tests provide supporting primitives only.

## HLR-DM-04 — Party initiative

- **LLR-DM-04.1:** `/initiative` shall include exactly this server's signed-in characters and validate all required character/modifier data before any participant is rolled.
- **LLR-DM-04.2:** Each participant shall roll 2d10 plus Willpower, independent of the skill pool. Results shall sort descending, with ties by case-insensitive character name and then ID.
- **LLR-DM-04.3:** The system shall display dice, modifier, total and ordered characters, save the result until reroll and enforce the approved DM permission.
- **Current:** `dnd/initiative.py` implements the calculation/validation/snapshot. Any server member can execute it; no DM guard is present. Viewing `/turnorder` does not advance turns.
- **Decision:** Confirm the existing Willpower formula as the detailed rule; define whether only DM may reroll and how the new current-turn state uses the saved order.
- **Verification:** `tests/test_initiative.py`; add DM rejection and turn-state integration tests after policy resolution; live C06.
- **Legacy:** REQ-INIT-01.

## HLR-DM-05 — Start and pause a player's turn

- **LLR-DM-05.1:** The DM player-start interface shall offer eligible party characters and start the selected player's saved duration, updating the same current-turn state used by HLR-DATA-03.
- **LLR-DM-05.2:** The DM player-stop interface shall pause the current turn and preserve remaining time rather than discard the timer. Paused time shall not consume the remaining turn duration.
- **LLR-DM-05.3:** Starting, pausing, replacement and resumed scheduling shall not generate stale/duplicate deadline alerts and shall enforce approved DM access.
- **Current:** `/turnstart [character]` starts/replaces a countdown; `/turnstop` cancels it, losing remaining time. Neither is DM-restricted. `/playerStart` and `/playerStop` are absent.
- **Decision:** Define resume behavior, starting a paused versus different player, and whether “pauses whatever is current” means turn timer only or also music. Choose lowercase command names.
- **Verification:** `tests/test_turntimer.py` covers existing start/cancel only. New pause/resume, remaining-time, permissions and shared-state tests required.
- **Legacy:** REQ-TIME-02 partial support.

## HLR-DM-06 — Roll party turn durations

- **LLR-DM-06.1:** The turn-duration roll shall validate every signed-in participant and require numeric Decipher and Reflex modifiers before rolling any participant.
- **LLR-DM-06.2:** Each participant shall roll exactly 2d10 plus the higher of Decipher and Reflex, independent of Cool/Drool. Minutes shall equal `max(1, 1 + floor((total - 14) / 4))`.
- **LLR-DM-06.3:** Results shall display dice, chosen skill/modifier, total and minutes; save durations per server until reroll; and enforce the approved DM permission.
- **Current:** `/turntimer roll` implements calculation and persistence; totals <=17 give one minute, 18–21 two, 22–25 three. `/turntimer view` reads saved results. Any server member can roll; there is no DM guard.
- **Decision:** Confirm existing formula and DM-only access; specify whether a reroll changes an already-running turn (current behavior keeps its existing deadline).
- **Verification:** `tests/test_turntimer.py`, `test_signin.py`; add approved permission/reroll interaction tests; live C06/V02.
- **Legacy:** REQ-TIME-01.

## Maintaining the hierarchy

1. Add or change user intent in root `Requirements.md` under a stable `HLR-*` ID. Keep IDs stable on wording changes; do not recycle removed IDs.
2. Derive numbered `LLR-*` statements here with the same domain/parent number. Each must name observable behavior or a verifiable program constraint.
3. Record calculations, state scope, access, input validation, output, persistence and failure behavior where applicable. Mark unresolved policy as Decision rather than inventing rules.
4. Link source and existing/new tests. Update `docs/REQUIREMENTS.md` command inventory for actual registration changes; retain its legacy IDs until references are deliberately migrated.
5. Update `docs/REQUIREMENTS_GAPS.md` when implemented behavior has no approved parent. Proposed high-level additions are not approved merely because code implements them.
6. Record evidence separately: inspected implementation, offline test result, known defect and live acceptance. Preserve `docs/AUDIT.md` findings until their repair is verified.
7. A documentation update does not rename commands, migrate data or approve unspecified game rules. Implement those changes separately after decisions are resolved.
