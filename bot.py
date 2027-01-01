import asyncio
import os

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

waiting_users = []
active_chats = {}
_state_lock = asyncio.Lock()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.effective_message
    if message is None:
        return

    partner_pair = None
    async with _state_lock:
        if user_id in active_chats:
            response = "أنت داخل محادثة 👥"
        elif user_id in waiting_users:
            response = "أنت منتظر شريك ⏳"
        else:
            waiting_users.append(user_id)
            response = "⏳ جاري البحث عن شخص..."
            if len(waiting_users) >= 2:
                u1 = waiting_users.pop(0)
                u2 = waiting_users.pop(0)
                active_chats[u1] = u2
                active_chats[u2] = u1
                partner_pair = (u1, u2)

    await message.reply_text(response)
    if partner_pair is not None:
        u1, u2 = partner_pair
        await context.bot.send_message(u1, "🎉 تم العثور على شخص!")
        await context.bot.send_message(u2, "🎉 تم العثور على شخص!")


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.effective_message

    if message is None or message.text is None:
        return

    async with _state_lock:
        partner = active_chats.get(user_id)

    if partner is not None:
        await context.bot.send_message(partner, f"👤: {message.text}")


async def skip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.effective_message
    partner = None

    async with _state_lock:
        if user_id in waiting_users:
            waiting_users.remove(user_id)
            response = "تم إلغاء الانتظار."
        elif user_id in active_chats:
            partner = active_chats.pop(user_id)
            active_chats.pop(partner, None)
            response = "تم إنهاء المحادثة"
        else:
            response = "لا توجد محادثة أو عملية انتظار حالياً."

    if partner is not None:
        await context.bot.send_message(partner, "⚠️ الطرف الآخر خرج")
    if message is not None:
        await message.reply_text(response)


def main():
    if not TOKEN:
        raise RuntimeError("Set the TELEGRAM_BOT_TOKEN environment variable before starting the bot.")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("skip", skip))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()
