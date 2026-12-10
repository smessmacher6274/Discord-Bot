# Code audit — 2026-11-09

## Scope and evidence

Audited working tree based on commit `3cfad58`, including eight pre-existing modified
files (timer diagnostics and music-video filtering). Reviewed runtime command
registration, campaign services, SQLite state, music/voice lifecycle, Spotify,
launcher, docs and tests. Secrets and live databases were not inspected. This is
an engineering behavior/maintainability audit, not a penetration test.

Baseline run: **158 discovered, 153 passed, 5 archived image-command tests skipped,
zero failures/errors**. No network integration or live voice test was run.
Five isolated mocked reproductions confirmed F01–F05. They are now expressed as
desired-behavior regression tests in `tests/test_audit_regressions.py`, marked
expected failures until corrected. Expected failures are open defects, not passes.

Final verification after adding audit/contract checks: **166 discovered: 156 passed,
5 skipped, 5 expected failures; zero unexpected failures/errors/successes**. The
five expected failures correspond exactly to F01–F05. Hosted CI remains unrun.

No runtime code was changed as part of this audit. Documentation, a contract
inventory guard, and known-defect regression checks were added. Existing docs were
corrected where their status contradicted the code.

## Findings

### F01 — P1: music invalidates a running timer's voice client

Source: [music/player.py](../music/player.py), `_enqueue`, lines 27–30;
[dnd/turntimer.py](../dnd/turntimer.py), `timer_voice` and `countdown`.

Trigger: start a timer while music has no stored player voice, then enqueue music.
Music takes `channel.guild.voice_client`, disconnects it and creates another.
The timer continues holding the disconnected object; subsequent chimes fail.
Offline reproduction confirmed the old client's disconnect and its replacement.
This explains a possible mixed-use failure; it does **not** establish the cause
of the user's Pi silence during a standalone timer.

Required fix: one guild voice coordinator used by both music and timers. Reuse
the same-channel connection; serialize reconnect/disconnect across features.
Regression: `test_F01_music_reuses_timer_voice_connection`. Contract: REQ-VOICE-01.

### F02 — P1: a playing chime can discard a music track

Source: [music/player.py](../music/player.py), `run`, line 101;
[dnd/turntimer.py](../dnd/turntimer.py), `play_chime`.

Trigger: music runner calls `voice.play` while the same client is playing a
standalone timer chime. The audio player rejects concurrent playback. The generic
failure handler reports the song as skipped and removes it from the queue.
Existing mixer tests only test adding a chime to music, not music arriving during
a chime. Mocked reproduction confirmed track loss.

Required fix: coordinate audio-source ownership/transition; defer or mix new music
without losing the pending song. A busy chime is not a permanent song failure.
Regression: `test_F02_music_does_not_discard_song_when_chime_is_playing`.
Contract: REQ-VOICE-01 / REQ-MUSIC-02.

### F03 — P2: shinobi use commits before a fallible Sheet read

Source: [dnd/dice.py](../dnd/dice.py), `shinobi`, lines 46–49.

Trigger: a signed-in character owns one point; `/shinobi use:true` spends it, then
the roster-name lookup fails because the Sheet cannot be loaded. User gets an
error, no spending confirmation, and zero points remain. Reproduction confirmed.

Required fix: load required display prerequisites before mutation or provide a
successful spend response using stable IDs when optional names are unavailable.
Do not blindly retry mutations after response failure.
Regression: `test_F03_sheet_failure_does_not_silently_spend_shinobi`.
Contract: REQ-SHIN-01 / REQ-CORE-02.

### F04 — P2: temporary Spotify refresh failure deletes saved authorization

Source: [spotify_export.py](../spotify_export.py), `SpotifyClient.refresh`, line 107;
[music/spotify_session.py](../music/spotify_session.py), `export`, line 83.

All token endpoint HTTP errors become an "expired or revoked" error. The session
matches that wording and deletes the cached refresh token. A mocked HTTP 503
therefore loses a reusable connection and forces browser sign-in.

Required fix: distinguish invalid authorization from rate limits/server failures
using structured error types; preserve tokens on transient failures. Avoid
exception-message substring tests as control flow.
Regression: `test_F04_transient_spotify_refresh_failure_preserves_connection`.
Contract: REQ-SPOT-01.

### F05 — P2: warning text failure cancels later sound/expiry alerts

Source: [dnd/turntimer.py](../dnd/turntimer.py), `countdown`, lines 203–215.

`announce` sends text before trying audio. A Forbidden/HTTP exception at the
ten-second warning escapes to the outer countdown catch and ends the task.
Neither the warning chime nor the expiry chime is attempted. Reproduced with a
mocked missing text permission while voice would otherwise be usable.

Required fix: isolate each notification path and each deadline; text failure
must not cancel independent voice alerts, and vice versa.
Regression: `test_F05_warning_text_failure_does_not_cancel_voice_expiry_alert`.
Contract: REQ-TIME-02.

### F06 — P2: character-only actions depend on unrelated ability tabs

Source: [main.py](../main.py), sign-in/dice service registration;
[dnd/signin.py](../dnd/signin.py), `signin`, line 87;
[dnd/abilities.py](../dnd/abilities.py), `load`, line 142.

Sign-in, attendance names, party names, and shinobi lookups use the full ability
catalog service. Missing/invalid ability or assignment data can block sign-in even
when the Characters tab is valid, making late-arrival recording depend on unrelated
content. Confirmed by call-path inspection, not a separate network reproduction.

Required fix: a character-only catalog boundary, reused by domain services.
Add a regression with valid Characters and invalid Abilities/Assignments; sign-in
must still record arrival. Contract: REQ-SHEET-01 / REQ-ATT-01.

### F07 — P2: stop/status requires the Linux venv; deployment is not reproducible here

Source: [bot.sh](../bot.sh), lines 70–74. No tracked Dockerfile/Compose/CI files
were present in this checkout (`git ls-files` inspection).

The launcher exits before discovering processes if `.venv/bin/python` is missing,
even for stop/status. This matches the earlier Pi stop failure. It also cannot
be the controller for the separately deployed Docker container. Docker commands
used in this chat rely on Pi-local deployment files not captured here.

Required fix: split process discovery/stop from start prerequisites. Document and
version the actual deployment definition after inspecting the Pi; do not invent
its image, mount, or restart policy. Include a release fingerprint and data backup
procedure. Contract: REQ-OPS-01 / REQ-OPS-02. Live host inspection still needed.

### F08 — P2: status documentation has drifted from implemented behavior

At audit start, `IMPLEMENTATION_STATUS.md` claimed seven commands, no game
calculations/tracker writes, obsolete test counts and memory-only Spotify tokens.
README also described the old Spotify sign-in model. There are now **46 registered
leaf commands** and persisted refresh tokens. These discrepancies can cause
incorrect deployment and verification advice.

Documentation corrected in this audit; command inventory is now checked against
registration. Counts remain dated snapshots rather than permanent guarantees.
Contract: REQ-OPS-01 / REQ-UX-01.

### F09 — P2 limitation: "always skip music videos" is not fully enforceable by current filter

Source: [providers/youtube.py](../providers/youtube.py), `is_music_video`, `choose_match`, `extract`.
Recognized labels are excluded and official audio/Topic results preferred.
Unlabelled uploads still pass; the content itself is not classified. Existing
matching and filter tests pass, but do not establish an absolute audio-only policy.

Decision required: accept heuristic filtering, or reject uploads without positive
audio evidence and accept more unavailable tracks. Even metadata-based allowlists
are not content proof. Do not describe the heuristic as a guarantee.
Contract: REQ-MUSIC-03.

## Duplication and test weaknesses

- Voice lifecycle duplication is already a correctness problem (F01/F02); fix first.
- Autocomplete, Sheet caching, numeric parsing, long responses and UI error handling
  are repeated with subtle differences; see [architecture](ARCHITECTURE.md).
- Global `main.bot` couples music/Spotify command handlers to one instance and
  makes tests rely on patching globals. Separate construction/registration later.
- Schema creation runs on every tracker transaction, and reads use `BEGIN IMMEDIATE`.
  This is unnecessary write-lock pressure, not a reproduced data-loss defect.
- `skill_dice` is obsolete storage; archived images and provider stubs remain.
  Removal needs a documented compatibility/data decision, not opportunistic deletion.
- Some mocks verify calls without simulating source-thread/network completion.
  The timer sleep test mocks time passing, so it checks deadlines passed to sleep,
  not a real ten-second/expiry interval. Add a controllable clock and mixed-use tests.
- At audit start there was no checked-in CI. This audit adds a GitHub Actions
  workflow for the offline suite/whitespace checks on push and pull request. Its
  hosted execution is unverified until pushed; it cannot verify live audio.
- Dependency ranges exist without an exact lockfile. Record installed versions
  when comparing PC/Pi results; identical source need not imply identical libraries.

## Repair order

1. F01/F02: shared voice coordinator, with both directions of music/chime coexistence.
2. F05/F03: independent alert paths and safe ordering around resource mutations.
3. F04/F06: structured Spotify errors and character-only Sheet boundary.
4. F07: verified PC/Pi deployment and backup/restore instructions, then CI.
5. Reduce repeated helpers only after the behavior regressions pass. Resolve F09 policy.

Acceptance must include real PC **and Pi** voice tests. A passing offline suite,
a connected gateway, or successful send counters do not close an audibility defect.
