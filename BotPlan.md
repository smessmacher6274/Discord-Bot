# Discord Music Bot — Implementation Plan

## 1. Project Overview

Build a lightweight Discord music bot that joins a voice channel and plays music for users.

The bot should accept individual songs and playlists, preferably through one `/play` command.

Spotify integration is desirable because the user already has Spotify Premium and existing playlists. However, Spotify must not be a hard dependency. The bot should work without Spotify using other supported music sources.

**Primary objectives:**
- Free to run locally on Windows.
- Simple Discord slash commands.
- Support individual songs and full playlists.
- Maintain a music queue per Discord server.
- Stream audio into Discord voice channels.
- Avoid paid APIs wherever possible.
- Keep the code modular and easy to extend.

## 2. Required Commands

| Command | Description |
|---|---|
| `/play <query>` | Play a song, URL, or playlist |
| `/pause` | Pause the current song |
| `/resume` | Resume playback |
| `/queue` | Display the current song and upcoming queue |
| `/removeall` | Clear all upcoming songs |
| `/removeindex <index>` | Remove a song at a specified queue position |
| `/volume <0-100>` | Set playback volume |

### `/play`

The command should automatically identify the input type.

Supported inputs:
- Song title and artist.
- Spotify song URL.
- Spotify playlist URL.
- Direct URL to an authorized audio source.
- Supported playlist URL from another provider.

Examples:

```text
/play Daft Punk - One More Time
/play https://open.spotify.com/track/...
/play https://open.spotify.com/playlist/...
```

Expected behavior:

1. Determine whether the input is a search query, track URL, or playlist URL.
2. Resolve the requested song or playlist metadata.
3. Find an authorized playable audio source.
4. Join the user's voice channel if not already connected.
5. Begin playback if idle; otherwise append tracks to the queue.
6. Automatically play the next song when the current song ends.

For playlists, preserve the original track order.

### `/pause` and `/resume`

Pause and resume the current playback without modifying the queue.

### `/queue`

Display:
- Currently playing song.
- Upcoming songs with numbered positions.
- Song titles and artists.
- Duration where available.
- Total queued songs.

For long queues, use Discord pagination.

### `/removeall`

Remove all upcoming tracks.

The currently playing song should continue uninterrupted.

### `/removeindex <index>`

Remove one song from the upcoming queue using its displayed index.

Queue numbering begins at 1. The currently playing song is not included in the removable indices.

Example:

```text
/removeindex 3
```

### `/volume <0-100>`

Adjust the current server's playback volume.

- `0` = muted.
- `50` = default.
- `100` = maximum configured volume.

Volume changes should apply immediately.

## 3. Music Source Architecture

Separate music discovery, metadata retrieval, and audio playback.

### Spotify Integration (Optional)

Use the Spotify Web API for:
- Identifying songs from Spotify URLs.
- Retrieving song metadata.
- Reading authorized Spotify playlists.
- Preserving playlist order.

The user has Spotify Premium.

Spotify must not be used as a direct audio source for Discord. Spotify's Web API does not provide unrestricted audio streaming or redistribution rights.

Spotify's 2026 Development Mode restrictions must be considered, including limited users and playlist endpoint availability. In particular, playlist contents may only be available for playlists owned or collaborated on by the authorized user.

If Spotify integration is unavailable, other bot functionality must remain operational.

### Audio Provider System

Create a modular provider interface with methods similar to:

```python
search(query)
resolve(url)
get_stream(track)
```

Each provider should return standardized track information.

Suggested track model:

```python
Track(
    title,
    artist,
    duration,
    source_url,
    stream_url,
    requested_by
)
```

Provider selection criteria:

1. Free or low-cost access.
2. Explicit permission for the intended streaming use.
3. Reasonable catalog coverage.
4. Reliable audio delivery.
5. Stable documented APIs.

Evaluate licensed music sources such as Jamendo, royalty-free catalogs, and user-owned audio files.

**Important:** Do not assume that a free API permits rebroadcasting music in Discord. Verify provider licensing and terms before integration.

If a song cannot be played legally or technically, report it as unavailable rather than silently substituting an unrelated recording.

Cross-service matching using Spotify metadata must also pass a Spotify developer-policy review before implementation.

## 4. Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Discord API | discord.py |
| Voice playback | Discord VoiceClient |
| Audio processing | FFmpeg |
| Spotify metadata | Spotify Web API |
| HTTP requests | aiohttp |
| Configuration | Environment variables |
| Initial hosting | Windows PC |
| Future hosting | Linux VPS or Docker |

Install the Discord library with voice support.

Keep dependencies minimal.

## 5. Project Structure

```text
discord-music-bot/
│
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── commands/
│   ├── play.py
│   ├── playback.py
│   ├── queue.py
│   └── volume.py
│
├── music/
│   ├── player.py
│   ├── queue_manager.py
│   ├── track.py
│   └── resolver.py
│
├── providers/
│   ├── base.py
│   ├── spotify.py
│   └── licensed_audio.py
│
└── tests/
    ├── test_queue.py
    ├── test_resolver.py
    └── test_commands.py
```

## 6. Playback and Queue Management

Maintain independent playback state for each Discord server.

Each server should have:
- A voice connection.
- A current track.
- An upcoming track queue.
- A volume setting.
- A playback state.
- A queue-processing task.

### Required behavior

- Only one song plays at a time per server.
- New requests append to the existing queue.
- Playlist imports preserve song order.
- Playback automatically advances after a song ends.
- Queue modifications do not interrupt the current song.
- Playback errors do not permanently stop queue processing.
- Concurrent commands cannot corrupt queue state.
- Failed tracks are skipped with a useful error message.
- The bot should reconnect or recover gracefully from voice connection failures.

Initial queue storage may be in memory. Database persistence is unnecessary for version 1.

## 7. Discord Voice Behavior

When `/play` is called:

1. Confirm the user is in a voice channel.
2. Connect to that channel.
3. Resolve the requested audio.
4. Start playback or enqueue the result.

If the bot is already playing, subsequent requests should add tracks without restarting playback.

Recommended additional commands for a later iteration:

- `/skip` — Skip the current song.
- `/stop` — Stop playback and clear the queue.
- `/leave` — Disconnect from the voice channel.
- `/shuffle` — Shuffle upcoming tracks.
- `/loop` — Repeat the current track or queue.

The initial implementation should prioritize the seven required commands.

## 8. Configuration and Security

Store credentials in environment variables.

```env
DISCORD_BOT_TOKEN=
DISCORD_GUILD_ID=
SPOTIFY_CLIENT_ID=
SPOTIFY_CLIENT_SECRET=
```

Requirements:
- Never hardcode tokens.
- Never commit `.env` to Git.
- Use the minimum Discord permissions necessary.
- Use appropriate OAuth authorization for private Spotify playlists.
- Do not log access tokens.
- Validate all user-supplied URLs.
- Do not execute arbitrary shell commands from Discord input.
- Restrict access to approved audio sources.
- Apply timeouts and rate limits to external requests.

## 9. Implementation Phases

### Phase 1 — Discord Bot Foundation

- [ ] Create Discord application.
- [ ] Configure bot permissions.
- [ ] Implement slash command registration.
- [ ] Implement voice channel connection.
- [ ] Verify playback of a permitted test audio file.

**Acceptance criteria:** The bot joins a voice channel and successfully plays audio.

### Phase 2 — Queue and Playback Controls

- [ ] Implement `/play`.
- [ ] Implement `/pause`.
- [ ] Implement `/resume`.
- [ ] Implement `/queue`.
- [ ] Implement `/removeall`.
- [ ] Implement `/removeindex`.
- [ ] Implement `/volume`.
- [ ] Implement automatic queue advancement.
- [ ] Implement independent server queues.

**Acceptance criteria:** All required commands work using authorized audio files.

### Phase 3 — Music Discovery

- [ ] Research free, authorized audio providers.
- [ ] Select an initial provider.
- [ ] Implement song search.
- [ ] Implement track resolution.
- [ ] Handle unavailable songs.
- [ ] Support provider-specific playlist URLs where available.

**Acceptance criteria:** Users can request playable music without manually supplying audio files.

### Phase 4 — Spotify Integration

- [ ] Register Spotify developer application.
- [ ] Configure OAuth where required.
- [ ] Support Spotify track URLs.
- [ ] Support accessible Spotify playlists.
- [ ] Retrieve playlist items in order.
- [ ] Validate Spotify's developer-policy requirements for cross-service matching.
- [ ] Resolve eligible tracks against authorized audio providers.
- [ ] Report unavailable tracks clearly.
- [ ] Handle API rate limits and expired tokens.

**Acceptance criteria:** An authorized Spotify playlist can be imported and eligible tracks can be played through permitted sources, without relying on Spotify for audio streaming.

### Phase 5 — Testing and Reliability

- [ ] Test single-track playback.
- [ ] Test large playlists.
- [ ] Test queue modification during playback.
- [ ] Test pause and resume.
- [ ] Test volume changes.
- [ ] Test unavailable songs.
- [ ] Test voice disconnects.
- [ ] Test simultaneous requests.
- [ ] Test multiple Discord servers.
- [ ] Test Spotify authorization failures.
- [ ] Test graceful shutdown.

### Phase 6 — Deployment

Initially run the bot locally on Windows.

Provide:
- Dependency installation instructions.
- Environment configuration instructions.
- Discord bot invitation instructions.
- Start and stop commands.
- Troubleshooting documentation.

Optionally add Docker support for future 24/7 hosting.

## 10. Definition of Done

The project is complete when:

1. The user can invite the bot to a Discord server.
2. `/play` can accept a song query or supported URL.
3. The bot can join a voice channel and play authorized audio.
4. The queue automatically advances.
5. All seven required commands work.
6. Multiple Discord servers maintain separate queues.
7. Invalid commands and unavailable tracks are handled cleanly.
8. The bot can run locally without paid hosting.
9. Spotify integration works for eligible tracks and playlists if policy and API access permit.
10. The README explains installation, configuration, operation, and limitations.

## 11. Development Priorities

**Priority 1:** Reliable Discord voice playback and queue controls.

**Priority 2:** Free, authorized music discovery and playback.

**Priority 3:** Spotify song and playlist URL support.

**Priority 4:** Additional commands, improved queue UI, and optional 24/7 hosting.

The project should remain usable even if Spotify integration or an external audio provider becomes unavailable.
