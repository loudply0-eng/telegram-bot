import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock

import bot


def make_update(user_id, text="hello"):
    message = SimpleNamespace(text=text, reply_text=AsyncMock())
    return SimpleNamespace(
        effective_user=SimpleNamespace(id=user_id),
        effective_message=message,
        message=message,
    )


def make_context():
    return SimpleNamespace(bot=SimpleNamespace(send_message=AsyncMock()))


class BotHandlerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        bot.waiting_users.clear()
        bot.active_chats.clear()

    async def test_start_adds_user_to_waiting_queue(self):
        update = make_update(101)
        context = make_context()

        await bot.start(update, context)

        self.assertEqual(bot.waiting_users, [101])
        update.message.reply_text.assert_awaited_once_with(
            "⏳ جاري البحث عن شخص..."
        )
        context.bot.send_message.assert_not_awaited()

    async def test_start_pairs_two_distinct_waiting_users(self):
        first = make_update(101)
        second = make_update(202)
        context = make_context()

        await bot.start(first, context)
        await bot.start(second, context)

        self.assertEqual(bot.waiting_users, [])
        self.assertEqual(bot.active_chats, {101: 202, 202: 101})
        self.assertEqual(
            context.bot.send_message.await_args_list,
            [
                unittest.mock.call(101, "🎉 تم العثور على شخص!"),
                unittest.mock.call(202, "🎉 تم العثور على شخص!"),
            ],
        )

    async def test_concurrent_start_requests_do_not_duplicate_queue_entry(self):
        update = make_update(101)
        context = make_context()

        await asyncio.gather(
            bot.start(update, context),
            bot.start(update, context),
        )

        self.assertEqual(bot.waiting_users, [101])
        self.assertIn(
            update.message.reply_text.await_args.args[0],
            {"⏳ جاري البحث عن شخص...", "أنت منتظر شريك ⏳"},
        )

    async def test_start_does_not_duplicate_a_waiting_user(self):
        update = make_update(101)
        context = make_context()

        await bot.start(update, context)
        await bot.start(update, context)

        self.assertEqual(bot.waiting_users, [101])
        update.message.reply_text.assert_awaited_with("أنت منتظر شريك ⏳")
        context.bot.send_message.assert_not_awaited()

    async def test_start_does_not_requeue_user_with_active_session(self):
        bot.active_chats.update({101: 202, 202: 101})
        update = make_update(101)
        context = make_context()

        await bot.start(update, context)

        self.assertEqual(bot.waiting_users, [])
        self.assertEqual(bot.active_chats, {101: 202, 202: 101})
        update.message.reply_text.assert_awaited_once_with("أنت داخل محادثة 👥")
        context.bot.send_message.assert_not_awaited()

    async def test_chat_forwards_text_to_active_partner(self):
        bot.active_chats.update({101: 202, 202: 101})
        update = make_update(101, "test message")
        context = make_context()

        await bot.chat(update, context)

        context.bot.send_message.assert_awaited_once_with(
            202, "👤: test message"
        )

    async def test_chat_ignores_non_text_messages(self):
        bot.active_chats.update({101: 202, 202: 101})
        update = make_update(101, text=None)
        context = make_context()

        await bot.chat(update, context)

        context.bot.send_message.assert_not_awaited()

    async def test_chat_ignores_missing_effective_message(self):
        update = make_update(101)
        update.effective_message = None
        context = make_context()

        await bot.chat(update, context)

        context.bot.send_message.assert_not_awaited()

    async def test_skip_removes_user_from_waiting_queue(self):
        bot.waiting_users.append(101)
        update = make_update(101)
        context = make_context()

        await bot.skip(update, context)

        self.assertEqual(bot.waiting_users, [])
        update.message.reply_text.assert_awaited_once_with("تم إلغاء الانتظار.")
        context.bot.send_message.assert_not_awaited()

    async def test_skip_ends_both_sides_of_active_pair(self):
        bot.active_chats.update({101: 202, 202: 101})
        update = make_update(101)
        context = make_context()

        await bot.skip(update, context)

        self.assertEqual(bot.active_chats, {})
        context.bot.send_message.assert_awaited_once_with(
            202, "⚠️ الطرف الآخر خرج"
        )
        update.message.reply_text.assert_awaited_once_with("تم إنهاء المحادثة")

    async def test_skip_without_session_returns_status_message(self):
        update = make_update(101)
        context = make_context()

        await bot.skip(update, context)

        update.message.reply_text.assert_awaited_once_with(
            "لا توجد محادثة أو عملية انتظار حالياً."
        )
        context.bot.send_message.assert_not_awaited()


class ConfigurationTests(unittest.TestCase):
    def test_main_fails_clearly_when_token_is_missing(self):
        original_token = bot.TOKEN
        try:
            bot.TOKEN = None
            with self.assertRaisesRegex(RuntimeError, "TELEGRAM_BOT_TOKEN"):
                bot.main()
        finally:
            bot.TOKEN = original_token


if __name__ == "__main__":
    unittest.main()
