import re, os, random, asyncio, aiohttp, yt_dlp
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import ContextTypes
from telegram.constants import ParseMode
from config import ADMIN_ID, DEVELOPER_LINK, KANAL_LINK

TMP = os.path.expanduser("~/tmp")
os.makedirs(TMP, exist_ok=True)
EXECUTOR = ThreadPoolExecutor(max_workers=10)
ACTIVE_USERS = set()
ACTIVE_GROUPS = {}
FOOTBALL_KEY = "e1be7952c9c64a40b2dfd82ba0945620"

def track(update):
    if update.effective_user:
        ACTIVE_USERS.add(update.effective_user.id)
    if update.effective_chat and update.effective_chat.id < 0:
        gid = update.effective_chat.id
        ACTIVE_GROUPS[gid] = ACTIVE_GROUPS.get(gid, 0) + 1

def ana_menu_kb(bot_username):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 Komutlar", callback_data="menu_komutlar"),
         InlineKeyboardButton("➕ Beni Gruba Ekle", url="https://t.me/" + bot_username + "?startgroup=true")],
        [InlineKeyboardButton("👨‍💻 Developer", url=DEVELOPER_LINK),
         InlineKeyboardButton("🤖 Ben Neyim?", callback_data="menu_benneyim")],
        [InlineKeyboardButton("📢 Kanal", url=KANAL_LINK)]
    ])

def geri_kb(callback="menu_ana"):
    return InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Geri", callback_data=callback)]])

async def ydl_calistir(ydl_opts, query, download=True):
    loop = asyncio.get_running_loop()
    def _c():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(query, download=download)
    return await loop.run_in_executor(EXECUTOR, _c)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    user = update.effective_user
    mention = "[" + user.first_name + "](tg://user?id=" + str(user.id) + ")"
    text = "*Hosgeldin, " + mention + "!*\n\nAd: `" + user.first_name + "`\nID: `" + str(user.id) + "`\nKullanici: @" + (user.username if user.username else "Yok") + "\n\n_Butonlarla ozelliklerimi kesf!_ 👇"
    await update.message.reply_text(text, reply_markup=ana_menu_kb(context.bot.username), parse_mode=ParseMode.MARKDOWN)

async def callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    data = q.data
    try:
        await q.answer()
    except:
        pass

    if data == "menu_ana":
        user = q.from_user
        mention = "[" + user.first_name + "](tg://user?id=" + str(user.id) + ")"
        text = "*Hosgeldin, " + mention + "!*\n\nAd: `" + user.first_name + "`\nID: `" + str(user.id) + "`\nKullanici: @" + (user.username if user.username else "Yok") + "\n\n_Butonlarla ozelliklerimi kesf!_ 👇"
        await q.edit_message_text(text, reply_markup=ana_menu_kb(context.bot.username), parse_mode=ParseMode.MARKDOWN)

    elif data == "menu_komutlar":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🎵 Muzik ve Indirme", callback_data="kom_muzik")],
            [InlineKeyboardButton("🎮 Eglence Oyunlari", callback_data="kom_oyun")],
            [InlineKeyboardButton("🛠 Faydali Araclar", callback_data="kom_arac")],
            [InlineKeyboardButton("⚽ Lig Komutlari", callback_data="kom_lig")],
            [InlineKeyboardButton("◀️ Geri", callback_data="menu_ana")]
        ])
        await q.edit_message_text("*Komutlar*\n\n_Kategori sec:_", reply_markup=kb, parse_mode=ParseMode.MARKDOWN)

    elif data == "kom_muzik":
        text = "*Muzik ve Indirme*\n\n/muzik sarki adi - sarki indirir\n/sanatci sanatci adi - sarki listesi\n\nTikTok Instagram Pinterest linki at otomatik indirir"
        await q.edit_message_text(text, reply_markup=geri_kb("menu_komutlar"), parse_mode=ParseMode.MARKDOWN)

    elif data == "kom_oyun":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("📊 Olcer Komutlari", callback_data="oyun_1")],
            [InlineKeyboardButton("🎭 Eglence Komutlari", callback_data="oyun_2")],
            [InlineKeyboardButton("🕹 Oyun Komutlari", callback_data="oyun_3")],
            [InlineKeyboardButton("◀️ Geri", callback_data="menu_komutlar")]
        ])
        await q.edit_message_text("*Eglence Komutlari*\n\nSadece grupta calisir!\n\nKategori sec:", reply_markup=kb, parse_mode=ParseMode.MARKDOWN)

    elif data == "oyun_1":
        text = "*Olcer Komutlari*\n\n/iq /ask /evlen /arkadas /sans /patron /zengin /yakis /guzel /boy /kilo /kac_yasinda /deli /sinir /tembellik /zeka /spor /lider /romantik /cesaret /sabir /mutluluk /uzuntu /gurur /cimrilik /komiklik /uyku /hizli /guclu /masum"
        await q.edit_message_text(text, reply_markup=geri_kb("kom_oyun"))

    elif data == "oyun_2":
        text = "*Eglence Komutlari*\n\n/burc /falomi /dua /siir /fikra /caps /kufur /hakaret /ovgu /motivasyon /kader /renk /hayvan /meslek /sehir /yemek /film /dizi /muzik_oner /kar /su /superhero /karakter /kotu /vampir /zombi /ninja /korsan /astronot"
        await q.edit_message_text(text, reply_markup=geri_kb("kom_oyun"))

    elif data == "oyun_3":
        text = "*Oyun Komutlari*\n\n/zar /yazi_tura /8top /sayi_tahmin /tahmin /kelime_oyunu /coz /yalanci /akilli /sahtekar /uyaniklik /dedektif /mucit /hacker /muzisyen /ressam /kahraman /esrarengiz /mizah /kismetli /hosgorulu /seref"
        await q.edit_message_text(text, reply_markup=geri_kb("kom_oyun"))

    elif data == "kom_arac":
        text = "*Faydali Araclar*\n\n/id - kendi idn\n/id @kullanici - kullanici id\n/hava Istanbul - hava durumu\n/iftar Istanbul - iftar vakti\n/sahur Istanbul - sahur vakti\n/imsakiye Istanbul - tum vakitler\n/anlikmac Galatasaray - mac skoru\n/cevir metin - turkceye cevir\n/mute /unmute /kick /ban /warn"
        await q.edit_message_text(text, reply_markup=geri_kb("menu_komutlar"), parse_mode=ParseMode.MARKDOWN)

    elif data == "kom_lig":
        text = "*Lig Komutlari*\n\n/suplig - Premier Lig\n/bundesliga - Bundesliga\n/laliga - La Liga\n/seriea - Serie A\n/ligue1 - Ligue 1\n/sampiyonlar - Sampiyonlar Ligi\n/europalig - Avrupa Ligi\n/konferans - Konferans Ligi\n\nDetay icin sonuna detay ekle:\n/bundesligadetay /laligadetay vs."
        await q.edit_message_text(text, reply_markup=geri_kb("menu_komutlar"), parse_mode=ParseMode.MARKDOWN)

    elif data == "menu_benneyim":
        text = "*Ben Neyim?*\n\n_Gelismis bir Telegram botuyum._\n\n150+ eglence komutu\nMuzik indirme\nTikTok Instagram Pinterest filigransiz\nSes ve video ayri ayri\nHava iftar sahur mac ceviri\nLig takibi\n\n*Gelistirici:* @RewtSanal"
        await q.edit_message_text(text, reply_markup=geri_kb("menu_ana"), parse_mode=ParseMode.MARKDOWN)

    elif data.startswith("sarkiindir_"):
        url = data.replace("sarkiindir_", "", 1)
        try:
            await q.edit_message_text("_Sarki indiriliyor..._", parse_mode=ParseMode.MARKDOWN)
        except:
            pass
        await _indir_muzik_url(q.message, context, url)

    elif data == "admin_panel":
        if q.from_user.id != ADMIN_ID:
            return
        await _admin_panel_mesaj(q.message, context, edit=True)

    elif data == "admin_duyuru":
        if q.from_user.id != ADMIN_ID:
            return
        context.user_data["duyuru_bekle"] = True
        await q.edit_message_text("*Duyuru*\n\nDuyuru metnini yaz:", parse_mode=ParseMode.MARKDOWN)

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    chat = update.effective_chat
    if update.message.reply_to_message:
        target = update.message.reply_to_message.from_user
        await update.message.reply_text("*ID*\nAd: `" + target.first_name + "`\nID: `" + str(target.id) + "`", parse_mode=ParseMode.MARKDOWN)
        return
    if context.args:
        username = context.args[0].lstrip("@")
        try:
            u = await context.bot.get_chat("@" + username)
            await update.message.reply_text("*ID*\nAd: `" + u.first_name + "`\nID: `" + str(u.id) + "`", parse_mode=ParseMode.MARKDOWN)
        except:
            await update.message.reply_text("_Kullanici bulunamadi._", parse_mode=ParseMode.MARKDOWN)
        return
    if chat.type in ["group", "supergroup"]:
        await update.message.reply_text("*Grup ID*\nGrup: `" + chat.title + "`\nID: `" + str(chat.id) + "`", parse_mode=ParseMode.MARKDOWN)
    else:
        user = update.effective_user
        await update.message.reply_text("*Senin IDn*\nAd: `" + user.first_name + "`\nID: `" + str(user.id) + "`", parse_mode=ParseMode.MARKDOWN)

async def cevir_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    metin = None
    if update.message.reply_to_message and update.message.reply_to_message.text:
        metin = update.message.reply_to_message.text
    elif context.args:
        metin = " ".join(context.args)
    if not metin:
        await update.message.reply_text("_Kullanim: /cevir metin_", parse_mode=ParseMode.MARKDOWN)
        return
    bek = await update.message.reply_text("_Ceviriliyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            params = {"client": "gtx", "sl": "auto", "tl": "tr", "dt": "t", "q": metin}
            async with session.get("https://translate.googleapis.com/translate_a/single", params=params) as r:
                d = await r.json(content_type=None)
                translated = "".join([item[0] for item in d[0] if item[0]])
                lang_code = d[2] if len(d) > 2 else "?"
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("*Ceviri*\nDil: `" + str(lang_code) + "`\nTurkce: _" + translated + "_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Ceviri hatasi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def hava_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    if not context.args:
        await update.message.reply_text("_Kullanim: /hava Istanbul_", parse_mode=ParseMode.MARKDOWN)
        return
    sehir = " ".join(context.args)
    bek = await update.message.reply_text("_" + sehir + " hava durumu aliniyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://wttr.in/" + sehir + "?format=j1") as r:
                d = await r.json(content_type=None)
        cur = d["current_condition"][0]
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("*" + sehir.title() + " Hava*\nSicaklik: `" + cur["temp_C"] + "C`\nHissedilen: `" + cur["FeelsLikeC"] + "C`\nNem: `%" + cur["humidity"] + "`\nRuzgar: `" + cur["windspeedKmph"] + " km/h`", parse_mode=ParseMode.MARKDOWN)
    except:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Hava durumu alinamadi._", parse_mode=ParseMode.MARKDOWN)

async def iftar_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    await _namaz_vakti(update, context, "iftar")

async def sahur_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    await _namaz_vakti(update, context, "sahur")

async def imsakiye_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    if not context.args:
        await update.message.reply_text("_Kullanim: /imsakiye Istanbul_", parse_mode=ParseMode.MARKDOWN)
        return
    sehir = " ".join(context.args)
    bek = await update.message.reply_text("_" + sehir + " vakitleri aliniyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            headers = {"User-Agent": "TelegramBot/1.0"}
            async with session.get("https://nominatim.openstreetmap.org/search?q=" + sehir + ",Turkey&format=json&limit=1", headers=headers) as r:
                geo = await r.json()
            if not geo:
                await bek.delete()
                await update.message.reply_text("_Sehir bulunamadi._", parse_mode=ParseMode.MARKDOWN)
                return
            lat, lon = geo[0]["lat"], geo[0]["lon"]
            today = datetime.now()
            async with session.get("https://api.aladhan.com/v1/timings/" + str(today.day) + "-" + str(today.month) + "-" + str(today.year) + "?latitude=" + lat + "&longitude=" + lon + "&method=13") as r:
                d = await r.json()
        t = d["data"]["timings"]
        text = "*" + sehir.title() + " Namaz Vakitleri*\n\nImsak: `" + t["Imsak"] + "`\nSabah: `" + t["Fajr"] + "`\nGunes: `" + t["Sunrise"] + "`\nOgle: `" + t["Dhuhr"] + "`\nIkindi: `" + t["Asr"] + "`\nAksam: `" + t["Maghrib"] + "`\nYatsi: `" + t["Isha"] + "`\n\n_Hayirli olsun!_ 🤲"
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)
    except:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Vakit alinamadi._", parse_mode=ParseMode.MARKDOWN)

async def _namaz_vakti(update, context, tip):
    if not context.args:
        await update.message.reply_text("_Kullanim: /" + tip + " Istanbul_", parse_mode=ParseMode.MARKDOWN)
        return
    sehir = " ".join(context.args)
    bek = await update.message.reply_text("_" + sehir + " vakti aliniyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            headers = {"User-Agent": "TelegramBot/1.0"}
            async with session.get("https://nominatim.openstreetmap.org/search?q=" + sehir + ",Turkey&format=json&limit=1", headers=headers) as r:
                geo = await r.json()
            if not geo:
                try:
                    await bek.delete()
                except:
                    pass
                await update.message.reply_text("_Sehir bulunamadi._", parse_mode=ParseMode.MARKDOWN)
                return
            lat, lon = geo[0]["lat"], geo[0]["lon"]
            today = datetime.now()
            async with session.get("https://api.aladhan.com/v1/timings/" + str(today.day) + "-" + str(today.month) + "-" + str(today.year) + "?latitude=" + lat + "&longitude=" + lon + "&method=13") as r:
                d = await r.json()
        timings = d["data"]["timings"]
        vakit = timings["Maghrib"] if tip == "iftar" else timings["Fajr"]
        emoji = "🌙" if tip == "iftar" else "🌅"
        ad = "Iftar" if tip == "iftar" else "Sahur"
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("*" + emoji + " " + sehir.title() + " " + ad + "*\nVakit: `" + vakit + "`\n_Hayirli olsun!_ 🤲", parse_mode=ParseMode.MARKDOWN)
    except:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Vakit alinamadi._", parse_mode=ParseMode.MARKDOWN)

async def anlikmac_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    if not context.args:
        await update.message.reply_text("_Kullanim: /anlikmac Galatasaray_", parse_mode=ParseMode.MARKDOWN)
        return
    takim = " ".join(context.args)
    bek = await update.message.reply_text("_" + takim + " aranıyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://www.thesportsdb.com/api/v1/json/3/searchteams.php?t=" + takim) as r:
                td = await r.json()
            if not td.get("teams"):
                try:
                    await bek.delete()
                except:
                    pass
                await update.message.reply_text("_Takim bulunamadi._", parse_mode=ParseMode.MARKDOWN)
                return
            tid = td["teams"][0]["idTeam"]
            tname = td["teams"][0]["strTeam"]
            async with session.get("https://www.thesportsdb.com/api/v1/json/3/eventslast.php?id=" + tid) as r:
                events = await r.json()
        if not events.get("results"):
            try:
                await bek.delete()
            except:
                pass
            await update.message.reply_text("_Mac bulunamadi._", parse_mode=ParseMode.MARKDOWN)
            return
        mac = events["results"][0]
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("*" + tname + " Son Mac*\n_" + mac.get("strEvent","?") + "_\nSkor: `" + str(mac.get("intHomeScore","?")) + " - " + str(mac.get("intAwayScore","?")) + "`\nLig: _" + mac.get("strLeague","?") + "_\nTarih: `" + mac.get("dateEvent","?") + "`", parse_mode=ParseMode.MARKDOWN)
    except:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Mac bilgisi alinamadi._", parse_mode=ParseMode.MARKDOWN)

async def _lig_puan(update, context, kod, ad):
    bek = await update.message.reply_text("_" + ad + " bilgileri aliniyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            h = {"X-Auth-Token": FOOTBALL_KEY}
            async with session.get("https://api.football-data.org/v4/competitions/" + kod + "/standings", headers=h) as r:
                d = await r.json()
            async with session.get("https://api.football-data.org/v4/competitions/" + kod + "/matches?status=SCHEDULED", headers=h) as r:
                maclar = await r.json()
        tablo = "*" + ad + " Puan Tablosu*\n\n"
        try:
            for t in d["standings"][0]["table"][:8]:
                tablo += str(t["position"]) + ". " + t["team"]["shortName"] + " - " + str(t["points"]) + "p " + str(t["won"]) + "G " + str(t["draw"]) + "B " + str(t["lost"]) + "M\n"
        except:
            tablo += "Puan tablosu bulunamadi.\n"
        try:
            tablo += "\nYaklasan Maclar\n\n"
            for m in maclar["matches"][:5]:
                tablo += m["homeTeam"]["shortName"] + " vs " + m["awayTeam"]["shortName"] + " - " + m["utcDate"][:10] + "\n"
        except:
            tablo += "Mac bulunamadi."
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text(tablo)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Bilgi alinamadi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def _lig_detay(update, context, kod, ad):
    bek = await update.message.reply_text("_" + ad + " detaylari aliniyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        async with aiohttp.ClientSession() as session:
            h = {"X-Auth-Token": FOOTBALL_KEY}
            async with session.get("https://api.football-data.org/v4/competitions/" + kod + "/scorers", headers=h) as r:
                golcular = await r.json()
            async with session.get("https://api.football-data.org/v4/competitions/" + kod + "/standings", headers=h) as r:
                standings = await r.json()
        text = "*" + ad + " Detay*\n\n"
        try:
            text += "*En Iyi Golculer:*\n"
            for g in golcular["scorers"][:5]:
                text += g["player"]["name"] + " (" + g["team"]["shortName"] + ") - " + str(g["goals"]) + " gol\n"
        except:
            text += "Golcu bilgisi bulunamadi.\n"
        try:
            puan = standings["standings"][0]["table"]
            savunma = sorted(puan, key=lambda x: x["goalsAgainst"])[:3]
            hucum = sorted(puan, key=lambda x: x["goalsFor"], reverse=True)[:3]
            text += "\n*En Iyi Savunma:*\n"
            for t in savunma:
                text += t["team"]["shortName"] + " - " + str(t["goalsAgainst"]) + " yenilen\n"
            text += "\n*En Iyi Hucum:*\n"
            for t in hucum:
                text += t["team"]["shortName"] + " - " + str(t["goalsFor"]) + " gol\n"
        except:
            text += "Takim istatistigi bulunamadi."
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text(text)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Bilgi alinamadi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def suplig_command(update, context): await _lig_puan(update, context, "PL", "Premier Lig")
async def bundesliga_command(update, context): await _lig_puan(update, context, "BL1", "Bundesliga")
async def laliga_command(update, context): await _lig_puan(update, context, "PD", "La Liga")
async def seriea_command(update, context): await _lig_puan(update, context, "SA", "Serie A")
async def ligue1_command(update, context): await _lig_puan(update, context, "FL1", "Ligue 1")
async def sampiyonlar_command(update, context): await _lig_puan(update, context, "CL", "Sampiyonlar Ligi")
async def europalig_command(update, context): await _lig_puan(update, context, "EL", "Avrupa Ligi")
async def konferans_command(update, context): await _lig_puan(update, context, "ECL", "Konferans Ligi")
async def supligdetay_command(update, context): await _lig_detay(update, context, "PL", "Premier Lig")
async def bundesligadetay_command(update, context): await _lig_detay(update, context, "BL1", "Bundesliga")
async def laligadetay_command(update, context): await _lig_detay(update, context, "PD", "La Liga")
async def seried_command(update, context): await _lig_detay(update, context, "SA", "Serie A")
async def ligue1detay_command(update, context): await _lig_detay(update, context, "FL1", "Ligue 1")
async def sampiyonlardetay_command(update, context): await _lig_detay(update, context, "CL", "Sampiyonlar Ligi")
async def europaligdetay_command(update, context): await _lig_detay(update, context, "EL", "Avrupa Ligi")
async def konferansdetay_command(update, context): await _lig_detay(update, context, "ECL", "Konferans Ligi")

async def music_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    if not context.args:
        await update.message.reply_text("_Kullanim: /muzik Tarkan Simarik_", parse_mode=ParseMode.MARKDOWN)
        return
    query = " ".join(context.args)
    uid = update.effective_user.id
    bek = await update.message.reply_text("_🎵 " + query + " aranıyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        outtmpl = os.path.join(TMP, str(uid) + "_muzik.%(ext)s")
        ydl_opts = {"format": "bestaudio/best", "noplaylist": True, "quiet": True, "outtmpl": outtmpl,
                    "writethumbnail": True, "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}, {"key": "EmbedThumbnail"}]}
        info = await ydl_calistir(ydl_opts, "scsearch1:" + query, download=True)
        if not info or "entries" not in info:
            raise Exception("Bulunamadi")
        entry = info["entries"][0]
        title = entry.get("title", "Bilinmiyor")
        uploader = entry.get("uploader", "Bilinmiyor")
        filepath = os.path.join(TMP, str(uid) + "_muzik.mp3")
        thumb_path = None
        for ext in ["jpg", "jpeg", "png", "webp"]:
            tp = os.path.join(TMP, str(uid) + "_muzik." + ext)
            if os.path.exists(tp):
                thumb_path = tp
                break
        try:
            await bek.delete()
        except:
            pass
        with open(filepath, "rb") as f:
            tf = open(thumb_path, "rb") if thumb_path else None
            await update.message.reply_audio(f, title=title, performer=uploader, thumbnail=tf,
                caption="_🎵 " + title + "_\n_👤 " + uploader + "_", parse_mode=ParseMode.MARKDOWN)
            if tf:
                tf.close()
        os.remove(filepath)
        if thumb_path and os.path.exists(thumb_path):
            os.remove(thumb_path)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Muzik indirilemedi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def sanatci_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    if not context.args:
        await update.message.reply_text("_Kullanim: /sanatci Tarkan_", parse_mode=ParseMode.MARKDOWN)
        return
    query = " ".join(context.args)
    bek = await update.message.reply_text("_🎤 " + query + " aranıyor..._", parse_mode=ParseMode.MARKDOWN)
    try:
        info = await ydl_calistir({"quiet": True, "noplaylist": True, "extract_flat": True}, "scsearch10:" + query, download=False)
        if not info or "entries" not in info:
            raise Exception("Bulunamadi")
        buttons = []
        for i, entry in enumerate(info["entries"][:10]):
            title = entry.get("title", "Sarki " + str(i+1))[:50]
            url = entry.get("url") or entry.get("webpage_url", "")
            if url:
                buttons.append([InlineKeyboardButton("🎵 " + title, callback_data="sarkiindir_" + url)])
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("*🎤 " + query + "*\n_Sarkiya bas indir:_",
            reply_markup=InlineKeyboardMarkup(buttons), parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Sarki listesi alinamadi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def _indir_muzik_url(message, context, url):
    try:
        uid = random.randint(10000, 99999)
        outtmpl = os.path.join(TMP, str(uid) + "_cb.%(ext)s")
        ydl_opts = {"format": "bestaudio/best", "noplaylist": True, "quiet": True, "outtmpl": outtmpl,
                    "writethumbnail": True, "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}, {"key": "EmbedThumbnail"}]}
        info = await ydl_calistir(ydl_opts, url, download=True)
        title = info.get("title", "Sarki")
        uploader = info.get("uploader", "Bilinmiyor")
        filepath = os.path.join(TMP, str(uid) + "_cb.mp3")
        thumb_path = None
        for ext in ["jpg", "jpeg", "png", "webp"]:
            tp = os.path.join(TMP, str(uid) + "_cb." + ext)
            if os.path.exists(tp):
                thumb_path = tp
                break
        with open(filepath, "rb") as f:
            tf = open(thumb_path, "rb") if thumb_path else None
            await message.reply_audio(f, title=title, performer=uploader, thumbnail=tf,
                caption="_🎵 " + title + "_\n_👤 " + uploader + "_", parse_mode=ParseMode.MARKDOWN)
            if tf:
                tf.close()
        os.remove(filepath)
        if thumb_path and os.path.exists(thumb_path):
            os.remove(thumb_path)
    except Exception as e:
        await message.reply_text("_Indirme hatasi: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

TIKTOK_RE = re.compile(r'https?://[^\s]*tiktok\.com/[^\s]+|https?://vm\.tiktok\.com/[^\s]+')
INSTAGRAM_RE = re.compile(r'https?://[^\s]*instagram\.com/[^\s]+|https?://instagr\.am/[^\s]+')
PINTEREST_RE = re.compile(r'https?://[^\s]*pinterest\.[a-z.]+/[^\s]+|https?://pin\.it/[^\s]+')

async def url_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    metin = update.message.text or ""
    url = None
    platform = None
    for regex, name in [(TIKTOK_RE, "TikTok"), (INSTAGRAM_RE, "Instagram"), (PINTEREST_RE, "Pinterest")]:
        m = regex.search(metin)
        if m:
            url = m.group(0)
            platform = name
            break
    if not url:
        return
    if platform == "TikTok" and "/photo/" in url:
        await update.message.reply_text("_TikTok fotograf linkleri desteklenmiyor!_", parse_mode=ParseMode.MARKDOWN)
        return
    uid = update.effective_user.id
    bek = await update.message.reply_text(random.choice(["⏳ _Indiriliyor..._", "🔄 _Isleniyor..._", "📥 _Geliyor..._"]), parse_mode=ParseMode.MARKDOWN)
    try:
        outtmpl_v = os.path.join(TMP, str(uid) + "_url_v.%(ext)s")
        outtmpl_a = os.path.join(TMP, str(uid) + "_url_a.%(ext)s")
        info = await ydl_calistir({"format": "best[ext=mp4]/best", "outtmpl": outtmpl_v, "quiet": True, "noplaylist": True}, url, download=True)
        title = info.get("title", platform)
        video_path = None
        for ext in ["mp4", "mkv", "webm", "avi"]:
            vp = os.path.join(TMP, str(uid) + "_url_v." + ext)
            if os.path.exists(vp):
                video_path = vp
                break
        await ydl_calistir({"format": "bestaudio/best", "outtmpl": outtmpl_a, "quiet": True, "noplaylist": True,
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3"}]}, url, download=True)
        audio_path = os.path.join(TMP, str(uid) + "_url_a.mp3")
        try:
            await bek.delete()
        except:
            pass
        if video_path and os.path.exists(video_path):
            with open(video_path, "rb") as vf:
                await update.message.reply_video(vf, caption="_📥 " + platform + " — " + title + "_", parse_mode=ParseMode.MARKDOWN)
            os.remove(video_path)
        if os.path.exists(audio_path):
            with open(audio_path, "rb") as af:
                await update.message.reply_audio(af, title=title, caption="_🔊 " + platform + " — Ses_", parse_mode=ParseMode.MARKDOWN)
            os.remove(audio_path)
    except Exception as e:
        try:
            await bek.delete()
        except:
            pass
        await update.message.reply_text("_Indirme basarisiz: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def yeni_uye_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for uye in update.message.new_chat_members:
        if uye.is_bot:
            continue
        mention = "[" + uye.first_name + "](tg://user?id=" + str(uye.id) + ")"
        username = "@" + uye.username if uye.username else mention
        foto = None
        try:
            profil = await context.bot.get_user_profile_photos(uye.id, limit=1)
            if profil.total_count > 0:
                foto = profil.photos[0][0].file_id
        except:
            pass
        text = "*Hosgeldin, " + mention + "*🎉\n\n👤 Kullanici: " + username + "\nID: `" + str(uye.id) + "`\n\n_Gruba hosgeldin! Iyi eglenceler!_"
        if foto:
            await update.message.reply_photo(foto, caption=text, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

async def _hedef_bul(update, context):
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user
    if context.args:
        arg = context.args[0].lstrip("@")
        try:
            if arg.isdigit():
                u = await context.bot.get_chat_member(update.effective_chat.id, int(arg))
            else:
                u = await context.bot.get_chat_member(update.effective_chat.id, "@" + arg)
            return u.user
        except:
            try:
                u = await context.bot.get_chat("@" + arg)
                return u
            except:
                await update.message.reply_text("_Kullanici grupta bulunamadi! Once gruba girmis olmasi lazim._", parse_mode="Markdown")
                return None
    return None

async def mute_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        await update.message.reply_text("_Sadece grupta calisir!_", parse_mode=ParseMode.MARKDOWN)
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /mute @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.restrict_chat_member(update.effective_chat.id, hedef.id, ChatPermissions(can_send_messages=False))
        await update.message.reply_text("_🔇 " + hedef.first_name + " susturuldu!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def unmute_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /unmute @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        perms = ChatPermissions(can_send_messages=True, can_send_audios=True, can_send_documents=True,
            can_send_photos=True, can_send_videos=True, can_send_voice_notes=True,
            can_send_polls=True, can_send_other_messages=True, can_add_web_page_previews=True)
        await context.bot.restrict_chat_member(update.effective_chat.id, hedef.id, perms)
        await update.message.reply_text("_🔊 " + hedef.first_name + " susturma kaldirildi!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def kick_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /kick @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, hedef.id)
        await context.bot.unban_chat_member(update.effective_chat.id, hedef.id)
        await update.message.reply_text("_👢 " + hedef.first_name + " gruptan atildi!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def ban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /ban @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.ban_chat_member(update.effective_chat.id, hedef.id)
        await update.message.reply_text("_🚫 " + hedef.first_name + " banlandi!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def unban_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /unban @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.unban_chat_member(update.effective_chat.id, hedef.id)
        await update.message.reply_text("_✅ " + hedef.first_name + " bani kaldirildi!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def warn_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /warn @kullanici yaz!_", parse_mode=ParseMode.MARKDOWN)
        return
    uid = hedef.id
    cid = update.effective_chat.id
    key = "warn_" + str(cid) + "_" + str(uid)
    sayi = context.bot_data.get(key, 0) + 1
    context.bot_data[key] = sayi
    if sayi >= 3:
        try:
            await context.bot.ban_chat_member(cid, uid)
            context.bot_data[key] = 0
            await update.message.reply_text("_⚠️ " + hedef.first_name + " 3 uyari doldu, banlandi!_", parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("_⚠️ " + hedef.first_name + " uyarildi! (" + str(sayi) + "/3)_", parse_mode=ParseMode.MARKDOWN)

KISA_CEVAPLAR = {
    "evet": ["_Evet mi? Ne ozgun..._", "_Tebrikler deha._"],
    "hayir": ["_Hayir mi? Ilk kez karar verdin._", "_Evren titredi._"],
    "yok": ["_Yok mu? Hayatin gibi mi?_", "_Genelde akil eksik._"],
    "var": ["_Var mi? En az beyin gibi nadir._", "_Heyecanlandim..._"],
    "bilmem": ["_Bilmiyorsun tabii._", "_Bu kadar rahat soylenir mi?_"],
    "bilmiyorum": ["_En cok soyledigin cumle._", "_Normaldi._"],
    "tamam": ["_Tamam mi? Derin._", "_Zirve konusma._"],
    "olmaz": ["_Ne olursa olur ki senden?_", "_Etkileyici..._"],
    "oldu": ["_Buyuk olay..._", "_Mucize._"],
    "olur": ["_Felsefe dunyasina damga._", "_Her sey olur da sen olmuyorsun._"],
    "olamaz": ["_Seninle alakali mi?_", "_Gayet mumkun._"],
    "sen": ["_Cumle nerede?_", "_Yanlis bot._"],
    "ben": ["_Oz farkindalik rekor._", "_Kim oldugunu biliyor._"],
    "anlamadim": ["_Sasirmadim._", "_Donust._"],
    "anladim": ["_Gorelim..._", "_Tekrar sormayalim._"],
}

async def kisa_cevap_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    track(update)
    metin = (update.message.text or "").strip().lower().rstrip("!?.")
    cevaplar = KISA_CEVAPLAR.get(metin)
    if cevaplar:
        await update.message.reply_text(random.choice(cevaplar), parse_mode=ParseMode.MARKDOWN)

async def chat_member_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = update.chat_member
    if not result:
        return
    old = result.old_chat_member
    new = result.new_chat_member
    chat = result.chat
    if new.status == "kicked" and old.status != "kicked":
        await context.bot.send_message(chat.id, random.choice(["💥", "🔨", "⚡", "🚫", "💣"]) + " _Boom! " + new.user.first_name + " daha haklandi :))_", parse_mode=ParseMode.MARKDOWN)
    elif new.status == "restricted" and old.status != "restricted" and not new.can_send_messages:
        await context.bot.send_message(chat.id, "_🔇 Oh be, kafa dinleyecez desene ;) — " + new.user.first_name + "_", parse_mode=ParseMode.MARKDOWN)

async def duyuru_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if not context.user_data.get("duyuru_bekle"):
        return
    context.user_data["duyuru_bekle"] = False
    metin = update.message.text
    basarili = 0
    basarisiz = 0
    for gid in list(ACTIVE_GROUPS.keys()):
        try:
            await context.bot.send_message(gid, "*Duyuru*\n\n" + metin, parse_mode=ParseMode.MARKDOWN)
            basarili += 1
        except:
            basarisiz += 1
    await update.message.reply_text("_Duyuru gonderildi!\nBasarili: " + str(basarili) + "\nBasarisiz: " + str(basarisiz) + "_", parse_mode=ParseMode.MARKDOWN)

async def _admin_panel_mesaj(message, context, edit=False):
    if ACTIVE_GROUPS:
        en_aktif_id = max(ACTIVE_GROUPS, key=ACTIVE_GROUPS.get)
        try:
            ci = await context.bot.get_chat(en_aktif_id)
            en_aktif_ad = ci.title
        except:
            en_aktif_ad = str(en_aktif_id)
        en_aktif_sayi = ACTIVE_GROUPS[en_aktif_id]
    else:
        en_aktif_ad = "Henuz veri yok"
        en_aktif_sayi = 0
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton("📢 Duyuru Gonder", callback_data="admin_duyuru")],
        [InlineKeyboardButton("🔄 Yenile", callback_data="admin_panel")]
    ])
    text = "*Admin Paneli*\n\nAktif kullanici: `" + str(len(ACTIVE_USERS)) + "`\nEn aktif grup: _" + en_aktif_ad + "_\nMesaj sayisi: `" + str(en_aktif_sayi) + "`\nToplam grup: `" + str(len(ACTIVE_GROUPS)) + "`"
    if edit:
        await message.edit_text(text, reply_markup=kb, parse_mode=ParseMode.MARKDOWN)
    else:
        await message.reply_text(text, reply_markup=kb, parse_mode=ParseMode.MARKDOWN)


async def adminver_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        await update.message.reply_text("_Sadece grupta calisir!_", parse_mode=ParseMode.MARKDOWN)
        return
    plaka = " ".join(context.args[1:]) if context.args else "Admin"
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /adminver @kullanici plaka_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.promote_chat_member(
            update.effective_chat.id, hedef.id,
            can_delete_messages=True,
            can_restrict_members=True,
            can_pin_messages=True,
            can_invite_users=True
        )
        await context.bot.set_chat_administrator_custom_title(update.effective_chat.id, hedef.id, plaka[:16])
        await update.message.reply_text("_👑 " + hedef.first_name + " artik admin! Plaka: " + plaka + "_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def adminal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        await update.message.reply_text("_Sadece grupta calisir!_", parse_mode=ParseMode.MARKDOWN)
        return
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /adminal @kullanici_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.promote_chat_member(
            update.effective_chat.id, hedef.id,
            can_delete_messages=False,
            can_restrict_members=False,
            can_pin_messages=False,
            can_invite_users=False,
            can_manage_chat=False
        )
        await update.message.reply_text("_❌ " + hedef.first_name + " adminlikten alindi!_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def plakatak_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        await update.message.reply_text("_Sadece grupta calisir!_", parse_mode=ParseMode.MARKDOWN)
        return
    if not context.args:
        await update.message.reply_text("_Kullanim: /plaka @kullanici plaka adi_", parse_mode=ParseMode.MARKDOWN)
        return
    plaka = " ".join(context.args[1:]) if len(context.args) > 1 else context.args[0]
    hedef = await _hedef_bul(update, context)
    if not hedef:
        await update.message.reply_text("_Reply at veya /plaka @kullanici plaka adi_", parse_mode=ParseMode.MARKDOWN)
        return
    try:
        await context.bot.set_chat_administrator_custom_title(update.effective_chat.id, hedef.id, plaka[:16])
        await update.message.reply_text("_🏷 " + hedef.first_name + " plakasi: " + plaka + "_", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        await update.message.reply_text("_Hata: " + str(e) + "_", parse_mode=ParseMode.MARKDOWN)

async def temizle_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.type == "private":
        await update.message.reply_text("_Sadece grupta calisir!_", parse_mode=ParseMode.MARKDOWN)
        return
    sayi = int(context.args[0]) if context.args and context.args[0].isdigit() else 10
    try:
        silinecek = []
        async for msg in context.bot.get_chat_history(update.effective_chat.id, limit=sayi+1):
            silinecek.append(msg.message_id)
        for mid in silinecek:
            try:
                await context.bot.delete_message(update.effective_chat.id, mid)
            except:
                pass
    except:
        sil = await update.message.reply_text("_Mesajlar siliniyor..._", parse_mode=ParseMode.MARKDOWN)
        try:
            await update.message.delete()
            await sil.delete()
        except:
            pass

async def admin_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("_Sadece admin kullanabilir._", parse_mode=ParseMode.MARKDOWN)
        return
    await _admin_panel_mesaj(update.message, context)
