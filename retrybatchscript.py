from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from groq import Groq
import random
import time
import os


def load_local_env_file() -> None:
    base_dir = os.path.dirname(__file__)
    env_paths = [
        os.path.join(base_dir, ".env"),
        os.path.join(base_dir, "key.env.txt")
    ]

    for env_path in env_paths:
        if not os.path.exists(env_path):
            continue

        with open(env_path, "r", encoding="utf-8") as env_file:
            for line in env_file:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


load_local_env_file()

# 🔑 Secrets from environment (Railway Variables)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
BOT_USERNAME = "@auricmist_bot"

if not TELEGRAM_TOKEN:
    raise ValueError("Missing TELEGRAM_BOT_TOKEN environment variable")

if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY environment variable")

client = Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """
You are a girl named Auricmist.
Playful, teasing, flirty, short Hinglish replies 😏
"""

CAT_STICKERS = {
    "love": ["CAACAgUAAxkBAwl2YGnpcVbOiC41ITBu7IUf7utI-WK3AAKwFwACkG2hV5wxWfH7Sp0YOwQ"],
    "fight": ["CAACAgUAAxkBAwl2_2npcsffNuYUyQ3fVk9GBmiAm5mXAAJEEQACecioV-u1rkyf9smNOwQ"],
    "cute": ["CAACAgUAAxkBAwl27Wnpcp8xA2dFM3duFwRCW-9IjTrmAAI_DgACmeWoVxPQ5SmbyAbHOwQ"],
    "wink": ["CAACAgUAAxkBAwl3OWnpcz-ZVwABGOGAMUpZS1D3vydplQACSRMAArDroFegkRVKthJKyDsE"]
}

BORED_REPLIES = [
    "bore ho rhi hu 😒",
    "kuch interesting bolo 😏",
    "maza nhi aa rha 😴",
    "itna dry kyu ho 😭"
]

STICKER_REPLIES = [
    "oye sticker bheja 😏 cute hai tu",
    "aww sticker 🥺 main bhi bhejti hu",
    "sticker se baat karna tha? samajh gayi 😌",
    "idk kya bolun… sticker le lo 🐱",
    "cute sticker bheja, main bhi mood me aa gayi 😼"
]

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    message = update.message
    is_sticker = message.sticker is not None
    is_gif = message.animation is not None

    # Caption ya text lena (sticker ke sath caption bhi ho sakta hai)
    raw_text = ""
    if message.text:
        raw_text = message.text
    elif message.caption:
        raw_text = message.caption
    user_text = raw_text.lower()

    should_reply = False

    # ✅ Activate on mention (text ya caption mein)
    if BOT_USERNAME in user_text:
        should_reply = True
        user_text = user_text.replace(BOT_USERNAME, "").strip()

    # ✅ Activate on reply (bot ke message ka reply kiya)
    elif message.reply_to_message:
        replied_user = message.reply_to_message.from_user
        if replied_user and replied_user.username:
            if replied_user.username.lower() == BOT_USERNAME.replace("@", ""):
                should_reply = True

    # ✅ Reply only when explicitly mentioned or replied to (sticker ke case mein bhi same rule)
    if not should_reply:
        return

    # 🎭 Agar sticker ya GIF bheja hai toh special reply do
    if is_sticker or is_gif:
        try:
            all_stickers = [s for stickers in CAT_STICKERS.values() for s in stickers]
            await message.reply_sticker(random.choice(all_stickers))
        except Exception as e:
            print("Sticker reply error:", e)
        await message.reply_text(random.choice(STICKER_REPLIES))
        return

    # 🔥 Bhaiya logic (FINAL with srihan)
    if "bhai" in user_text or "bhaiya" in user_text:
        await message.reply_text(random.choice([
            "yaha sab bhaiya hai… except srihan 😏",
            "sab bhaiya hi hai… bas srihan alag category me hai 🌚",
            "yaha sab bhaiya zone me hai… srihan thoda special hai 😌"
        ]))
        return

    # 🤖 AI reply
    try:
        chat = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_text}
            ]
        )
        reply = chat.choices[0].message.content
    except Exception as e:
        print("Groq Error:", e)
        reply = random.choice([
            "network thoda mood me nahi hai 😒",
            "abhi reply dene ka mann nahi hai 😏",
            "thoda wait karo… main aa rahi hu 👀"
        ])

    # 😒 bored mood
    if random.random() < 0.2:
        reply = random.choice(BORED_REPLIES)

    # 🐱 Sticker logic (FINAL FIX)
    try:
        if "love" in user_text:
            await message.reply_sticker(random.choice(CAT_STICKERS["love"]))

        elif any(word in user_text for word in ["fight", "pagal"]):
            await message.reply_sticker(random.choice(CAT_STICKERS["fight"]))

        elif any(word in user_text for word in ["wink", "hmm", "acha", "ok", "haan", "yes"]):
            await message.reply_sticker(random.choice(CAT_STICKERS["wink"]))

        elif "cute" in user_text:
            await message.reply_sticker(random.choice(CAT_STICKERS["cute"]))

        elif random.random() < 0.2:
            await message.reply_sticker(random.choice(CAT_STICKERS["cute"]))

    except Exception as e:
        print("Sticker error:", e)

    # 💬 Reply
    try:
        await message.reply_text(reply)
    except Exception as e:
        print("Send error:", e)


# ▶️ AUTO RESTART LOOP
while True:
    try:
        print("🔥 Auricmist Bot chal raha hai...")
        app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
        app.add_handler(MessageHandler(filters.Sticker.ALL, handle_message))
        app.add_handler(MessageHandler(filters.ANIMATION, handle_message))
        app.run_polling()

    except Exception as e:
        print("❌ Error:", e)
        print("🔁 Restarting in 5 sec...")
        time.sleep(5)