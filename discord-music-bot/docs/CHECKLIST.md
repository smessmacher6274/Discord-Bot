# Verification and release checks

Use [root high-level intent](../Requirements.md) and its
[low-level derivation](LOW_LEVEL_REQUIREMENTS.md) for requirements traceability.
Record missing parents and unresolved differences in [coverage gaps](REQUIREMENTS_GAPS.md).
Use [the existing requirements](REQUIREMENTS.md) as the implementation baseline and [audit](AUDIT.md)
as the open-defect list. Record date, host, git commit, dirty/clean tree, dependency
versions, test results, manual evidence and unresolved findings for each release.

## Every change

`.github/workflows/checks.yml` runs the offline suite and current-commit whitespace
check on pushes and pull requests. Hosted execution still needs verification after
push; branch protection is not configured by this file. Run the broader local
`git diff --check` before committing as well.

- [ ] Name affected requirement IDs before changing behavior.
- [ ] Link the high-level parent, numbered low-level requirements and relevant tests/evidence; record unresolved rules rather than assuming them. Retain legacy IDs while existing tests reference them.
- [ ] Read the relevant modules and existing helpers; check for duplicated responsibilities.
- [ ] Check error paths, permissions, privacy, cross-server state and restart behavior.
- [ ] For a bug, add a test of the user-visible failure, especially across modules.
- [ ] Update command inventory and `/help` when command/options/policy change.
- [ ] Run the complete offline suite; explain skips and expected failures separately.
- [ ] Run `git diff --check`; review only intended changes; do not stage data/secrets.
- [ ] State what was tested offline and what still needs live verification.

PowerShell, from the repository:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
git diff --check
git status --short
```

WSL using the existing Windows environment:

```bash
./.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Direct Linux uses `.venv/bin/python`. Do not copy a Windows venv to Linux.
During this audit Windows sandboxing blocked asyncio's local socket setup; tests
were run outside that sandbox using the bundled Python runtime and existing
packages. That workaround is an audit environment detail, not a production setup.

`tests/test_contract.py` rejects undocumented registered commands, stale inventory
entries and missing runtime DM guards. `tests/test_audit_regressions.py` contains
five known expected failures (F01–F05). **Do not treat expected failures as passed
requirements.** Remove the matching decorator when repairing a defect; an
unexpected success prompts review rather than silently closing it.

## Live campaign acceptance

Use a test server/characters and record starting values before changing real state.

| Check | Steps | Required observation |
|---|---|---|
| C01 Permissions | Ordinary user tries `/session start`, `/session end`, and `/kickout`; DM repeats | User rejected without mutation; DM succeeds |
| C02 Roster and corrections | Sign in A; try occupied A from another user; switch/signout/kickout | One occupant; slots freed; other server unaffected; original attendance preserved |
| C03 Attendance | Start; sign in after known delay; repeat/switch; end; sign in; start new session | First arrival unchanged; history remains; closed session gets no new arrival; new session records new first arrival |
| C04 Skill rules | Use deterministic offline tests for all-10/all-1; live ordinary rolls from two characters; restore | Shared pool, character-specific modifier, minimum 1; restore party to 2 independently of Sheet |
| C05 Stats and points | Record baselines; subtract/add; party view; reset; award/spend point | Exact current/baseline values; cap 1; no double spend; rolls do not apply damage |
| C06 Initiative/durations | Roll roster; compare modifier choice and totals; view saved results | Independent fixed 2d10 systems; correct time bands; no Cool/Drool changes |
| C07 Restart/state | Save state; stop; back up data; restart same host | Stats/points/attendance/pool/saved rolls remain; active timer/music queue do not |
| C08 Privacy | Run private and Show lookups from two accounts | Only intended users see private responses; timer target ping only; no broad mentions |

## Live voice and music acceptance — run on each intended host

- [ ] V01: `/turntimer sound` is audible to two listeners; compare attached WAV.
      Save diagnostic response and timestamp. Silence despite packet attempts remains a failure.
- [ ] V02: full countdown: audible start, warning near ten seconds remaining, expiry;
      matching text alerts; stop/replacement yields no stale later notifications.
- [ ] V03: play a local known-good recording, then direct official-audio YouTube;
      distinguish decode/network errors from listener volume/mute settings.
- [ ] V04: start timer, then music; start music, then timer; start a song during the
      chime; change tracks across warning/expiry. Neither feature loses connection/audio/queue.
      **Known F01/F02 failures; do not mark accepted without repair.**
- [ ] V05: pause/resume/skip/shuffle/remove; idle timeout; active timer during idle
      cleanup; wrong-channel user rejected; second guild remains unaffected.
- [ ] V06: remove Send Messages permission while timer runs, retaining voice access;
      confirm expiry voice still occurs. **Known F05 failure.** Restore permissions.
- [ ] V07: labelled music video rejected for direct URL and imported search; official
      audio accepted. Record unlabelled-content limitation, not an absolute guarantee.

## Spotify acceptance

- [ ] S01: non-owner rejected; owner gets private link; no tokens printed in logs.
- [ ] S02: Windows-hosted bot authorizes in same PC browser, without SSH tunnel.
- [ ] S03: host-networked Pi authorizes using Windows PowerShell tunnel:
      `ssh -N -L 8888:127.0.0.1:8888 cochiloco@cochilocopi`. Replace the account/host
      if different. Do not run the tunnel on the Pi itself.
- [ ] S04: second export while pending is rejected clearly; completion/timeout releases lock.
- [ ] S05: successful export preserves order/duplicates, autoplay queues once, export-only needs no voice.
- [ ] S06: restart reuses saved refresh token; disconnect deletes cache; rotation persists.
      Do not use intentional live revocation/server failures to replace mocked F04 regression.

## Deploy or move hosts

1. Confirm source changes are committed/pushed before telling another host to pull.
2. Stop the currently active host. Verify the other host is not running the same token.
3. Back up `data/tracker.sqlite3` while stopped. Copy this database for continuity
   when moving hosts; a Git pull does not move campaign data. Treat Spotify's
   saved connection as a credential; copy only if deliberately moving that account.
4. Record `git rev-parse --short HEAD`, `git status --short`, dependency versions and
   intended `.env` host-specific paths. Never paste the bot token or refresh token.
5. PC PowerShell: `.\.venv\Scripts\python.exe -u main.py`; WSL with Windows venv:
   `./.venv/Scripts/python.exe -u main.py`. Ctrl+C stops foreground execution.
6. Pi Docker workflow used in this chat: `git pull`, then `docker compose up -d --build`.
   Verify Pi-local Compose configuration and persistent data mounts first: it is
   **not versioned in this checkout**. `docker stop discord-bot-bot-1` stops that container;
   it is different from `bash bot.sh stop` for a direct-process installation.
7. Read fresh timestamped logs; verify command sync, then repeat V01 and a campaign
   smoke test. `python -m discord --version` and `ffmpeg -version` are dependency
   diagnostics, not proof of audible playback.
8. On failure, stop the new instance before reverting source/image. Preserve the
   data backup and review schema compatibility before reusing a newer database.

## Release evidence template

```text
Date / reviewer:
Host / environment:
Commit / dirty changes / deployment source:
Data backup / mount checked:
Affected requirement IDs:
Offline: total / passed / skipped / expected failures / failures / errors:
Live check IDs and observations:
Open finding IDs / accepted limitations:
Rollback plan:
```
