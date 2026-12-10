"""Known contract violations from docs/AUDIT.md.

Expected failures are OPEN defects, not accepted behavior. When fixing one,
remove its decorator and keep the regression test passing normally.
"""
import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
from urllib.error import HTTPError

import discord
import main
from dnd.turntimer import TurnTimers
from music.player import Player
from music.spotify_session import SpotifySession
from music.track import Track


class AuditRegressions(unittest.IsolatedAsyncioTestCase):
    @unittest.expectedFailure
    async def test_F01_music_reuses_timer_voice_connection(self):
        old = MagicMock(disconnect=AsyncMock())
        fresh = MagicMock(disconnect=AsyncMock())
        fresh.is_connected.return_value = True
        channel = SimpleNamespace(id=7, guild=SimpleNamespace(voice_client=old),
                                  connect=AsyncMock(return_value=fresh))
        player = Player(MagicMock(), 'ffmpeg')
        async def wait(*args):
            await asyncio.Event().wait()
        with patch.object(player, 'run', side_effect=wait), patch.object(player, 'watch_idle', side_effect=wait):
            try:
                await player.enqueue(channel, [Track('Song', 'Artist', 1, 'local:a', 'a.wav')], AsyncMock())
                old.disconnect.assert_not_awaited()
                self.assertIs(player.voice, old)
            finally:
                await player.close()

    @unittest.expectedFailure
    async def test_F02_music_does_not_discard_song_when_chime_is_playing(self):
        player = Player(MagicMock(), 'ffmpeg')
        player.voice = MagicMock()
        player.voice.is_connected.return_value = True
        player.voice.play.side_effect = discord.ClientException('Already playing audio.')
        player.upcoming.append(Track('Song', 'Artist', 1, 'local:a', 'a.wav'))
        notify = AsyncMock()
        with self.assertLogs(level='ERROR'), patch('music.player.discord.FFmpegPCMAudio'), \
             patch('music.player.discord.PCMVolumeTransformer'):
            await player.run(notify)
        self.assertFalse(any('Skipped' in call.args[0] for call in notify.await_args_list))

    @unittest.expectedFailure
    async def test_F03_sheet_failure_does_not_silently_spend_shinobi(self):
        with tempfile.TemporaryDirectory() as directory:
            bot = main.Bot()
            bot.tracker.path = Path(directory) / 'tracker.sqlite3'
            bot.tracker.signin(1, 10, 'A')
            bot.tracker.award_shinobi(1, 'A')
            interaction = SimpleNamespace(guild_id=1, user=SimpleNamespace(id=10),
                response=SimpleNamespace(defer=AsyncMock()), followup=SimpleNamespace(send=AsyncMock()))
            bot.abilities.load = AsyncMock(side_effect=ValueError('Sheet unavailable'))
            try:
                await bot.tree.get_command('shinobi').callback(interaction, use=True)
            except ValueError:
                pass
            self.assertTrue(interaction.followup.send.await_count or bot.tracker.party_points(1)[0][2] == 1)

    @unittest.expectedFailure
    async def test_F04_transient_spotify_refresh_failure_preserves_connection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'spotify-session.json'
            path.write_text(json.dumps({'client_id': 'C' * 32, 'refresh_token': 'dummy-audit-token'}))
            session = SpotifySession('C' * 32, path)
            with patch('spotify_export.http_json', side_effect=HTTPError('mock', 503, 'temporary', {}, None)):
                with self.assertRaises(ValueError):
                    await session.export('https://open.spotify.com/playlist/' + 'A' * 22)
            self.assertTrue(path.exists())

    @unittest.expectedFailure
    async def test_F05_warning_text_failure_does_not_cancel_voice_expiry_alert(self):
        error = discord.Forbidden(MagicMock(status=403, reason='Forbidden'),
                                  {'code': 50013, 'message': 'Missing Permissions'})
        channel = SimpleNamespace(send=AsyncMock(side_effect=error))
        with self.assertLogs(level='ERROR'), patch('dnd.turntimer.asyncio.sleep', new_callable=AsyncMock), \
             patch('dnd.turntimer.play_chime') as chime:
            await TurnTimers().countdown(1, channel, object(), {'user': 10, 'name': 'Hero'},
                                         asyncio.get_running_loop().time() + 60)
        self.assertTrue(any(call.args[1] == 'end' for call in chime.call_args_list))
