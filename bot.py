from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "PUT_YOUR_TOKEN_HERE"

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

    if user_id not in active_chats:
        return

    partner = active_chats[user_id]
    await context.bot.send_message(partner, f"👤: {update.message.text}")

async def skip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id in active_chats:
        partner = active_chats[user_id]

        del active_chats[user_id]
        del active_chats[partner]

        await context.bot.send_message(partner, "⚠️ الطرف الآخر خرج")
        await update.message.reply_text("تم إنهاء المحادثة")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("skip", skip))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
