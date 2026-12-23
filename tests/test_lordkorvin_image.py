import importlib
import logging
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, mock_open, patch


with patch('builtins.open', mock_open(read_data='{"bot_token":"test","command_prefix":"!"}')), \
     patch('logging.FileHandler', return_value=logging.NullHandler()), patch('logging.basicConfig'):
    bot_module = importlib.import_module('bot')


class LordkorvinImageTests(unittest.IsolatedAsyncioTestCase):
    async def test_mention_uses_the_birthday_image_only_on_december_25_in_almaty(self):
        cases = [
            ('2026-12-24T18:59:59+00:00', 'lordkorvin.jpg'),
            ('2026-12-24T19:00:00+00:00', 'lordkorvin_birthday.png'),
            ('2026-12-25T18:59:59+00:00', 'lordkorvin_birthday.png'),
            ('2026-12-25T19:00:00+00:00', 'lordkorvin.jpg'),
            ('2027-12-25T00:00:00+00:00', 'lordkorvin_birthday.png'),
            ('2027-06-25T00:00:00+00:00', 'lordkorvin.jpg'),
        ]
        with patch.object(bot_module, 'handle_voice_pull_message', AsyncMock()), \
             patch.object(bot_module.bot, 'process_commands', AsyncMock()):
            for timestamp, expected_filename in cases:
                with self.subTest(timestamp=timestamp):
                    message = SimpleNamespace(
                        author=SimpleNamespace(bot=False),
                        content=f'<@{bot_module.LORDKORVIN_ID}>',
                        mentions=[SimpleNamespace(id=bot_module.LORDKORVIN_ID)],
                        created_at=datetime.fromisoformat(timestamp),
                        channel=SimpleNamespace(send=AsyncMock()),
                    )

                    await bot_module.on_message(message)

                    message.channel.send.assert_awaited_once()
                    attachment = message.channel.send.await_args.kwargs['file']
                    try:
                        self.assertEqual(attachment.filename, expected_filename)
                    finally:
                        attachment.close()
