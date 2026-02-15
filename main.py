python-telegram-bot==20.7
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import json, os

# ================= SOZLAMALAR =================

TOKEN = "8238577824:AAF7A5KnzyPZvp9shfspPfwnri0s-dGN7XQ"
ADMIN_ID = 213110473
ADMIN_USERNAME = "@azizbek790a"

MOVIES = "movies.json"
USERS = "users.json"
STEPS = "steps.json"

for f in [MOVIES, USERS, STEPS]:
    if not os.path.exists(f):
        json.dump({}, open(f,"w"))

def load(f): return json.load(open(f))
def save(f,d): json.dump(d,open(f,"w"),indent=2)

# ================= START =================

async def start(update:Update, ctx:ContextTypes.DEFAULT_TYPE):
    uid = str(update.effective_user.id)
    users = load(USERS)
    users[uid] = True
    save(USERS,users)

    kb = [
        ["🔍 Qidirish"],
        ["🆕 Oxirgi kinolar"],
        ["ℹ Yordam"]
    ]

    await update.message.reply_text(
        "🎬 <b>Kino botga xush kelibsiz!</b>\n\n"
        "🔎 Kino kodi yoki nomini yuboring:",
        parse_mode="html",
        reply_markup=ReplyKeyboardMarkup(kb,resize_keyboard=True)
    )

# ================= ADMIN PANEL =================

async def panel(update:Update, ctx):
    if update.effective_user.id != ADMIN_ID:
        return

    kb = [
        ["➕ Kino qo‘shish","➖ Kino o‘chirish"],
        ["✏ Kino tahrirlash"],
        ["📊 Statistika","📢 Xabar tarqatish"],
        ["◀️ Chiqish"]
    ]

    await update.message.reply_text(
        "🛠 <b>Admin panel</b>",
        parse_mode="html",
        reply_markup=ReplyKeyboardMarkup(kb,resize_keyboard=True)
    )

# ================= HANDLER =================

async def handler(update:Update, ctx):
    uid = str(update.effective_user.id)
    txt = update.message.text
    movies = load(MOVIES)
    steps = load(STEPS)

    # ---------- USER TUGMALAR ----------

    if txt == "🔍 Qidirish":
        await update.message.reply_text("🔎 Kino kodi yoki nomini yozing:")
        return

    if txt == "🆕 Oxirgi kinolar":
        if not movies:
            await update.message.reply_text("📭 Hozircha kino yo‘q.")
            return
        text = "🆕 <b>Oxirgi qo‘shilgan kinolar:</b>\n\n"
        for k in list(movies.keys())[-5:]:
            text += f"🎬 {movies[k]['name']} | 🔢 {k}\n"
        await update.message.reply_text(text,parse_mode="html")
        return

    if txt == "ℹ Yordam":
        await update.message.reply_text(
            f"ℹ <b>Yordam</b>\n\n"
            f"🎬 Kino kodi yoki nomini yozing\n"
            f"📩 Aloqa: {ADMIN_USERNAME}",
            parse_mode="html"
        )
        return

    # ---------- ADMIN PANEL TUGMALARI ----------

    if uid == str(ADMIN_ID):

        if txt == "➕ Kino qo‘shish":
            steps[uid] = {"step":"video"}
            save(STEPS,steps)
            await update.message.reply_text("🎥 Kinoni yuboring:")
            return

        if txt == "➖ Kino o‘chirish":
            steps[uid] = {"step":"delete"}
            save(STEPS,steps)
            await update.message.reply_text("🔢 O‘chiriladigan kino kodini yuboring:")
            return

        if txt == "✏ Kino tahrirlash":
            steps[uid] = {"step":"edit_code"}
            save(STEPS,steps)
            await update.message.reply_text("🔢 Tahrirlanadigan kino kodini yuboring:")
            return

        if txt == "📊 Statistika":
            await update.message.reply_text(
                f"📊 <b>Statistika</b>\n\n"
                f"👥 Foydalanuvchilar: {len(load(USERS))}\n"
                f"🎬 Kinolar: {len(movies)}",
                parse_mode="html"
            )
            return

        if txt == "📢 Xabar tarqatish":
            steps[uid] = {"step":"broadcast"}
            save(STEPS,steps)
            await update.message.reply_text("✉ Tarqatiladigan xabarni yuboring:")
            return

        if txt == "◀️ Chiqish":
            await start(update,ctx)
            return

    # ---------- ADMIN BOSQICHLARI ----------

    if uid in steps:
        st = steps[uid]["step"]

if st == "video" and update.message.video:
            steps[uid]["video"] = update.message.video.file_id
            steps[uid]["step"] = "name"
            save(STEPS,steps)
            await update.message.reply_text("🎬 Kino nomi:")
            return

        if st == "name":
            steps[uid]["name"] = txt
            steps[uid]["step"] = "desc"
            save(STEPS,steps)
            await update.message.reply_text("📝 Tavsif:")
            return

        if st == "desc":
            steps[uid]["desc"] = txt
            steps[uid]["step"] = "code"
            save(STEPS,steps)
            await update.message.reply_text("🔢 Kino kodi:")
            return

        if st == "code":
            movies[txt] = {
                "name": steps[uid]["name"],
                "desc": steps[uid]["desc"],
                "video": steps[uid]["video"]
            }
            save(MOVIES,movies)
            del steps[uid]
            save(STEPS,steps)
            await update.message.reply_text("✅ Kino saqlandi!")
            return

        if st == "delete":
            if txt in movies:
                del movies[txt]
                save(MOVIES,movies)
                await update.message.reply_text("🗑 Kino o‘chirildi!")
            else:
                await update.message.reply_text("❌ Kod topilmadi")
            del steps[uid]
            save(STEPS,steps)
            return

        if st == "broadcast":
            users = load(USERS)
            for u in users:
                try:
                    await ctx.bot.send_message(chat_id=int(u), text=txt)
                except:
                    pass
            del steps[uid]
            save(STEPS,steps)
            await update.message.reply_text("✅ Xabar tarqatildi!")
            return

    # ---------- USER QIDIRISH ----------

    if txt in movies:
        m = movies[txt]
        await update.message.reply_video(
            m["video"],
            caption=f"🎬 {m['name']}\n\n{m['desc']}"
        )
        return

    await update.message.reply_text("❌ Topilmadi")

# ================= RUN =================

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("panel",panel))
app.add_handler(MessageHandler(filters.ALL,handler))
app.run_polling()
