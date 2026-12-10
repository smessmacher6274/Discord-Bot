# How the bot works internally

Reviewed 2026-11-09. [Overview](OVERVIEW.md) explains user workflows;
[requirements](REQUIREMENTS.md) defines their expected outcomes.

## Startup and ownership

`config.py` loads `.env`. `main.py` creates the local/YouTube provider router,
resolver, and a module-global `bot = Bot()` at import time. `Bot.__init__` registers
campaign commands and constructs Sheet services, the tracker, Spotify session,
and timer manager. Music command decorators register against that global bot.
The `__main__` block checks token and FFmpeg presence, then runs Discord.

`setup_hook` attempts to load the ability catalog, copies global commands into
every installed guild, and syncs them. Newly joined guilds are synced too.
`DISCORD_GUILD_ID` is parsed but does not restrict registration in this code.

Shutdown cancels timer tasks, clears in-memory Spotify credentials while preserving
the refresh-token cache, closes music players, then closes the Discord client.

## Module responsibilities

| Module | Responsibility and important boundaries |
|---|---|
| `main.py` | Composition, global music/Spotify commands, queue view, shared command error handler |
| `dnd/abilities.py` | CSV validation, character/ability joins, HTTP Sheet reader, 60-second caches |
| `dnd/commands.py` | Ability dropdown/pagination and refresh UI |
| `dnd/skills.py` | Skills parsing, modifier autocomplete, `/roll`, shared-pool `/restore` |
| `dnd/signin.py` | Default-character resolution, roster, attendance, DM session controls |
| `dnd/tracker.py` | SQLite transactions, stats, enemy hits, points, attendance, saved rolls; also tracker commands |
| `dnd/dice.py` | Custom rolls and shinobi commands |
| `dnd/initiative.py` | Validate roster, roll/sort initiative, save readable snapshot |
| `dnd/turntimer.py` | Turn-time rolls, timer tasks, PCM chimes/mixing, voice connection, diagnostics |
| `dnd/damage.py`, `relics.py`, `loadout.py` | Independent Sheet-backed reference services and commands |
| `dnd/help.py`, `visibility.py` | User help and explicit Show/Hide options |
| `music/queue_manager.py`, `track.py` | Per-guild queue primitives and immutable track records |
| `music/player.py` | Voice lifecycle, queue runner, audio thread completion, FFmpeg, idle disconnect |
| `music/resolver.py`, `playlist_import.py` | Input routing, playlist validation/order, deferred searches |
| `providers/licensed_audio.py` | Approved catalog files; path containment and attribution metadata |
| `providers/youtube.py`, `router.py` | URL validation, bounded yt-dlp extraction/search, matching/filtering |
| `music/spotify_session.py` | Owner's cached refresh token, authorization lock, async-to-thread boundary |
| `spotify_export.py` | PKCE callback, token refresh, authorized playlist paging, chunked exports; standalone CLI |
| `bot.sh` | Windows/WSL/Linux direct-process launcher; not a Docker controller |
| `services/image_generation.py` | Archived service; no active startup/command wiring |

## Request and storage paths

Typical campaign request: Discord command -> defer -> resolve character/roster ->
load and validate Sheet data -> `asyncio.to_thread` for tracker transaction ->
render public/private response. Sheet access uses aiohttp with timeouts and a 2 MB
limit per tab. Refresh publishes only fully validated data. Individual service
caches may represent different fetch moments; no cross-tab installation-wide snapshot exists.

`Tracker.transaction()` opens SQLite (15-second timeout), executes `CREATE TABLE IF
NOT EXISTS` statements, takes `BEGIN IMMEDIATE`, commits or rolls back, and closes.
This serializes tracker mutations. Even reads take a write reservation and run
schema initialization. SQL parameters bind user data.

Tables: `signins`, `attendance_sessions`, `attendance_entries`, `attendance_closures`,
`resources`, `shinobi_points`, `party_skill_dice`, `enemies`, `hits`,
`initiative_orders`, `turn_durations`. Old `skill_dice` rows remain but are unused.
No schema-version/migration framework or retention policy exists yet.

First arrival has primary key `(session,user)`. Character switching preserves the
original attendance entry, including its original character. Roster uniqueness is
`(guild,user)` and `(guild,character)`. Starting another attendance session closes
older unclosed sessions. Sign-in can still select a default after closure, but adds
no new attendance until another `/session start`.

Skill dice are generated and updated within one SQLite transaction. Publication to
Discord occurs afterward; a failed send does not roll back an already committed
change. Future retry design must distinguish persistence from acknowledgement.

## Voice and scheduling

Music has `bot.players[guild]`, a queue lock, lifecycle lock, player task, and idle
watcher. yt-dlp runs in subprocesses from worker threads; a process-wide semaphore
permits two concurrent extractions/searches. FFmpeg produces PCM. discord.py's
audio thread reads the source and invokes an `after` callback; the callback bridges
back to asyncio to advance the queue. Stream URLs are refreshed at playback.

Timers have `bot.turn_timers.tasks[guild]` and a separate per-guild lock. Durations
are saved separately from active countdowns. Deadlines use the monotonic event-loop
clock. A replacement cancels the prior task. Chimes are 48 kHz, stereo, 16-bit PCM;
`ChimeSource` mixes with an existing PCM music source under a threading lock.
The sound test adds frame/peak/queue/packet/encryption diagnostics and a WAV reference.

**Architectural gap:** timer voice uses `guild.voice_client`; music also stores its
own `Player.voice` and can disconnect/recreate the guild client. These locks are
independent. A timer captures a voice object, not a durable voice manager. A short
standalone chime also occupies Discord's only audio player. See F01/F02/F05 in the audit.

## Spotify and credentials

Bot commands check application ownership before reading the shared personal Spotify
account. PKCE state and verifier are generated per authorization. Callback listens
on port 8888 (loopback by default), and the private Discord link opens on the user's
browser. Worker-thread callback delivery is marshalled to the event loop.
Host-networked Pi use needs a Windows-to-Pi SSH tunnel; Windows-hosted bot use does not.

Only client ID and refresh token are stored in `data/spotify-session.json`. Save is
an atomic file replacement; POSIX file mode is 0600. Access tokens remain in memory.
Rotated refresh tokens are saved. `/spotifydisconnect` deletes the cache. Standalone
CLI authorization remains memory-only. The session lock rejects overlapping requests.
HTTP/retry failure classification still needs correction (F04).

## Duplication and cleanup boundaries

| Repeated concern | Current locations | Recommended boundary |
|---|---|---|
| Voice connect/channel checks/cleanup | `main.py`, `music/player.py`, `dnd/turntimer.py` | One guild voice coordinator; fix behavior before extracting helpers |
| Character autocomplete/defaults | signin, skills, abilities, loadouts, tracker, timer | Common character catalog and autocomplete adapter, preserving per-command filters |
| Cache refresh/load/publish | AbilityService subclasses | Generic CSV fetch/cache component plus domain-specific parsers |
| Whole-number skill parsing | skills, initiative, timer, baseline parsing | Named parsers with explicit signed/nonnegative/range policies |
| Long responses/files/cleanup | tracker, skills, abilities, damage, relics, loadouts, signin | Shared text/embed/file sender with explicit privacy and mention policy |
| Error responses | `main.command_error`, `AbilityView.on_error`, queue view | One safe responder for expired interactions and permission failures |

Do not merge different dice systems or all roll routines just because they use
randomness. Their state effects differ. Do not treat permission/visibility
differences as duplication to remove. The unused provider protocol/Spotify stub
and archived image code are cleanup candidates, not operational defects.
