"""Keep the command inventory and DM access contract tied to registration."""
import inspect
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

from discord import app_commands
import main


class ContractTests(unittest.IsolatedAsyncioTestCase):
    def test_every_registered_command_has_exactly_one_requirement_entry(self):
        text = (Path(__file__).resolve().parents[1] / 'docs' / 'REQUIREMENTS.md').read_text(encoding='utf-8')
        rows = re.findall(r'^\| `/([^`]+)` \| (REQ-[A-Z0-9-]+) \|', text, re.MULTILINE)
        requirements = set(re.findall(r'^\| (REQ-[A-Z0-9-]+) \|', text, re.MULTILINE))
        documented = [name for name, _ in rows]
        registered = {command.qualified_name for command in main.bot.tree.walk_commands()
                      if isinstance(command, app_commands.Command)}
        self.assertEqual(len(documented), len(set(documented)), 'Duplicate command inventory rows')
        self.assertEqual(set(documented), registered, 'Update the requirements inventory with command changes')
        self.assertTrue(all(identifier in requirements for _, identifier in rows), 'Unknown requirement ID')

    async def test_dm_commands_keep_runtime_and_default_permission_guards(self):
        session = main.bot.tree.get_command('session')
        self.assertTrue(session.guild_only)
        commands = (*session.commands, main.bot.tree.get_command('kickout'))
        for command in commands:
            name = command.qualified_name
            self.assertTrue(command.root_parent.default_permissions.manage_guild if command.root_parent
                            else command.default_permissions.manage_guild, name)
            self.assertTrue(command.checks, name)
            user = SimpleNamespace(permissions=SimpleNamespace(manage_guild=False))
            with self.subTest(command=name), self.assertRaises(app_commands.MissingPermissions):
                for check in command.checks:
                    result = check(user)
                    if inspect.isawaitable(result):
                        await result

    def test_archived_image_commands_stay_out_of_active_inventory(self):
        self.assertIsNone(main.bot.tree.get_command('computer'))
        self.assertIsNone(main.bot.tree.get_command('generateimage'))
