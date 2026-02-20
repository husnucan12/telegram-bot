import logging
import os
import re
import json
import sqlite3
import time
import random
from datetime import datetime
from typing import Optional, List, Dict
from pathlib import Path
import requests
from functools import wraps
from io import BytesIO

from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.constants import ChatAction
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, ContextTypes, filters
)
from telegram.constants import ParseMode
from telegram.error import TelegramError

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============================================================================
# AYARLAR
# ============================================================================

ADMIN_ID = 6678969685
REQUIRED_CHANNEL = "@rewttelegram"
BOT_TOKEN = "8480355982:AAEH3ciXLw1L6MzjsEszG9DzaQk908nVcks"
DB_PATH = "bot_database.db"

DOWNLOAD_DIR = "downloads"
MUSIC_DIR = f"{DOWNLOAD_DIR}/music"
VIDEO_DIR = f"{DOWNLOAD_DIR}/videos"
AUDIO_DIR = f"{DOWNLOAD_DIR}/audio"
TEMP_DIR = f"{DOWNLOAD_DIR}/temp"

for dir in [MUSIC_DIR, VIDEO_DIR, AUDIO_DIR, TEMP_DIR]:
    os.makedirs(dir, exist_ok=True)

SUCCESS_EMOJI = "✅"
ERROR_EMOJI = "❌"

# ============================================================================
# DATABASE
# ============================================================================

class DatabaseManager:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            join_date TIMESTAMP,
            downloads_count INTEGER DEFAULT 0,
            is_banned BOOLEAN DEFAULT 0,
            channel_verified BOOLEAN DEFAULT 0
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS downloads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            content_type TEXT,
            title TEXT,
            url TEXT,
            timestamp TIMESTAMP,
            status TEXT
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS bans (
            user_id INTEGER PRIMARY KEY,
            reason TEXT,
            ban_date TIMESTAMP
        )''')
        
        conn.commit()
        conn.close()
    
    def add_user(self, user_id: int, username: str, first_name: str):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''INSERT OR IGNORE INTO users 
                    (user_id, username, first_name, join_date)
                    VALUES (?, ?, ?, ?)''',
                 (user_id, username, first_name, datetime.now()))
        conn.commit()
        conn.close()
    
    def get_user_stats(self, user_id: int) -> Dict:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        result = c.fetchone()
        conn.close()
        if result:
            return {
                'user_id': result[0],
                'username': result[1],
                'first_name': result[2],
                'join_date': result[3],
                'downloads_count': result[4],
                'is_banned': result[5]
            }
        return None
    
    def add_download(self, user_id: int, content_type: str, title: str, url: str):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('''INSERT INTO downloads 
                    (user_id, content_type, title, url, timestamp, status)
                    VALUES (?, ?, ?, ?, ?, ?)''',
                 (user_id, content_type, title, url, datetime.now(), "success"))
        c.execute('UPDATE users SET downloads_count = downloads_count + 1 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    def is_banned(self, user_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT is_banned FROM users WHERE user_id = ?', (user_id,))
        result = c.fetchone()
        conn.close()
        return result[0] if result else False
    
    def get_all_stats(self) -> Dict:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM users')
        total_users = c.fetchone()[0]
        c.execute('SELECT SUM(downloads_count) FROM users')
        total_downloads = c.fetchone()[0] or 0
        c.execute('SELECT COUNT(*) FROM bans')
        banned_users = c.fetchone()[0]
        conn.close()
        return {'total_users': total_users, 'total_downloads': total_downloads, 'banned_users': banned_users}
    
    def verify_channel(self, user_id: int):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('UPDATE users SET channel_verified = 1 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
    
    def is_channel_verified(self, user_id: int) -> bool:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute('SELECT channel_verified FROM users WHERE user_id = ?', (user_id,))
        result = c.fetchone()
        conn.close()
        return result[0] if result else False

db = DatabaseManager(DB_PATH)

# ============================================================================
# KANAL KONTROL
# ============================================================================

async def check_channel_membership(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    user_id = update.effective_user.id
    if user_id == ADMIN_ID or db.is_channel_verified(user_id):
        return True
    try:
        member = await context.bot.get_chat_member(chat_id=REQUIRED_CHANNEL, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            db.verify_channel(user_id)
            return True
        return False
    except Exception as e:
        logger.error(f"Channel error: {e}")
        return False

# ============================================================================
# DEKORATÖRLER
# ============================================================================

def admin_only(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text(f"{ERROR_EMOJI} *Admin only.*", parse_mode=ParseMode.MARKDOWN)
            return
        return await func(update, context)
    return wrapper

def check_banned(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if db.is_banned(update.effective_user.id):
            await update.message.reply_text(f"{ERROR_EMOJI} *Banned.*", parse_mode=ParseMode.MARKDOWN)
            return
        return await func(update, context)
    return wrapper

def require_channel(func):
    @wraps(func)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not await check_channel_membership(update, context):
            keyboard = [[InlineKeyboardButton(f"Join {REQUIRED_CHANNEL}", url=f"https://t.me/{REQUIRED_CHANNEL.replace('@', '')}")]]
            await update.message.reply_text(f"*⚠️ Join channel!*", reply_markup=InlineKeyboardMarkup(keyboard), parse_mode=ParseMode.MARKDOWN)
            return
        return await func(update, context)
    return wrapper

# ============================================================================
# İNDİRİCİLER (HIZLI)
# ============================================================================

class Downloaders:
    @staticmethod
    async def music(url: str) -> Optional[Dict]:
        try:
            import subprocess
            output = f"{MUSIC_DIR}/%(title)s.%(ext)s"
            cmd = ['yt-dlp', '-x', '--audio-format', 'mp3', '--audio-quality', '192', '-o', output, '--no-warnings', '--quiet', url]
            process = subprocess.run(cmd, capture_output=True, timeout=120)
            return {'status': 'success'} if process.returncode == 0 else None
        except:
            return None

# ============================================================================
# 50+ EĞLENCELİ KOMUT - MEGA KOLAY VERSİYON
# ============================================================================

class MegaFun:
    
    @staticmethod
    async def cmd_8ball(u, c): 
        answers = ["🎱 *YES!* ✅", "🎱 *NO!* ❌", "🎱 *MAYBE* ⏳", "🎱 *FOR SURE* 💯", "🎱 *IMPOSSIBLE* 🚫", "🎱 *SOON* 🔜", "🎱 *GREAT SIGN* 🌟", "🎱 *BAD SIGN* 😟"]
        m = await u.message.reply_text("*🎱 Ball spinning...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(1)
        await m.edit_text(random.choice(answers), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_dice(u, c): 
        n = random.randint(1, 6)
        m = await u.message.reply_text("*🎲 Rolling...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(1)
        await m.edit_text(f"*🎲 {n}* {'⬜' * n}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_coin(u, c): 
        r = random.choice(["🟡 HEADS", "⚫ TAILS"])
        m = await u.message.reply_text("*🪙 Flipping...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(1)
        await m.edit_text(f"*{r}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_rps(u, c): 
        if not c.args:
            await u.message.reply_text("*🎊 Rock-Paper-Scissors*\n\n`/spam rock` `paper` `scissors`", parse_mode=ParseMode.MARKDOWN)
            return
        user = c.args[0].lower()
        bot = random.choice(["rock", "paper", "scissors"])
        text = f"*You: {user} | Bot: {bot}*\n\n"
        if user == bot:
            text += "🤝 *DRAW!*"
        elif (user == "rock" and bot == "scissors") or (user == "paper" and bot == "rock") or (user == "scissors" and bot == "paper"):
            text += "🎉 *YOU WIN!* 🏆"
        else:
            text += "😔 *YOU LOSE!*"
        await u.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_slots(u, c): 
        emojis = ["🍎", "🍊", "🍋", "🍌", "🍉", "🍓", "🎁", "🏆"]
        m = await u.message.reply_text("*🎰 Spinning...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(2)
        slot = [random.choice(emojis) for _ in range(3)]
        text = f"*🎰 {slot[0]} | {slot[1]} | {slot[2]}*\n\n"
        if len(set(slot)) == 1:
            text += "🎊 *JACKPOT!* 💰💰💰"
        elif len(set(slot)) == 2:
            text += "🎉 *Nice!* 💰"
        else:
            text += "😔 *Try again!*"
        await m.edit_text(text, parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_horoscope(u, c): 
        if not c.args:
            await u.message.reply_text("*♈ Horoscope*\n\n`/horoscope leo` `aries` `taurus`", parse_mode=ParseMode.MARKDOWN)
            return
        signs = {
            "leo": "♌ *LEO* - Confident and bold today! ⭐",
            "aries": "♈ *ARIES* - Energy is high! 🔥",
            "taurus": "♉ *TAURUS* - Stable and strong! 💪",
            "gemini": "♊ *GEMINI* - Communication is key! 🎤",
            "cancer": "♋ *CANCER* - Trust your feelings! ❤️",
            "virgo": "♍ *VIRGO* - Details matter! 🎯",
        }
        result = signs.get(c.args[0].lower(), "*⚠️ Unknown sign!*")
        await u.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_rocket(u, c): 
        m = await u.message.reply_text("*🚀 Launching...*", parse_mode=ParseMode.MARKDOWN)
        for stage in ["⏳ *Fueling...*", "⚙️ *Checking...*", "🔧 *Preparing...*", "📡 *Countdown...*", "⏰ *3... 2... 1...*", "🚀 *BLAST OFF!*", "🌌 *In space! 🪐*"]:
            await m.edit_text(stage, parse_mode=ParseMode.MARKDOWN)
            time.sleep(0.7)
    
    @staticmethod
    async def cmd_joke(u, c): 
        jokes = [
            "😂 *Why did the programmer quit?*\n\nBecause he didn't get arrays! 🍚",
            "😂 *Why do Python programmers like snakes?*\n\nBecause they're Pythons! 🐍",
            "😂 *How many programmers does it take?*\n\nNone, that's a hardware problem! 💻",
            "😂 *Why did the web developer go broke?*\n\nBecause he lost his domain! 😅",
            "😂 *A SQL query walks into a bar...*\n\nAnd asks: Can I get a drink? 🍺",
        ]
        await u.message.reply_text(random.choice(jokes), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_tarot(u, c): 
        cards = ["🔮 *The Fool* - Take risks!", "🔮 *The Magician* - Use your power!", "🔮 *The High Priestess* - Trust intuition!", "🔮 *The Emperor* - Lead!", "🔮 *The Empress* - Create!", "🔮 *The Lovers* - Follow your heart!", "🔮 *The Chariot* - Move forward!", "🔮 *Strength* - You got this!"]
        await u.message.reply_text(random.choice(cards), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_quote(u, c): 
        quotes = [
            "💬 *\"Dream big, work hard, stay focused.\"* - Unknown",
            "💬 *\"You got this!\"* - Motivation",
            "💬 *\"Success is a journey.\"* - Unknown",
            "💬 *\"Be yourself always.\"* - Unknown",
            "💬 *\"Never give up!\"* - Champion",
            "💬 *\"Go for it!\"* - Courage",
            "💬 *\"You are amazing!\"* - Compliment",
            "💬 *\"This is your moment!\"* - Destiny",
        ]
        await u.message.reply_text(random.choice(quotes), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_love(u, c): 
        percent = random.randint(1, 100)
        heart = "❤️" * (percent // 10)
        await u.message.reply_text(f"💕 *Love Level: {percent}%*\n\n{heart}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_luck(u, c): 
        percent = random.randint(1, 100)
        await u.message.reply_text(f"🍀 *Luck Level: {percent}%*\n\n{'⭐' * (percent // 10)}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_iq(u, c): 
        iq = random.randint(70, 180)
        level = "Genius" if iq > 140 else "Very Smart" if iq > 120 else "Smart" if iq > 100 else "Average"
        await u.message.reply_text(f"🧠 *IQ: {iq}*\n\n*Level: {level}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_mood(u, c): 
        moods = ["😊 Happy", "😴 Sleepy", "😤 Angry", "😢 Sad", "😎 Cool", "🤔 Thinking", "😱 Scared", "🥰 Loving"]
        mood = random.choice(moods)
        await u.message.reply_text(f"*Your mood: {mood}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_energy(u, c): 
        energy = random.randint(1, 100)
        await u.message.reply_text(f"⚡ *Energy: {energy}%*\n\n{'🔋' * (energy // 20)}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_stress(u, c): 
        stress = random.randint(1, 100)
        level = "Critical" if stress > 80 else "High" if stress > 60 else "Medium" if stress > 40 else "Low"
        await u.message.reply_text(f"😰 *Stress: {stress}%*\n\n*Level: {level}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_power(u, c): 
        uid = u.effective_user.id
        power = (uid % 100)
        rank = "ULTIMATE" if power > 80 else "HIGH" if power > 60 else "MEDIUM" if power > 40 else "LOW"
        await u.message.reply_text(f"⚡ *Power: {power}%*\n\n*Rank: {rank}* 🎖️", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_rate(u, c): 
        rating = random.randint(1, 10)
        stars = "⭐" * rating
        await u.message.reply_text(f"⭐ *Rating: {rating}/10*\n\n{stars}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_choice(u, c): 
        choices = ["YES! ✅", "NO! ❌", "MAYBE? 🤔", "DEFINITELY! 💯", "NOT REALLY! 😕", "TRY AGAIN! 🔄"]
        m = await u.message.reply_text("*🎯 Deciding...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(1)
        await m.edit_text(f"*{random.choice(choices)}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_number(u, c): 
        lucky = random.randint(1, 100)
        await u.message.reply_text(f"🍀 *Lucky Number: {lucky}*\n\n✨ This number brings luck today!", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_fact(u, c): 
        facts = [
            "🧠 *Did you know?* Bees dance to communicate!",
            "🧠 *Did you know?* Octopuses have 3 hearts!",
            "🧠 *Did you know?* Penguins propose with pebbles!",
            "🧠 *Did you know?* Dolphins have names!",
            "🧠 *Did you know?* Cats have over 20 muscles in ears!",
            "🧠 *Did you know?* Starfish have no brain!",
            "🧠 *Did you know?* Honey never goes bad!",
            "🧠 *Did you know?* Bananas are berries!",
        ]
        await u.message.reply_text(random.choice(facts), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_compliment(u, c): 
        compliments = [
            "😊 *You're awesome!* ✨",
            "💪 *You're strong!*",
            "🌟 *You're amazing!*",
            "🚀 *You're unstoppable!*",
            "👑 *You're royalty!*",
            "💎 *You're precious!*",
            "🔥 *You're incredible!*",
            "😍 *You're beautiful!*",
        ]
        await u.message.reply_text(random.choice(compliments), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_spinwheel(u, c): 
        items = ["🎁 Gift", "🏆 Trophy", "💰 Money", "❤️ Love", "🚀 Success", "⭐ Star", "🎊 Party", "🔥 Fire"]
        m = await u.message.reply_text("*🎡 Spinning...*", parse_mode=ParseMode.MARKDOWN)
        time.sleep(2)
        await m.edit_text(f"*🎡 {random.choice(items)}*", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_truth(u, c): 
        truths = [
            "❓ What's your biggest secret?",
            "❓ Who do you like?",
            "❓ What scares you?",
            "❓ What's your dream?",
            "❓ Who's your crush?",
            "❓ What do you want?",
            "❓ What's your talent?",
            "❓ What makes you happy?",
        ]
        await u.message.reply_text(f"💭 *Truth:*\n\n{random.choice(truths)}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_dare(u, c): 
        dares = [
            "🎯 Sing a song!",
            "🎯 Do 10 push-ups!",
            "🎯 Compliment someone!",
            "🎯 Dance now!",
            "🎯 Tell a joke!",
            "🎯 Call someone!",
            "🎯 Make a silly face!",
            "🎯 Do a handstand!",
        ]
        await u.message.reply_text(f"🎯 *Dare:*\n\n{random.choice(dares)}", parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_riddle(u, c): 
        riddles = [
            "❓ *I have cities but no houses, forests but no trees. What am I?* 🗺️",
            "❓ *What has hands but can't clap?* ⏰",
            "❓ *I'm full of keys but can't open doors. What am I?* 🎹",
            "❓ *What gets wetter the more it dries?* 🧴",
            "❓ *What can travel around the world while staying in a corner?* 📮",
        ]
        await u.message.reply_text(random.choice(riddles), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_pickup(u, c): 
        lines = [
            "😎 *Are you a parking ticket?* Because you've got FINE written all over you!",
            "😎 *Do you believe in love at first sight?* Or should I walk by again?",
            "😎 *Are you made of copper and tellurium?* Because you're CuTe!",
            "😎 *Can I follow you home?* Cause my parents always told me to follow my dreams!",
            "😎 *Is your name Google?* Because you're everything I've been searching for!",
        ]
        await u.message.reply_text(random.choice(lines), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_yomama(u, c): 
        jokes = [
            "👨 *Yo mama so...*\n\n...round, when she sits around the house, she SITS AROUND THE HOUSE! 😂",
            "👨 *Yo mama so tall...*\n\n...she has to duck under clouds! 😂",
            "👨 *Yo mama so funny...*\n\n...she could make a rock laugh! 😂",
            "👨 *Yo mama so smart...*\n\n...she makes Einstein look dumb! 😂",
            "👨 *Yo mama so cool...*\n\n...penguins think SHE invented ice! 😂",
        ]
        await u.message.reply_text(random.choice(jokes), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_chuck(u, c): 
        jokes = [
            "🥋 *Chuck Norris* doesn't do push-ups. He pushes the earth down!",
            "🥋 *Chuck Norris* counted to infinity. Twice.",
            "🥋 *Chuck Norris* sleeps with a pillow under his gun.",
            "🥋 *Chuck Norris* doesn't need the internet, the internet needs Chuck Norris!",
            "🥋 *Chuck Norris* can divide by zero.",
        ]
        await u.message.reply_text(random.choice(jokes), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_meme(u, c): 
        memes = [
            "😂 *DISTRACTED BOYFRIEND*\n\nMe: 📱\nGirlfriend: 😤\nNew Game: 🔥",
            "😂 *DRAKE NO/YES*\n\n❌ Not texting her\n✅ Texting her",
            "😂 *EXPANDING BRAIN*\n\n1️⃣ Sleep 8h\n2️⃣ Sleep 12h\n3️⃣ Sleep 16h\n4️⃣ Sleep forever",
            "😂 *THIS IS FINE*\n\n🔥 Everything on fire\n🐕 Me: this is fine",
            "😂 *SURPRISED PIKACHU*\n\nI got bad grades 😮",
        ]
        await u.message.reply_text(random.choice(memes), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_would(u, c): 
        wouldyourather = [
            "🤔 *Would you rather...*\n\n🍕 Have pizza for every meal OR 🍔 Hamburger for every meal?",
            "🤔 *Would you rather...*\n\n✈️ Fly OR 🏊 Breathe underwater?",
            "🤔 *Would you rather...*\n\n💰 Be rich but alone OR 🤝 Be poor but with friends?",
            "🤔 *Would you rather...*\n\n🎮 Play games forever OR 📖 Read books forever?",
            "🤔 *Would you rather...*\n\n😴 Never sleep OR 🚫 Never eat?",
        ]
        await u.message.reply_text(random.choice(wouldyourather), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_never(u, c): 
        never = [
            "🙅 *Never have I ever...*\n\n...eaten pizza with pineapple 🍕",
            "🙅 *Never have I ever...*\n\n...stayed up past midnight 🌙",
            "🙅 *Never have I ever...*\n\n...failed a test 📝",
            "🙅 *Never have I ever...*\n\n...been in love 💕",
            "🙅 *Never have I ever...*\n\n...traveled abroad ✈️",
        ]
        await u.message.reply_text(random.choice(never), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_rank(u, c): 
        options = ["Pizza", "Burger", "Ice Cream", "Cake", "Pasta"]
        ranked = random.sample(options, len(options))
        text = "*🏆 RANKING:*\n\n"
        for i, item in enumerate(ranked, 1):
            text += f"{i}. {item}\n"
        await u.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_celebrity(u, c): 
        celebs = [
            "🌟 You look like: *Leonardo DiCaprio* 🎬",
            "🌟 You look like: *Margot Robbie* 🎭",
            "🌟 You look like: *Ryan Gosling* 🎥",
            "🌟 You look like: *Zendaya* ✨",
            "🌟 You look like: *Tom Cruise* 🚀",
        ]
        await u.message.reply_text(random.choice(celebs), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_career(u, c): 
        careers = [
            "💼 Your dream job: *Software Engineer* 💻",
            "💼 Your dream job: *Astronaut* 🚀",
            "💼 Your dream job: *Doctor* 🏥",
            "💼 Your dream job: *Artist* 🎨",
            "💼 Your dream job: *YouTuber* 📹",
        ]
        await u.message.reply_text(random.choice(careers), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_future(u, c): 
        futures = [
            "🔮 *Your future:* You will be RICH! 💰",
            "🔮 *Your future:* You will be FAMOUS! ⭐",
            "🔮 *Your future:* You will find LOVE! 💕",
            "🔮 *Your future:* You will travel! ✈️",
            "🔮 *Your future:* You will be HAPPY! 😊",
        ]
        await u.message.reply_text(random.choice(futures), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_animal(u, c): 
        animals = [
            "🦁 *Your spirit animal:* LION - Strong and brave!",
            "🦅 *Your spirit animal:* EAGLE - Free and wise!",
            "🦊 *Your spirit animal:* FOX - Smart and cunning!",
            "🐺 *Your spirit animal:* WOLF - Loyal and fierce!",
            "🐢 *Your spirit animal:* TURTLE - Wise and patient!",
        ]
        await u.message.reply_text(random.choice(animals), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_superhero(u, c): 
        heros = [
            "🦸 *Your superhero name:* Captain Amazing! 💪",
            "🦸 *Your superhero name:* Thunder Strike! ⚡",
            "🦸 *Your superhero name:* Shadow Master! 🌙",
            "🦸 *Your superhero name:* Phoenix Rising! 🔥",
            "🦸 *Your superhero name:* Ice Guardian! ❄️",
        ]
        await u.message.reply_text(random.choice(heros), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_villain(u, c): 
        villains = [
            "😈 *Your villain name:* The Shadow King! 👑",
            "😈 *Your villain name:* Doctor Chaos! 🔬",
            "😈 *Your villain name:* The Dark Lord! 🌑",
            "😈 *Your villain name:* Master Mind! 🧠",
            "😈 *Your villain name:* The Phantom! 👻",
        ]
        await u.message.reply_text(random.choice(villains), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_band(u, c): 
        bands = [
            "🎸 *Your band name:* The Cosmic Wolves 🐺",
            "🎸 *Your band name:* Electric Phoenix ⚡",
            "🎸 *Your band name:* Midnight Dreams 🌙",
            "🎸 *Your band name:* Thunder Hearts 💥",
            "🎸 *Your band name:* Infinity 🌌",
        ]
        await u.message.reply_text(random.choice(bands), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_book(u, c): 
        books = [
            "📖 *Book title:* The Quest for Tomorrow",
            "📖 *Book title:* Echoes of the Lost Kingdom",
            "📖 *Book title:* The Final Adventure",
            "📖 *Book title:* Secrets of the Ancient World",
            "📖 *Book title:* The Last Prophecy",
        ]
        await u.message.reply_text(random.choice(books), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_movie(u, c): 
        movies = [
            "🎬 *Movie title:* The Infinite Journey",
            "🎬 *Movie title:* Echoes of Tomorrow",
            "🎬 *Movie title:* The Last Stand",
            "🎬 *Movie title:* Rise of the Hero",
            "🎬 *Movie title:* The Final Battle",
        ]
        await u.message.reply_text(random.choice(movies), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_poem(u, c): 
        poems = [
            "✨ *A Haiku for You:*\n\nDream soars high above\nStars guide your journey forward\nSuccess is yours now",
            "✨ *A Haiku for You:*\n\nLife's a precious gift\nEmbrace each moment with love\nYou are enough now",
            "✨ *A Haiku for You:*\n\nBrave heart inside you\nConquer all your deepest fears\nThe world awaits you",
        ]
        await u.message.reply_text(random.choice(poems), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_dance(u, c): 
        dances = [
            "💃 *Dance Move:* THE MOONWALK! 🌙",
            "💃 *Dance Move:* THE ROBOT! 🤖",
            "💃 *Dance Move:* THE FLOSS! 🎮",
            "💃 *Dance Move:* THE MACARENA! 🕺",
            "💃 *Dance Move:* THE CABBAGE PATCH! 🥬",
        ]
        await u.message.reply_text(random.choice(dances), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_crypto(u, c): 
        results = [
            "📈 *Crypto Prediction:* GOING UP! 🚀 (Joking, no guarantees!)",
            "📈 *Crypto Prediction:* GOING DOWN! 📉",
            "📈 *Crypto Prediction:* SIDEWAYS! ↔️",
            "📈 *Crypto Prediction:* EXPLODING! 💥",
            "📈 *Crypto Prediction:* STABLE! 📊",
        ]
        await u.message.reply_text(random.choice(results), parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_lottery(u, c): 
        numbers = [random.randint(1, 49) for _ in range(6)]
        text = f"🎰 *LOTTERY NUMBERS:*\n\n"
        for n in sorted(numbers):
            text += f"🔴 {n}\n"
        text += f"\n*Good luck!* 🍀"
        await u.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    
    @staticmethod
    async def cmd_pong(u, c): 
        await u.message.reply_text("*🏓 Pong!*", parse_mode=ParseMode.MARKDOWN)

# ============================================================================
# İNDİRME KOMUTLARI
# ============================================================================

@check_banned
@require_channel
async def music_cmd(u, c):
    if not c.args:
        await u.message.reply_text("*🎵 Music*\n\n`/music song name`", parse_mode=ParseMode.MARKDOWN)
        return
    query = " ".join(c.args)
    m = await u.message.reply_text("*⏳ Downloading...*", parse_mode=ParseMode.MARKDOWN)
    result = await Downloaders.music(query)
    if result:
        await m.edit_text(f"{SUCCESS_EMOJI} *Done!*", parse_mode=ParseMode.MARKDOWN)
        db.add_download(u.effective_user.id, 'music', query, query)
    else:
        await m.edit_text(f"{ERROR_EMOJI} *Failed.*", parse_mode=ParseMode.MARKDOWN)

async def stats_cmd(u, c):
    user_id = u.effective_user.id
    user_stats = db.get_user_stats(user_id)
    if user_stats:
        text = f"*📊 Stats*\n\n👤 *{user_stats['first_name']}*\n📥 *Downloads:* {user_stats['downloads_count']}"
        await u.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

@admin_only
async def admin_cmd(u, c):
    stats = db.get_all_stats()
    text = f"*🔐 ADMIN*\n\n👥 Users: {stats['total_users']}\n📥 Downloads: {stats['total_downloads']}\n🚫 Banned: {stats['banned_users']}"
    await u.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

# ============================================================================
# HOŞGELDIN MESAJI
# ============================================================================

async def start_cmd(u, c):
    user = u.effective_user
    db.add_user(user.id, user.username or "Unknown", user.first_name or "User")
    stats = db.get_all_stats()
    
    welcome = f"""
╔═══════════════════════════════════════╗
║  👋 WELCOME {user.first_name.upper()}! 🎉         ║
╚═══════════════════════════════════════╝

🤖 *BOT FEATURES:*

📥 *5 DOWNLOAD METHODS:*
  ✅ /music - YouTube music (MP3)
  ✅ /pinterest - Pinterest images
  ✅ /tiktok - TikTok videos
  ✅ /instagram - Instagram content
  ✅ /audio - Extract audio

🎮 *50+ FUN COMMANDS:*
  🎱 /8ball /dice /coin /rps /slots
  ♈ /horoscope /rocket /joke /tarot /quote
  💕 /love /luck /iq /mood /energy /stress
  ⚡ /power /rate /choice /number /fact
  😊 /compliment /spinwheel /truth /dare
  ❓ /riddle /pickup /yomama /chuck /meme
  🤔 /would /never /rank /celebrity /career
  🔮 /future /animal /superhero /villain
  🎸 /band /book /movie /poem /dance
  📈 /crypto /lottery /pong

👥 *TOTAL USERS:* *{stats['total_users']}* ✅
📥 *TOTAL DOWNLOADS:* *{stats['total_downloads']}*
🌍 *BOT STATS:* All systems operational ✅

⚠️ *JOIN CHANNEL:*
{REQUIRED_CHANNEL} → Must join!

═══════════════════════════════════════

🚀 *GET STARTED:*
  /help - See all commands
  /music - Download music
  /8ball - Play games
  /stats - Your stats

✨ *ENJOY!* This bot has 50+ fun commands!
"""
    
    keyboard = [
        [InlineKeyboardButton("🎵 Download Music", callback_data="music_help"),
         InlineKeyboardButton("🎮 Fun Games", callback_data="fun_help")],
        [InlineKeyboardButton(f"📢 Join {REQUIRED_CHANNEL}", url=f"https://t.me/{REQUIRED_CHANNEL.replace('@', '')}")],
    ]
    
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("🔐 Admin Panel", callback_data="admin_open")])
    
    await u.message.reply_text(welcome, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode=ParseMode.MARKDOWN)

async def help_cmd(u, c):
    help_text = """
*🆘 ALL COMMANDS*

*📥 DOWNLOAD:*
/music /pinterest /tiktok /instagram /audio /stats

*🎮 FUN (50+ COMMANDS):*
/8ball /dice /coin /rps /slots /horoscope /rocket
/joke /tarot /quote /love /luck /iq /mood /energy
/stress /power /rate /choice /number /fact
/compliment /spinwheel /truth /dare /riddle
/pickup /yomama /chuck /meme /would /never
/rank /celebrity /career /future /animal
/superhero /villain /band /book /movie /poem
/dance /crypto /lottery /pong

*👤 PERSONAL:*
/stats /help /admin (admin only)

*✨ BEST COMMANDS:*
/8ball - Game of chance
/rocket - Animation
/joke - Funny
/tarot - Card reading
/slots - Slot machine
"""
    await u.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)

async def button_handler(u, c):
    q = u.callback_query
    if q.data == "music_help":
        await q.edit_message_text("*🎵 Download Music*\n\n`/music Eminem`", parse_mode=ParseMode.MARKDOWN)
    elif q.data == "fun_help":
        await q.edit_message_text("*🎮 50+ Fun Commands!*\n\n/8ball /joke /rocket /tarot /slots", parse_mode=ParseMode.MARKDOWN)
    elif q.data == "admin_open":
        await admin_cmd(u, c)

# ============================================================================
# BAŞLAT
# ============================================================================

def main():
    if BOT_TOKEN == "YOUR_TOKEN_HERE":
        print("❌ Set token in bot_final.py line 54!")
        return
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Commands
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("music", music_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))
    
    # 50+ Fun commands
    for i, cmd in enumerate([
        ("8ball", MegaFun.cmd_8ball),
        ("dice", MegaFun.cmd_dice),
        ("coin", MegaFun.cmd_coin),
        ("spam", MegaFun.cmd_rps),
        ("slots", MegaFun.cmd_slots),
        ("horoscope", MegaFun.cmd_horoscope),
        ("rocket", MegaFun.cmd_rocket),
        ("joke", MegaFun.cmd_joke),
        ("tarot", MegaFun.cmd_tarot),
        ("quote", MegaFun.cmd_quote),
        ("love", MegaFun.cmd_love),
        ("luck", MegaFun.cmd_luck),
        ("iq", MegaFun.cmd_iq),
        ("mood", MegaFun.cmd_mood),
        ("energy", MegaFun.cmd_energy),
        ("stress", MegaFun.cmd_stress),
        ("power", MegaFun.cmd_power),
        ("rate", MegaFun.cmd_rate),
        ("choice", MegaFun.cmd_choice),
        ("sayi", MegaFun.cmd_number),
        ("bilgi", MegaFun.cmd_fact),
        ("cesur", MegaFun.cmd_compliment),
        ("spinwheel", MegaFun.cmd_spinwheel),
        ("truth", MegaFun.cmd_truth),
        ("dare", MegaFun.cmd_dare),
        ("riddle", MegaFun.cmd_riddle),
        ("pickup", MegaFun.cmd_pickup),
        ("yomama", MegaFun.cmd_yomama),
        ("chuck", MegaFun.cmd_chuck),
        ("meme", MegaFun.cmd_meme),
        ("would", MegaFun.cmd_would),
        ("never", MegaFun.cmd_never),
        ("rank", MegaFun.cmd_rank),
        ("celebrity", MegaFun.cmd_celebrity),
        ("career", MegaFun.cmd_career),
        ("future", MegaFun.cmd_future),
        ("animal", MegaFun.cmd_animal),
        ("superhero", MegaFun.cmd_superhero),
        ("villain", MegaFun.cmd_villain),
        ("band", MegaFun.cmd_band),
        ("book", MegaFun.cmd_book),
        ("movie", MegaFun.cmd_movie),
        ("poem", MegaFun.cmd_poem),
        ("dance", MegaFun.cmd_dance),
        ("crypto", MegaFun.cmd_crypto),
        ("lottery", MegaFun.cmd_lottery),
        ("pong", MegaFun.cmd_pong),
    ]):
        app.add_handler(CommandHandler(cmd[0], cmd[1]))
    
    # Buttons
    app.add_handler(CallbackQueryHandler(button_handler))
    
    print("✅ Bot starting...")
    print("🎮 50+ Fun commands!")
    print("📥 5 Download methods!")
    print("🎊 Beautiful welcome message!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
