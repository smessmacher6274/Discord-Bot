# What the bot does

Reviewed 2026-11-09. This describes the repository, not a guarantee that a particular
PC or Pi is running this version. Start with [requirements](REQUIREMENTS.md),
[checks](CHECKLIST.md), and [open audit findings](AUDIT.md).

## Purpose and boundaries

The bot supports a homebrew campaign inside Discord and provides music playback.
Google Sheets supplies campaign reference data; the bot never edits the Sheet.
Local SQLite stores campaign changes. Discord voice carries music and timer chimes.
Spotify supplies playlist metadata, not audio. The owner configures one campaign
Sheet, catalog, and optional Spotify account for the whole bot installation.

```mermaid
flowchart TD
    Users[Players and DM] --> Commands[Discord slash commands]
    Commands --> Campaign[Character and campaign features]
    Campaign --> Sheets[Google Sheets: read-only references]
    Campaign --> SQLite[SQLite: separate state for each server]
    Commands --> Music[Music queue]
    Spotify[Spotify: authorized playlist metadata] --> Music
    Local[Approved local recordings] --> Music
    YouTube[YouTube: search and audio extraction] --> Music
    Music --> Voice[Discord voice connection]
    Campaign --> Timers[Turn countdowns]
    Timers --> Voice
    Timers --> Text[Discord text alerts]
```

## Campaign workflow

1. DM runs `/session start` to open attendance. Players run `/signin character:Name`.
2. `/party` shows the roster. Each user's first successful sign-in after start is
   recorded; repeat sign-ins do not change their arrival time.
3. `/skills`, `/abilities`, `/damage`, `/relic`, and `/loadout` show Sheet data.
4. `/roll` performs a skill check using the server's shared party d10 pool.
   All 10s add a die for everyone; all 1s remove a die, minimum one. `/restore`
   resets the whole party to 2d10. Modifiers remain character-specific.
5. `/dice` rolls arbitrary dice; designated damage/healing rolls can award a
   character one capped shinobi point. `/shinobi use:true` spends it.
6. `/stats` and `/enemy` commands record manually agreed changes. Rolling does
   not automatically apply damage, armor calculations, or resource costs.
7. `/initiative` rolls 2d10 + Willpower and saves an order. It does not advance turns.
8. `/turntimer roll` separately rolls 2d10 + higher of Decipher/Reflex for the roster.
   `/turnstart` runs a saved duration with start, ten-second, and expiry alerts.
9. `/signout` removes oneself. `/kickout player:@User` lets the DM remove an incorrect
   sign-in. `/session end` closes attendance, signs everyone out, and cancels the timer.

Late penalties are a DM decision. The bot records elapsed arrival time and applies
no penalty automatically. Manage Server is the implemented DM permission; merely
naming a Discord role "DM" does not grant these commands.

## Music workflow

- `/play query` resolves a local catalog title, catalog playlist/reference URL,
  direct YouTube URL, or a Spotify playlist URL. Plain song names do not initiate
  arbitrary YouTube searches.
- `/play playlist_file` accepts TXT/JSON. Entries match the local catalog first;
  unmatched entries become deferred YouTube searches when their turn arrives.
- `/spotifyplaylist` is owner-only. It obtains authorized metadata, returns private
  export files, and normally queues tracks; `autoplay:false` exports without voice.
- Music queues retain order and duplicates. Pause/resume, skip, shuffle, removal,
  and volume are explicit controls. Only a user in the bot's voice channel can
  control its music. `/queue` is a private snapshot.
- Recognized music-video labels are filtered. This is a title-based heuristic,
  not proof that every upload is an audio-only recording.

## What is saved

| Data | Survives restart? | Scope |
|---|---|---|
| Character defaults and roster | Yes, until sign-out/session end | Server + user |
| Attendance and session start/end | Yes | Server + session + user |
| Stats, baselines, shinobi points | Yes | Server + character |
| Cool/Drool pool | Yes | One shared pool per server |
| Enemy health setup and damage contributions | Yes | Server + enemy |
| Latest initiative and turn-duration rolls | Yes | Server |
| Spotify refresh token | Yes, if its data folder persists | One account per installation |
| Running countdown, music queue, music volume, Sheet cache | No | In memory |

Signing out or ending a session does not reset stats, shinobi points, Cool/Drool,
enemies, initiative, or saved turn durations. A new session does not roll fresh
combat values automatically. See the policy questions in [requirements](REQUIREMENTS.md).

## Evidence and limits

Offline tests verify parsing, storage, command behavior, and mocked audio calls.
The user confirmed the PC test chime was audible. Pi audibility remains unresolved;
voice connection success and packet send counters do not prove listener receipt.
Simultaneous music/timer behavior has confirmed defects, recorded in [the audit](AUDIT.md).
No live Discord, Spotify, Google Sheets, or Pi test was performed during this audit.

AI image generation is archived and not registered as a command. Discord `!` prefix
commands are not the supported interface; the active commands are slash commands.
