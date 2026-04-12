import os
import threading
from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# --- KEEP-ALIVE SERVER PART ---
flask_app = Flask('')

@flask_app.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    flask_app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

def keep_alive():
    t = threading.Thread(target=run_flask)
    t.start()
# ------------------------------

TOKEN = "8477822565:AAGhqerrsD2HTO5tGsXvi3LV0Fuh2DvJ3_Y"
ADMIN_ID = 6568634089

users = set() 
stock = {} 

START_GIF = "https://media.giphy.com/media/v1.Y2lkPTc5MGI3NjExN3RscXh6dzR0bmZ4bmZ4bmZ4bmZ4bmZ4bmZ4bmZ4bmZ4bmZ4bmZ4JmVwPXYxX2ludGVybmFsX2dpZl9ieV9pZCZjdD1n/3o7TKMGpxxZESnlUka/giphy.gif"

CHANNELS = [
    {"name": "Channel 1", "link": "https://t.me/OX_OFFLINE_CHANNEL"},
    {"name": "Channel 2", "link": "https://t.me/OX_OFFLINE_OTP"},
    {"name": "Channel 3", "link": "https://t.me/OX_OFFLINE_EARNING"},
    {"name": "Channel 4", "link": "https://t.me/OX_OFFLINE_BACKUP"},
]

# ================= COMMANDS ================= #

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    
    main_menu_keyboard = [
        ["📱 Get Number", "📊 Live Stock"],
        ["👥 Invite & Earn"],
        ["🎧 Support"]
    ]

    if user_id in users:
        await update.message.reply_text(
            "👋 Welcome back! Main Menu opened.",
            reply_markup=ReplyKeyboardMarkup(main_menu_keyboard, resize_keyboard=True)
        )
        return

    users.add(user_id)
    
    keyboard = []
    for ch in CHANNELS:
        keyboard.append([InlineKeyboardButton(ch["name"], url=ch["link"])])
    keyboard.append([InlineKeyboardButton("✅ Verify", callback_data="verify_user")])

    try:
        await update.message.reply_animation(
            animation=START_GIF,
            caption="🔐 Click all channels then press Verify:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    except:
        await update.message.reply_text(
            "🔐 Click all channels then press Verify:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# --- নতুন ক্লিয়ার কমান্ড ---
async def clear_stock_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID: return
    
    if not context.args:
        await update.message.reply_text("❌ ব্যবহারের নিয়ম: `/clear CountryName` অথবা `/clear ALL`")
        return

    target = " ".join(context.args)

    if target.upper() == "ALL":
        stock.clear()
        await update.message.reply_text("✅ All stock cleared successfully!")
    elif target in stock:
        del stock[target]
        await update.message.reply_text(f"✅ Stock for '{target}' has been deleted!")
    else:
        await update.message.reply_text(f"❌ '{target}' ক্যাটাগরি খুঁজে পাওয়া যায়নি।")

# ================= USER ================= #

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    text = update.message.text

    if text == "📱 Get Number":
        keyboard = []
        for country_key, numbers in stock.items():
            if len(numbers) > 0:
                keyboard.append([
                    InlineKeyboardButton(f"{country_key} ({len(numbers)})", callback_data=f"country_{country_key}")
                ])
        
        if not keyboard:
            await update.message.reply_text("❌ No country available")
        else:
            await update.message.reply_text("🌍 Select Country/Category:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif text == "📊 Live Stock":
        total = sum(len(v) for v in stock.values())
        await update.message.reply_text(f"📦 Total Stock: {total}")

    elif text == "🎧 Support":
        await update.message.reply_text("Contact Admin")

    elif text == "👥 Invite & Earn":
        await update.message.reply_text("Coming soon...")

# ================= BUTTONS ================= #

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "verify_user":
        keyboard = [
            ["📱 Get Number", "📊 Live Stock"],
            ["👥 Invite & Earn"],
            ["🎧 Support"]
        ]
        await query.message.reply_text(
            "✅ Verified! Welcome!",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )

    elif data.startswith("country_"):
        country_key = data.split("_", 1)[1] 
        numbers = stock.get(country_key, [])
        if not numbers:
            await query.edit_message_text("❌ No number available")
            return
        
        number = numbers.pop(0)
        context.user_data["last_country"] = country_key
        
        keyboard = [
            [InlineKeyboardButton("🔄 Next Number", callback_data="next_number"),
             InlineKeyboardButton("🔙 Back", callback_data="back")],
            [InlineKeyboardButton("📩 OTP Group", url="https://t.me/OX_OFFLINE_OTP")]
        ]
        
        await query.edit_message_text(
            f"📱 {country_key} Number:\n\n`{number}`\n\n"
            f"📩 OTP will be delivered via our OTP Group.\n"
            f"🔗 Join the group to receive your OTP instantly.\n\n"
            f"⚠️ Important: Do not share this number with anyone.",
            parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    elif data == "next_number":
        country_key = context.user_data.get("last_country")
        if country_key and stock.get(country_key):
            number = stock[country_key].pop(0)
            keyboard = [[InlineKeyboardButton("🔄 Next Number", callback_data="next_number"),
                         InlineKeyboardButton("🔙 Back", callback_data="back")],
                        [InlineKeyboardButton("📩 OTP Group", url="https://t.me/OX_OFFLINE_OTP")]]
            
            await query.edit_message_text(
                f"📱 {country_key} Number:\n\n`{number}`\n\n"
                f"📩 OTP will be delivered via our OTP Group.\n"
                f"🔗 Join the group to receive your OTP instantly.\n\n"
                f"⚠️ Important: Do not share this number with anyone.", 
                parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard))
        else:
            await query.answer("❌ No more numbers!", show_alert=True)
    
    elif data == "back":
        keyboard = [[InlineKeyboardButton(f"{c} ({len(n)})", callback_data=f"country_{c}")] for c, n in stock.items() if n]
        await query.edit_message_text("🌍 Select Country:", reply_markup=InlineKeyboardMarkup(keyboard))

# ================= FILE HANDLE ================= #

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID: return
    doc = update.message.document
    
    if not doc.file_name.endswith(".txt"):
        await update.message.reply_text("❌ Only TXT file allowed")
        return

    category_name = doc.file_name.replace(".txt", "").strip()
    file = await doc.get_file()
    path = await file.download_to_drive()

    if category_name not in stock:
        stock[category_name] = []

    added = 0
    with open(path, "r") as f:
        for line in f:
            num = line.strip().replace("+", "").replace(" ", "")
            if num:
                stock[category_name].append(num)
                added += 1
    
    os.remove(path) 
    await update.message.reply_text(f"✅ {added} numbers added to category: **{category_name}**", parse_mode="Markdown")

# ================= ADMIN ================= #

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID: return
    keyboard = [["👥 Total Users"], ["📢 Broadcast"], ["➕ Add Stock"]]
    await update.message.reply_text("🔐 Admin Panel", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))

async def admin_actions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != ADMIN_ID: return
    text = update.message.text
    if text == "👥 Total Users":
        await update.message.reply_text(f"Total Users: {len(users)}")
    elif text == "📢 Broadcast":
        context.user_data["broadcast"] = True
        await update.message.reply_text("Send message:")
    elif text == "➕ Add Stock":
        context.user_data["add_stock"] = True
        await update.message.reply_text("Format: Country:number,number")
    elif context.user_data.get("broadcast"):
        for user in users:
            try: await context.bot.send_message(chat_id=user, text=text)
            except: pass
        context.user_data["broadcast"] = False
        await update.message.reply_text("✅ Broadcast sent")
    elif context.user_data.get("add_stock"):
        try:
            country, numbers = text.split(":")
            country = country.strip()
            if country not in stock: stock[country] = []
            stock[country].extend([n.strip() for n in numbers.split(",")])
            await update.message.reply_text(f"✅ {country} stock added")
        except: await update.message.reply_text("❌ Wrong format")
        context.user_data["add_stock"] = False

# ================= MAIN ================= #

def main():
    keep_alive()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear_stock_command)) # নতুন হ্যান্ডলার
    app.add_handler(CommandHandler("admin", admin_panel))
    app.add_handler(CallbackQueryHandler(button_click))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, admin_actions))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
