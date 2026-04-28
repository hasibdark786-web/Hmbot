import os
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, ContextTypes

# توکن ربات از متغیر محیطی
TOKEN = os.environ.get("BOT_TOKEN")

# دیتابیس ساده در حافظه (برای ذخیره تنظیمات هر گروه)
group_settings = {}

# چک کردن ادمین بودن کاربر
async def is_admin(update: Update, user_id: int) -> bool:
    try:
        member = await update.effective_chat.get_member(user_id)
        return member.status in ['creator', 'administrator']
    except:
        return False

# دستور /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"سلام {update.effective_user.first_name} 👋\n"
        "من ربات مدیریت گروه لورد حسیب هستم.\n"
        "مرا در گروه ادمین کنید و دستور /panel را بفرستید.\n\n"
        "📢 کانال سازنده: @hasib_dark_hm786"
    )

# پنل مدیریت (فقط ادمین)
async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, update.effective_user.id):
        await update.message.reply_text("❌ فقط ادمین‌ها میتوانند از این دستور استفاده کنند!")
        return
    
    chat_id = update.effective_chat.id
    settings = group_settings.get(chat_id, {"antilink": False, "welcome": False, "chatbot": False})
    
    keyboard = [
        [InlineKeyboardButton(f"🔗 ضدلینک: {'✅ فعال' if settings['antilink'] else '❌ غیرفعال'}", callback_data="toggle_antilink")],
        [InlineKeyboardButton(f"👋 خوش‌آمدگویی: {'✅ فعال' if settings['welcome'] else '❌ غیرفعال'}", callback_data="toggle_welcome")],
        [InlineKeyboardButton(f"💬 چت خودکار: {'✅ فعال' if settings['chatbot'] else '❌ غیرفعال'}", callback_data="toggle_chatbot")],
        [InlineKeyboardButton("📢 کانال سازنده", url="https://t.me/hasib_dark_hm786")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("🎛 *پنل مدیریت ربات*", parse_mode="Markdown", reply_markup=reply_markup)

# مدیریت دکمه‌ها
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    if not await is_admin(update, query.from_user.id):
        await query.edit_message_text("❌ فقط ادمین‌ها میتوانند تنظیمات را تغییر دهند!")
        return
    
    chat_id = update.effective_chat.id
    if chat_id not in group_settings:
        group_settings[chat_id] = {"antilink": False, "welcome": False, "chatbot": False}
    
    if query.data == "toggle_antilink":
        group_settings[chat_id]["antilink"] = not group_settings[chat_id]["antilink"]
        await query.edit_message_text(f"✅ ضدلینک {'فعال' if group_settings[chat_id]['antilink'] else 'غیرفعال'} شد")
    elif query.data == "toggle_welcome":
        group_settings[chat_id]["welcome"] = not group_settings[chat_id]["welcome"]
        await query.edit_message_text(f"✅ خوش‌آمدگویی {'فعال' if group_settings[chat_id]['welcome'] else 'غیرفعال'} شد")
    elif query.data == "toggle_chatbot":
        group_settings[chat_id]["chatbot"] = not group_settings[chat_id]["chatbot"]
        await query.edit_message_text(f"✅ چت خودکار {'فعال' if group_settings[chat_id]['chatbot'] else 'غیرفعال'} شد")

# خوش‌آمدگویی به عضو جدید
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    settings = group_settings.get(chat_id, {})
    if not settings.get("welcome"):
        return
    
    for new_member in update.message.new_chat_members:
        if new_member.id == context.bot.id:
            continue
        await update.message.reply_text(
            f"👋 به گروه خوش آمدی {new_member.first_name}!\n"
            f"📌 قوانین رو رعایت کن\n"
            f"📢 کانال سازنده: @hasib_dark_hm786"
        )

# ضدلینک
async def antilink(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    settings = group_settings.get(chat_id, {})
    if not settings.get("antilink"):
        return
    
    if await is_admin(update, update.effective_user.id):
        return
    
    text = update.message.text
    # الگوی تشخیص لینک
    link_pattern = r'(https?://[^\s]+|t\.me/[^\s]+|@[a-zA-Z0-9_]+|\b\d{5,}\b)'
    
    if re.search(link_pattern, text):
        await update.message.delete()
        await update.message.reply_text(
            f"🚫 {update.effective_user.first_name} لینک نفرست! ضدلینک فعاله.\n"
            f"📢 کانال سازنده: @hasib_dark_hm786"
        )

# چت خودکار
async def chatbot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    settings = group_settings.get(chat_id, {})
    if not settings.get("chatbot"):
        return
    
    text = update.message.text
    text_lower = text.lower()
    
    # پاسخ‌های ساده
    if "سلام" in text_lower or "سَلام" in text_lower:
        reply = "سلام عزیزم! چطوری؟ 😊"
    elif "خوبی" in text_lower:
        reply = "ممنون، من خوبم! تو چطوری؟"
    elif "ربات" in text_lower:
        reply = "من ربات لورد حسیب هستم 🤖\nکانال سازنده: @hasib_dark_hm786"
    elif "تشکر" in text_lower or "مرسی" in text_lower:
        reply = "خواهش میکنم! خوشحالم که میتونم کمک کنم 🙏"
    elif "خداحافظ" in text_lower:
        reply = "خداحافظ! بازم سر بزن 👋"
    else:
        return  # فقط به کلمات خاص پاسخ بده
    
    await update.message.reply_text(reply)

# دستور کمک
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📖 *راهنمای ربات*\n\n"
        "/panel - پنل مدیریت (فقط ادمین)\n"
        "/start - شروع کار با ربات\n"
        "/help - همین پیام\n\n"
        "*قابلیت‌ها:*\n"
        "🔗 ضدلینک - پاک کردن خودکار پیام‌های دارای لینک\n"
        "👋 خوش‌آمدگویی - خوش‌آمد گفتن به اعضای جدید\n"
        "💬 چت خودکار - پاسخ به پیام‌های کاربران\n\n"
        "📢 کانال سازنده: @hasib_dark_hm786",
        parse_mode="Markdown"
    )

# اصلی
def main():
    app = Application.builder().token(TOKEN).build()
    
    # دستورات
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CommandHandler("help", help_command))
    
    # دکمه‌ها
    app.add_handler(CallbackQueryHandler(button_callback))
    
    # رویدادها
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, antilink))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chatbot))
    
    print("🤖 ربات روشن شد...")
    app.run_polling()

if __name__ == "__main__":
    main()