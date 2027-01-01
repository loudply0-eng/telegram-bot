import os

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

waiting_users = []
active_chats = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id in active_chats:
        await update.message.reply_text("أنت داخل محادثة 👥")
        return

    if user_id in waiting_users:
        await update.message.reply_text("أنت منتظر شريك ⏳")
        return

    waiting_users.append(user_id)
    await update.message.reply_text("⏳ جاري البحث عن شخص...")

    if len(waiting_users) >= 2:
        u1 = waiting_users.pop(0)
        u2 = waiting_users.pop(0)

        active_chats[u1] = u2
        active_chats[u2] = u1

        await context.bot.send_message(u1, "🎉 تم العثور على شخص!")
        await context.bot.send_message(u2, "🎉 تم العثور على شخص!")


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.effective_message

    if user_id not in active_chats or message is None or message.text is None:
        return

    partner = active_chats[user_id]
    await context.bot.send_message(partner, f"👤: {message.text}")


async def skip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.effective_message

    if user_id in waiting_users:
        waiting_users.remove(user_id)
        if message is not None:
            await message.reply_text("تم إلغاء الانتظار.")
        return

    if user_id in active_chats:
        partner = active_chats.pop(user_id)
        active_chats.pop(partner, None)

        await context.bot.send_message(partner, "⚠️ الطرف الآخر خرج")
        if message is not None:
            await message.reply_text("تم إنهاء المحادثة")
        return

    if message is not None:
        await message.reply_text("لا توجد محادثة أو عملية انتظار حالياً.")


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
