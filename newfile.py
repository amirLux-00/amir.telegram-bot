import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# ========= تنظیمات =========
TOKEN = "8232852207:AAFF4e9uVjeulcdMRa4d_VteR8xdbc5MK5s"
ADMIN_ID = 7353073045
CHANNEL_USERNAME = "@TiMiNG_ESPORT"
CHANNEL_LINK = "https://t.me/TiMiNG_ESPORT"

logging.basicConfig(level=logging.INFO)
user_data_dict = {}

# ========= استارت =========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    try:
        member = await context.bot.get_chat_member(CHANNEL_USERNAME, user.id)
        if member.status not in ["member", "administrator", "creator"]:
            await update.message.reply_text(
                f"❌ اول عضو چنل شو:\n{CHANNEL_LINK}"
            )
            return
    except:
        await update.message.reply_text("خطا در بررسی عضویت.")
        return

    user_data_dict[user.id] = {"step": "name"}
    await update.message.reply_text("👤 نام خود را وارد کنید:")

# ========= دریافت پیام =========
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text

    if user.id not in user_data_dict:
        return

    step = user_data_dict[user.id]["step"]

    if step == "name":
        user_data_dict[user.id]["name"] = text
        user_data_dict[user.id]["step"] = "age"
        await update.message.reply_text("📅 سن خود را وارد کنید:")
        return

    if step == "age":
        try:
            age = int(text)
            if age < 14:
                await update.message.reply_text("❌ حداقل سن ۱۴ سال است.")
                del user_data_dict[user.id]
                return
        except:
            await update.message.reply_text("❌ لطفاً عدد وارد کنید.")
            return

        user_data_dict[user.id]["age"] = age
        user_data_dict[user.id]["step"] = "fps"
        await update.message.reply_text("🎮 FPS دستگاه خود را وارد کنید:")
        return

    if step == "fps":
        try:
            fps = int(text)
            if fps < 90:
                await update.message.reply_text("❌ حداقل FPS باید ۹۰ باشد.")
                del user_data_dict[user.id]
                return
        except:
            await update.message.reply_text("❌ لطفاً عدد وارد کنید.")
            return

        user_data_dict[user.id]["fps"] = fps
        user_data_dict[user.id]["step"] = "video"
        await update.message.reply_text("📹 ویدیوی گیم‌پلی خود را ارسال کنید:")

# ========= دریافت ویدیو =========
async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if user.id not in user_data_dict:
        return

    video = update.message.video
    if not video:
        await update.message.reply_text("❌ لطفاً یک ویدیو ارسال کنید.")
        return

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ تایید", callback_data=f"approve_{user.id}"),
        InlineKeyboardButton("❌ رد", callback_data=f"reject_{user.id}")
    ]])

    await context.bot.send_video(
        chat_id=ADMIN_ID,
        video=video.file_id,
        caption=f"درخواست جدید از {user.first_name}",
        reply_markup=keyboard
    )

    await update.message.reply_text("⏳ ویدیو ارسال شد. منتظر تایید ادمین باشید.")

# ========= دکمه های ادمین =========
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    user_id = int(data.split("_")[1])

    if "approve" in data:
        await context.bot.send_message(
            chat_id=user_id,
            text="🎉 تبریک! شما عضو کلن شدید."
        )

    elif "reject" in data:
        await context.bot.send_message(
            chat_id=user_id,
            text="❌ درخواست شما رد شد."
        )

    if user_id in user_data_dict:
        del user_data_dict[user_id]

# ========= موتور ربات =========
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.VIDEO, handle_video))
    app.add_handler(CallbackQueryHandler(button_handler))

    print("ربات روشن شد 🚀")
    app.run_polling()