import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CommandHandler
from telegram.constants import ParseMode

# ════════════════════════════════════════════════════════════════════
#  YARDIMCI
# ════════════════════════════════════════════════════════════════════

def yuzde():
    return random.randint(1, 100)

def ad(update: Update) -> str:
    return update.effective_user.first_name

def reply_ad(update: Update):
    if update.message.reply_to_message:
        return update.message.reply_to_message.from_user.first_name
    return None

async def gruba_ekle_uyari(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """Oyun komutları sadece grupta çalışsın, DM'de gruba ekle butonu göster"""
    chat = update.effective_chat
    if chat.type == "private":
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("➕ Beni Gruba Ekle", url=f"https://t.me/{context.bot.username}?startgroup=true")
        ]])
        await update.message.reply_text(
            "_⚠️ Bu komut sadece grupta çalışır\\!\nBeni grubuna ekle ve orada dene:_",
            reply_markup=kb,
            parse_mode=ParseMode.MARKDOWN_V2
        )
        return True
    return False

# ════════════════════════════════════════════════════════════════════
#  OYUN KOMUTLARI
# ════════════════════════════════════════════════════════════════════

async def zar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    sayi = random.randint(1, 6)
    emoji_map = {1:"1️⃣",2:"2️⃣",3:"3️⃣",4:"4️⃣",5:"5️⃣",6:"6️⃣"}
    await update.message.reply_text(
        f"*🎲 Zar Atıldı!*\n\n_{ad(update)} zar attı ve... {emoji_map[sayi]} geldi!_",
        parse_mode=ParseMode.MARKDOWN
    )

async def yazi_tura(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    sonuc = random.choice(["🪙 Yazı", "🔵 Tura"])
    await update.message.reply_text(
        f"*🪙 Yazı-Tura*\n\n_{ad(update)} fırlattı ve..._ *{sonuc}* _geldi!_",
        parse_mode=ParseMode.MARKDOWN
    )

async def iq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = random.randint(55, 160)
    yorum = (
        "🧠 _Dahi seviyesinde!_" if puan > 140 else
        "📚 _Oldukça zeki._" if puan > 120 else
        "😐 _Ortalama işte._" if puan > 95 else
        "🤔 _Biraz düşün bazen._" if puan > 75 else
        "😬 _Kaygılanmaya başlayabiliriz..._"
    )
    await update.message.reply_text(
        f"*🧠 IQ Ölçer*\n\n_{hedef} için IQ:_ `{puan}`\n{yorum}",
        parse_mode=ParseMode.MARKDOWN
    )

async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*💘 Aşk Ölçer*\n\n_{hedef} şu an:_ `%{puan}` _aşık!_\n"
        + ("_Vay be, resmen yanıyor!_ 🔥" if puan > 80 else
           "_Biraz ilgi var, az biraz._ 💕" if puan > 50 else
           "_Daha çok çalışman lazım._ 😅"),
        parse_mode=ParseMode.MARKDOWN
    )

async def evlen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*💍 Evlilik Ölçer*\n\n_{hedef} evliliğe ne kadar hazır?_ `%{puan}`\n"
        + ("_Nikah ne zaman?_ 🎊" if puan > 80 else
           "_Biraz daha düşün._ 🤔" if puan > 50 else
           "_Şimdilik hayır._ 😂"),
        parse_mode=ParseMode.MARKDOWN
    )

async def arkadas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🤝 Arkadaşlık Skoru*\n\n_{hedef}:_ `%{puan}` _iyi arkadaş!_\n"
        + ("_Bu insan altın!_ 🥇" if puan > 80 else
           "_Fena değil, idare eder._ 😌" if puan > 50 else
           "_Uzak dur biraz._ 😬"),
        parse_mode=ParseMode.MARKDOWN
    )

async def sans(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🍀 Şans Ölçer*\n\n_{hedef} bugün:_ `%{puan}` _şanslı!_\n"
        + ("_Bugün loto oyna!_ 🎰" if puan > 85 else
           "_Ortalama bir gün._ 😐" if puan > 50 else
           "_Evde kal bugün._ 😅"),
        parse_mode=ParseMode.MARKDOWN
    )

async def patron(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*👔 Patron Ölçer*\n\n_{hedef}:_ `%{puan}` _patron!_\n"
        + ("_Gerçek patron bu!_ 💼" if puan > 80 else
           "_Biraz daha çalış._ 📋" if puan > 50 else
           "_Sen çalışan kal._ 😄"),
        parse_mode=ParseMode.MARKDOWN
    )

async def zengin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*💰 Zenginlik Skoru*\n\n_{hedef}:_ `%{puan}` _zengin!_\n"
        + ("_Milyoner bu!_ 🤑" if puan > 85 else
           "_Geçinir gider._ 💸" if puan > 50 else
           "_Bütçeni kontrol et._ 😬"),
        parse_mode=ParseMode.MARKDOWN
    )

async def yakis(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*😎 Yakışıklılık Ölçer*\n\n_{hedef}:_ `%{puan}` _yakışıklı!_\n"
        + ("_Brad Pitt'e selam yolla._ 😍" if puan > 85 else
           "_İdare eder._ 😐" if puan > 50 else
           "_Güzellik içtendir derler..._ 😇"),
        parse_mode=ParseMode.MARKDOWN
    )

async def guzel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*💅 Güzellik Ölçer*\n\n_{hedef}:_ `%{puan}` _güzel!_\n"
        + ("_Ayna bakmadan çık dışarı!_ 🌟" if puan > 85 else
           "_Fena sayılmaz._ 😊" if puan > 50 else
           "_Filtre olmadan fotoğraf çekme._ 😅"),
        parse_mode=ParseMode.MARKDOWN
    )

async def kac_yasinda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    yas = random.randint(16, 70)
    await update.message.reply_text(
        f"*🎂 Yaş Tahmini*\n\n_{hedef} görünüşe göre:_ `{yas} yaşında`!\n_Doğru mu?_ 😄",
        parse_mode=ParseMode.MARKDOWN
    )

async def boy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    boyolc = random.randint(155, 200)
    await update.message.reply_text(
        f"*📏 Boy Ölçer*\n\n_{hedef}:_ `{boyolc} cm`!\n"
        + ("_Uzunlar kulübüne hoşgeldin!_ 🏀" if boyolc > 185 else
           "_Normal, sorun yok._ 😄" if boyolc > 170 else
           "_Kısa ama tatlı!_ 🐣"),
        parse_mode=ParseMode.MARKDOWN
    )

async def kilo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    kg = random.randint(45, 120)
    await update.message.reply_text(
        f"*⚖️ Kilo Ölçer*\n\n_{hedef}:_ `{kg} kg`!\n"
        + ("_Biraz spor şart._ 😅" if kg > 95 else
           "_İdeal kiloda!_ 💪" if kg > 60 else
           "_Biraz daha ye!_ 🍕"),
        parse_mode=ParseMode.MARKDOWN
    )

async def top8(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    cevaplar = [
        "_Kesinlikle evet!_ ✅",
        "_Hayır, asla._ ❌",
        "_Belki, kim bilir..._ 🤔",
        "_Sorma bile._ 😶",
        "_Cevap bende yok._ 🙃",
        "_Evet ama pişman olursun._ 😏",
        "_Zaman gösterir._ ⏳",
        "_İşaretler olumsuz._ 🚫",
    ]
    soru = " ".join(context.args) if context.args else "Soru?"
    await update.message.reply_text(
        f"*🎱 Sihirli 8 Top*\n\n_Soru: {soru}_\n\n{random.choice(cevaplar)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def burç(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    burclar = {
        "Koç":"♈ _Bugün enerjin çok yüksek, dikkatli kullan._",
        "Boğa":"♉ _Maddi konularda temkinli ol bugün._",
        "İkizler":"♊ _İletişim bugün çok güçlü, konuş!_",
        "Yengeç":"♋ _Duygusal bir gün seni bekliyor._",
        "Aslan":"♌ _Bugün sahnenin ortasındasın._",
        "Başak":"♍ _Detaycılığın bugün seni öne çıkaracak._",
        "Terazi":"♎ _Denge bugün çok önemli._",
        "Akrep":"♏ _Sezgilerin keskin bugün, kullan._",
        "Yay":"♐ _Özgürlük ve macera çağırıyor!_",
        "Oğlak":"♑ _Hedeflerine odaklan, başarı yakın._",
        "Kova":"♒ _Yaratıcılığın zirveye çıkacak._",
        "Balık":"♓ _Hayaller bugün gerçeğe dönüşebilir._",
    }
    burc_adi = random.choice(list(burclar.keys()))
    await update.message.reply_text(
        f"*🔮 Burç Yorumu*\n\n*{burc_adi}*\n{burclar[burc_adi]}",
        parse_mode=ParseMode.MARKDOWN
    )

async def falomi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    fallar = [
        "_Yakında beklenmedik bir haber alacaksın..._",
        "_Bir yabancı hayatını değiştirecek._",
        "_Para yakında kapını çalacak, kapıyı aç._",
        "_Eski bir arkadaş aklına gelecek, belki haklıdır._",
        "_Büyük bir karar vermek üzeresin, doğru olanı seç._",
        "_Aşk işlerinde heyecanlı günler yaklaşıyor._",
        "_Sağlığına dikkat et, biraz dinlen._",
        "_Yolculuk seni bekliyor, bavulunu hazırla._",
    ]
    await update.message.reply_text(
        f"*🔮 Fal Bakıyorum...*\n\n_{ad(update)} için fal:_\n\n{random.choice(fallar)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def dua(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    dualar = [
        "_Ya Rabbi, bize sabır ver._",
        "_Ya Rabbi, rızkımızı bol et._",
        "_Ya Rabbi, sağlık ver._",
        "_Ya Rabbi, ailemizi koru._",
        "_Ya Rabbi, doğru yoldan ayırma._",
        "_Ya Rabbi, şükredebilen kullarından eyle._",
    ]
    await update.message.reply_text(
        f"*🤲 Dua*\n\n{random.choice(dualar)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def siir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    siirler = [
        "_Hayat bir yolculuk,\nHer adım bir öğreti,\nYürü ama durmadan,\nBak ufka gülümseyerek._",
        "_Yağmur damlaları gibi,\nHayat iner üstüne,\nEğil ama kırılma,\nGüneş çıkar ardından._",
        "_Kelimeler bazen yetmez,\nSessizlik konuşur bazen,\nAnla ki en derin sevgi,\nSözsüz kalır içte._",
    ]
    await update.message.reply_text(
        f"*📜 Şiir*\n\n{random.choice(siirler)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def fikra(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    fikralar = [
        "_Temel lokantaya girmiş. Garson sormuş:\n— Ne içersiniz?\n— Su.\n— Maden mi, soda mı?\n— Karar ver kardeşim, ben susuzum!_ 😄",
        "_Öğretmen sormuş:\n— Hasan, 5 + 5 kaç eder?\n— Bilmiyorum öğretmenim.\n— Peki 10 - 0 ne eder?\n— O da bilmiyorum ama ikisi aynı olduğuna göre ikisi de bilmiyorum!_ 😂",
        "_Doktor hastaya sormuş:\n— Hiç uyumuyor musunuz?\n— Hayır doktor bey.\n— Gece ne yapıyorsunuz?\n— Sabahın ne zaman olacağını bekliyorum._",
    ]
    await update.message.reply_text(
        f"*😄 Fıkra*\n\n{random.choice(fikralar)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def caps(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    capsleri = [
        "_Benim gibi birini bulmak zor, neyseki aramıyorlar._",
        "_Sessizliğim sizi rahat ettirsin, konuşunca pişman olursunuz._",
        "_Hatalarımdan ders aldım. Artık hata yapmıyorum. Şimdi felaket üretiyorum._",
        "_Sabahları güçlükle kalkıyorum ama öğleden sonra formuma giriyorum. Maalesef iş saatleri öğleden önce bitiyor._",
        "_Siz uyurken ben de uyuyorum, farkımız yok._",
    ]
    await update.message.reply_text(random.choice(capsleri), parse_mode=ParseMode.MARKDOWN)

async def kufur(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    hakaretler = [
        f"_{hedef}, sen Einstein'dan sonra gelen ikinci mucizesin ama o fizik bulmuş, sen ne buldun?_",
        f"_{hedef}'in zekası ile ampul yakmak isteseniz, karanlıkta kalırsınız._",
        f"_{hedef}, akıllı insanlarla zaman geçirirsen elin yüzün düzelir belki._",
        f"_{hedef} için özel not: Aynaya bakınca düşünmeye başla._",
        f"_Sevgili {hedef}, seninle aynı odada olmak bile bir başarı sayılır artık._",
    ]
    await update.message.reply_text(random.choice(hakaretler), parse_mode=ParseMode.MARKDOWN)

async def ovgu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    ovguler = [
        f"_{hedef}! Sen bu grubun güneşisin, ay'ısın, yıldızısın! Resmen evrenin merkezisin!_ ⭐",
        f"_{hedef}, senin gibi birini bulmak için galaksi turuna çıkmak lazım. Eşsizsin!_ 🚀",
        f"_Bir {hedef} bir; dürüstlük, zeka, güzellik ve alçakgönüllülüğün birleşimi. Tebrikler!_ 🏆",
    ]
    await update.message.reply_text(random.choice(ovguler), parse_mode=ParseMode.MARKDOWN)

async def kader(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    kaderler = [
        f"_{ad(update)} için kader: Büyük bir sürpriz kapıda seni bekliyor..._",
        f"_{ad(update)} için kader: Bugün aldığın kararlar geleceğini şekillendirecek._",
        f"_{ad(update)} için kader: Yakında hayatına biri girecek ya da çıkacak._",
    ]
    await update.message.reply_text(random.choice(kaderler), parse_mode=ParseMode.MARKDOWN)

async def renk(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    renkler = ["🔴 Kırmızı", "🔵 Mavi", "🟢 Yeşil", "🟡 Sarı", "🟣 Mor", "🟠 Turuncu", "⚫ Siyah", "⚪ Beyaz"]
    anlamlar = {
        "🔴 Kırmızı": "Güçlü ve tutkulu bir aura!",
        "🔵 Mavi":    "Sakin ve güvenilir bir ruh.",
        "🟢 Yeşil":   "Doğayla uyumlu, huzurlu.",
        "🟡 Sarı":    "Neşeli ve enerjik!",
        "🟣 Mor":     "Gizemli ve yaratıcı.",
        "🟠 Turuncu": "Sosyal ve eğlenceli!",
        "⚫ Siyah":   "Derin ve karmaşık bir kişilik.",
        "⚪ Beyaz":   "Saf ve temiz bir ruh.",
    }
    renk = random.choice(renkler)
    await update.message.reply_text(
        f"*🎨 Aura Rengi*\n\n_{ad(update)}'ın aurası:_ *{renk}*\n_{anlamlar[renk]}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def hayvan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hayvanlar = [
        ("🦁 Aslan", "Lider ruhlu, güçlü."),
        ("🐺 Kurt",  "Sadık ama yalnız."),
        ("🦊 Tilki", "Zeki ve kurnaz."),
        ("🐻 Ayı",   "Güçlü ve koruyucu."),
        ("🦅 Kartal","Özgür ve yüksek hedefli."),
        ("🐬 Yunus", "Sosyal ve neşeli."),
        ("🦋 Kelebek","Değişime açık, güzel ruhlu."),
        ("🐢 Kaplumbağa","Sabırlı ve kararlı."),
    ]
    h, aciklama = random.choice(hayvanlar)
    await update.message.reply_text(
        f"*🐾 Hayvan Ruhun*\n\n_{ad(update)}: {h}_\n_{aciklama}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def meslek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    meslekler = [
        "👨‍💻 Yazılımcı", "👨‍🎨 Sanatçı", "👨‍🍳 Şef", "👨‍⚕️ Doktor",
        "🎭 Oyuncu", "🎤 Müzisyen", "✈️ Pilot", "📸 Fotoğrafçı",
        "🏋️ Antrenör", "📚 Yazar", "🔬 Bilim İnsanı", "🎮 Oyun Tasarımcısı"
    ]
    await update.message.reply_text(
        f"*💼 Gelecekteki Mesleki*\n\n_{ad(update)}'ın mesleği:_ *{random.choice(meslekler)}*",
        parse_mode=ParseMode.MARKDOWN
    )

async def sehir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    sehirler = [
        ("🌆 İstanbul", "Kalabalık ama heyecanlı."),
        ("🌃 Ankara",   "Düzenli ve ciddi."),
        ("🌊 İzmir",    "Özgür ve modern."),
        ("🏔️ Trabzon",  "Doğa içinde huzurlu."),
        ("🌴 Antalya",  "Tatil gibi bir hayat."),
        ("🦅 Erzurum",  "Sert ama güçlü."),
    ]
    s, aciklama = random.choice(sehirler)
    await update.message.reply_text(
        f"*🗺️ Hangi Şehirde Yaşamalısın?*\n\n_{ad(update)}: {s}_\n_{aciklama}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def yemek(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    yemekler = [
        "🍕 Pizza", "🍔 Burger", "🌮 Tacos", "🍜 Ramen",
        "🥘 Türlü", "🍖 Et döner", "🥗 Salata (diyet günü 😅)",
        "🍣 Sushi", "🥙 Dürüm", "🍝 Makarna"
    ]
    await update.message.reply_text(
        f"*🍽️ Akşam Yemeği Kararı*\n\n_{ad(update)} bu akşam:_ *{random.choice(yemekler)}* _yemeli!_",
        parse_mode=ParseMode.MARKDOWN
    )

async def film(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    filmler = [
        "🎬 Interstellar", "🎬 The Dark Knight", "🎬 Inception",
        "🎬 Avengers: Endgame", "🎬 The Godfather", "🎬 Parasite",
        "🎬 Fight Club", "🎬 The Matrix", "🎬 Whiplash",
        "🎬 La La Land"
    ]
    await update.message.reply_text(
        f"*🎬 Film Önerisi*\n\n_{ad(update)} için öneri:_ *{random.choice(filmler)}*\n_İyi seyirler!_ 🍿",
        parse_mode=ParseMode.MARKDOWN
    )

async def dizi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    diziler = [
        "📺 Breaking Bad", "📺 Game of Thrones", "📺 Stranger Things",
        "📺 Dark", "📺 Black Mirror", "📺 Squid Game",
        "📺 Peaky Blinders", "📺 Chernobyl", "📺 The Boys",
        "📺 Money Heist"
    ]
    await update.message.reply_text(
        f"*📺 Dizi Önerisi*\n\n_{ad(update)} için öneri:_ *{random.choice(diziler)}*\n_İyi seyirler!_ 🎭",
        parse_mode=ParseMode.MARKDOWN
    )

async def muzik_oner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    turler = [
        "🎵 Türkçe Pop", "🎸 Rock", "🎤 Hip-Hop",
        "🎻 Klasik Müzik", "🎷 Jazz", "🎹 Lo-fi",
        "🎶 R&B", "🥁 Electronic", "🎸 Metal", "🎵 Arabesk"
    ]
    await update.message.reply_text(
        f"*🎵 Müzik Türü Önerisi*\n\n_{ad(update)} şu an şunu dinlemeli:_ *{random.choice(turler)}*",
        parse_mode=ParseMode.MARKDOWN
    )

async def motivasyon(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    sozler = [
        "_Başarı tesadüf değil, her gün yapılan küçük seçimlerin toplamıdır._",
        "_Düşmekten korkmayın, kalkmamaktan korkun._",
        "_Bugün zor olanı yap, yarın imkânsız kolaylaşsın._",
        "_Kendinize inanın, dünya size inanmasa bile._",
        "_Zorluklar sizi yıkmak için değil, güçlendirmek için gelir._",
        "_Her büyük yolculuk küçük bir adımla başlar._",
    ]
    await update.message.reply_text(
        f"*💪 Motivasyon*\n\n{random.choice(sozler)}",
        parse_mode=ParseMode.MARKDOWN
    )

async def hakaret(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    list_ = [
        f"_{hedef}, sen çaresizliği bile çaresiz bırakırsın._",
        f"_{hedef} ile aynı odada olmak, internetsiz kalmaktan beter._",
        f"_{hedef}'in sosyal becerisi bir tuğladan iyidir, az._",
        f"_Sevgili {hedef}, zeka yarışmasına girseydin sonunculuğun bile sorgulanırdı._",
        f"_{hedef}, sen Google Translate'den daha iyi Türkçe konuşamazsın._",
    ]
    await update.message.reply_text(random.choice(list_), parse_mode=ParseMode.MARKDOWN)

async def deli(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🌀 Delilik Ölçer*\n\n_{hedef}:_ `%{puan}` _deli!_\n"
        + ("_Hastane mi arayalım?_ 🏥" if puan > 85 else
           "_Biraz tuhaf ama normal sayılır._ 🙃" if puan > 50 else
           "_Sıkıcı derecede normal._ 😴"),
        parse_mode=ParseMode.MARKDOWN
    )

async def sinir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*😤 Sinir Ölçer*\n\n_{hedef}:_ `%{puan}` _sinirli!_\n"
        + ("_Uzaklaş ondan!_ 💨" if puan > 85 else
           "_Biraz gergin ama hallolur._ 😬" if puan > 50 else
           "_Gayet sakin, tebrik ederim._ 😇"),
        parse_mode=ParseMode.MARKDOWN
    )

async def tembellik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🛋️ Tembellik Ölçer*\n\n_{hedef}:_ `%{puan}` _tembel!_\n"
        + ("_Kanepe onun için yapılmış._ 😂" if puan > 85 else
           "_Orta derecede tembel._ 😴" if puan > 50 else
           "_Çalışkanlık abidesi!_ 💪"),
        parse_mode=ParseMode.MARKDOWN
    )

async def zeka(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🧩 Zeka Skoru*\n\n_{hedef}:_ `%{puan}` _zeki!_\n"
        + ("_Einstein rakip istiyor seni._ 🧠" if puan > 85 else
           "_Ortalama zeka, idare eder._ 🙂" if puan > 50 else
           "_Biraz daha kitap oku._ 📚"),
        parse_mode=ParseMode.MARKDOWN
    )

async def spor(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*🏋️ Spor Skoru*\n\n_{hedef}:_ `%{puan}` _sporcu!_\n"
        + ("_Olimpiyatlara hazırsın!_ 🥇" if puan > 85 else
           "_Haftada 2-3 gün yeter._ 💪" if puan > 50 else
           "_Uzaktan kumandayı kaldırmak spor sayılır mı?_ 😅"),
        parse_mode=ParseMode.MARKDOWN
    )

async def lider(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*👑 Liderlik Skoru*\n\n_{hedef}:_ `%{puan}` _lider!_\n"
        + ("_Kalabalıklar seni takip eder!_ 🌟" if puan > 85 else
           "_Fena değil, biraz daha çalış._ 📋" if puan > 50 else
           "_Önce takipçi olmayı öğren._ 😅"),
        parse_mode=ParseMode.MARKDOWN
    )

async def romantik(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*💝 Romantiklik Ölçer*\n\n_{hedef}:_ `%{puan}` _romantik!_\n"
        + ("_Romeo/Juliet senin yanında sönük kalır!_ 🌹" if puan > 85 else
           "_Biraz daha çaba göster._ 💕" if puan > 50 else
           "_Taş gibi bir kalp var sende._ 😂"),
        parse_mode=ParseMode.MARKDOWN
    )

async def superhero(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    kahramanlar = [
        ("🦇 Batman",   "Karanlıkta parlar."),
        ("🕷️ Spider-Man","Sorumluluğu sever."),
        ("⚡ Thor",     "Güçlü ama bazen aptal."),
        ("🛡️ Captain America","Dürüst ve kararlı."),
        ("🤖 Iron Man", "Zeki ve kibirli."),
        ("💚 Hulk",     "Sakin ama uyarma..."),
        ("🌟 Wonder Woman","Güçlü ve adaletli."),
        ("⚡ The Flash", "Her şeyi geç bırakır ama hızlı koşar."),
    ]
    k, aciklama = random.choice(kahramanlar)
    await update.message.reply_text(
        f"*🦸 Süper Kahraman Eşleşmen*\n\n_{ad(update)}: {k}_\n_{aciklama}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def karakter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    karakterler = [
        "👨‍🦳 Walter White (Breaking Bad)",
        "🩸 Jon Snow (Game of Thrones)",
        "🌀 El (Stranger Things)",
        "🕵️ Sherlock Holmes",
        "🚢 Jack Dawson (Titanic)",
        "🦸 Tony Stark (Iron Man)",
        "🎭 The Joker",
        "🐉 Daenerys Targaryen",
    ]
    await update.message.reply_text(
        f"*🎭 Dizi/Film Karakterin*\n\n_{ad(update)}: {random.choice(karakterler)}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def kotu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*😈 Kötülük Ölçer*\n\n_{hedef}:_ `%{puan}` _kötü adam!_\n"
        + ("_Thanos bile çekinir._ 💀" if puan > 85 else
           "_Biraz kötü ama tolere edilir._ 😐" if puan > 50 else
           "_Melek kadar iyisin._ 😇"),
        parse_mode=ParseMode.MARKDOWN
    )

async def uyku(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*😴 Uyku Skoru*\n\n_{hedef}:_ `%{puan}` _uyuyor!_\n"
        + ("_Kış uykusundaki ayıya rakip._ 🐻" if puan > 85 else
           "_Normal uyku düzeni._ 😴" if puan > 50 else
           "_Uyumaktan korkan biri bu._ ☕"),
        parse_mode=ParseMode.MARKDOWN
    )

async def su(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    await update.message.reply_text(
        f"*💧 Su İçme Hatırlatıcısı*\n\n_{ad(update)}, şu an bir bardak su iç!_\n_Günde 8 bardak su içmeyi unutma._ 🥤",
        parse_mode=ParseMode.MARKDOWN
    )

async def kar_komutu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    puan = yuzde()
    await update.message.reply_text(
        f"*❄️ Kar Tahmini*\n\n_{ad(update)}'ın bulunduğu yere kar yağma ihtimali:_ `%{puan}`\n"
        + ("_Kazma küreği hazırla!_ ⛄" if puan > 80 else
           "_Belki yağar belki yağmaz._ 🌥️" if puan > 40 else
           "_Rüyanda bile göremezsin._ ☀️"),
        parse_mode=ParseMode.MARKDOWN
    )

async def compliment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    compliments = [
        f"_You're amazing, {hedef}!_ ✨",
        f"_{hedef}, you make this world a better place!_ 🌍",
        f"_Keep shining, {hedef}! 🌟 You're unstoppable!_",
    ]
    await update.message.reply_text(random.choice(compliments), parse_mode=ParseMode.MARKDOWN)

async def sayi_tahmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    gizli = random.randint(1, 10)
    context.chat_data["sayi_tahmin"] = gizli
    await update.message.reply_text(
        f"*🔢 Sayı Tahmin Oyunu*\n\n_1 ile 10 arasında bir sayı tuttum!_\n_/tahmin (sayı) ile tahmin et!_",
        parse_mode=ParseMode.MARKDOWN
    )

async def tahmin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    gizli = context.chat_data.get("sayi_tahmin")
    if gizli is None:
        await update.message.reply_text("_❌ Önce /sayi_tahmin ile oyunu başlat!_", parse_mode=ParseMode.MARKDOWN)
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("_❌ Kullanım: `/tahmin 5`_", parse_mode=ParseMode.MARKDOWN)
        return
    tahmin_val = int(context.args[0])
    if tahmin_val == gizli:
        context.chat_data.pop("sayi_tahmin")
        await update.message.reply_text(f"*🎉 Doğru!* _Sayı {gizli}'di! Tebrikler {ad(update)}!_", parse_mode=ParseMode.MARKDOWN)
    elif tahmin_val < gizli:
        await update.message.reply_text("_📈 Daha büyük bir sayı dene!_", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("_📉 Daha küçük bir sayı dene!_", parse_mode=ParseMode.MARKDOWN)

async def kelime_oyunu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    kelimeler = ["Elma", "Araba", "Bilgisayar", "Kalem", "Masa", "Telefon", "Pencere", "Kapı", "Kitap", "Çanta"]
    kelime = random.choice(kelimeler)
    karisik = ''.join(random.sample(kelime, len(kelime)))
    context.chat_data["kelime_oyunu"] = kelime.lower()
    await update.message.reply_text(
        f"*🔤 Kelime Oyunu*\n\n_Karışık harf:_ `{karisik}`\n_/coz (kelime) ile çöz!_",
        parse_mode=ParseMode.MARKDOWN
    )

async def coz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await gruba_ekle_uyari(update, context): return
    dogru = context.chat_data.get("kelime_oyunu")
    if not dogru:
        await update.message.reply_text("_❌ Önce /kelime_oyunu ile oyunu başlat!_", parse_mode=ParseMode.MARKDOWN)
        return
    if not context.args:
        await update.message.reply_text("_❌ Kullanım: `/coz elma`_", parse_mode=ParseMode.MARKDOWN)
        return
    cevap = " ".join(context.args).strip().lower()
    if cevap == dogru:
        context.chat_data.pop("kelime_oyunu")
        await update.message.reply_text(f"*🎉 Doğru!* _Kelime _{dogru}_ idi! Tebrikler {ad(update)}!_", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(f"_❌ Yanlış! Tekrar dene._ 🤔", parse_mode=ParseMode.MARKDOWN)

# ── Ek komutlar (150+ için toplu ──────────────────────────────────

async def _basit_yuzde(update, context, baslik, alt, ust):
    if await gruba_ekle_uyari(update, context): return
    hedef = reply_ad(update) or ad(update)
    puan = yuzde()
    await update.message.reply_text(
        f"*{baslik}*\n\n_{hedef}:_ `%{puan}`\n_{alt if puan < 50 else ust}_",
        parse_mode=ParseMode.MARKDOWN
    )

async def cesaret(u, c):   await _basit_yuzde(u, c, "😤 Cesaret Ölçer", "Biraz korkak.", "Kahraman doğmuş!")
async def sabir(u, c):     await _basit_yuzde(u, c, "🧘 Sabır Ölçer", "Patlak gibi sinirleniyorsun.", "Buda gibi sakinsin.")
async def mutluluk(u, c):  await _basit_yuzde(u, c, "😄 Mutluluk Ölçer", "Biraz neşelenmeli.", "Gerçek bir mutluluk makinesi!")
async def uzsunluk(u, c):  await _basit_yuzde(u, c, "😢 Üzüntü Ölçer", "Gayet neşelisin.", "Drama kraliyet ailesine başvur.")
async def kıskanclık(u, c):await _basit_yuzde(u, c, "😒 Kıskançlık Ölçer", "Sağlıklı bir kişilik.", "Biraz nefes al.")
async def yaratıcılık(u, c):await _basit_yuzde(u, c,"🎨 Yaratıcılık Skoru", "Biraz sıkıcı.", "Leonardo da Vinci'ye selam!")
async def gurur(u, c):     await _basit_yuzde(u, c, "🦚 Gurur Ölçer", "Alçakgönüllü.", "Biraz fazla kibirlenme.")
async def cimrilik(u, c):  await _basit_yuzde(u, c, "💰 Cimrilik Ölçer", "Eli açık biri.", "Para senden sorulur.")
async def yalanci(u, c):   await _basit_yuzde(u, c, "🤥 Yalancılık Ölçer", "Dürüst biri.", "Pinokyo bile utanır.")
async def akilli(u, c):    await _basit_yuzde(u, c, "🧠 Akıllılık Ölçer", "Biraz daha okusana.", "Hawking'e rakip.")
async def sahtekar(u, c):  await _basit_yuzde(u, c, "🎭 Sahtekârlık Ölçer", "Gerçek biri.", "Oyuncu olabilirdin.")
async def komiklik(u, c):  await _basit_yuzde(u, c, "😂 Komiklik Ölçer", "Pek komik değil.", "Fıkra kitabı yaz artık.")
async def uyanıklık(u, c): await _basit_yuzde(u, c, "🦊 Uyanıklık Ölçer", "Masum biri.", "Kurnaz tilki sen.")
async def askerlik(u, c):  await _basit_yuzde(u, c, "🪖 Askerlik Skoru", "Sakin biri.", "General doğmuş.")
async def dedektif(u, c):  await _basit_yuzde(u, c, "🕵️ Dedektif Skoru", "Sırları atlarsın.", "Sherlock seni takip ediyor.")
async def mucit(u, c):     await _basit_yuzde(u, c, "⚙️ Mucit Skoru", "Kullan hazır.", "Edison'a rakip.")
async def hacker(u, c):    await _basit_yuzde(u, c, "💻 Hacker Skoru", "Güvendesin.", "Matrix seni bekliyor.")
async def sporcu(u, c):    await _basit_yuzde(u, c, "⚽ Sporcu Skoru", "Kanepe sporu yapıyorsun.", "Olimpiyat altını yakın.")
async def muzisyen(u, c):  await _basit_yuzde(u, c, "🎸 Müzisyen Skoru", "Duş şarkısı bile bozar.", "Grammy kapıda.")
async def ressam(u, c):    await _basit_yuzde(u, c, "🖌️ Ressam Skoru", "Çizgi çizmekte zorlanırsın.", "Picasso kıskanır.")
async def yazar(u, c):     await _basit_yuzde(u, c, "📝 Yazar Skoru", "Okumak bile zor.", "Nobel Edebiyat ödülü yakın.")
async def seref(u, c):     await _basit_yuzde(u, c, "🏅 Şeref Skoru", "Şüpheli.", "Onurlu biri.")
async def ninja(u, c):     await _basit_yuzde(u, c, "🥷 Ninja Skoru", "Gürültülü koşuyorsun.", "Sessiz ama ölümcül.")
async def korsanlık(u, c): await _basit_yuzde(u, c, "🏴‍☠️ Korsan Skoru", "Denizden korkmuyorsun.", "Karayip korsanı doğmuş.")
async def astronot(u, c):  await _basit_yuzde(u, c, "🚀 Astronot Skoru", "Yerde kal.", "Ay'a hazır.")
async def vampir(u, c):    await _basit_yuzde(u, c, "🧛 Vampir Skoru", "Güneşi seviyorsun.", "Karanlığa hoşgeldin.")
async def zombi(u, c):     await _basit_yuzde(u, c, "🧟 Zombi Skoru", "Hayatta ve iyi.", "Beyin arıyorsun çünkü sende yok.")
async def kahraman(u, c):  await _basit_yuzde(u, c, "🦸 Kahraman Skoru", "Sıradan biri.", "Dünyayı kurtaracak.")
async def kötü(u, c):      await _basit_yuzde(u, c, "🦹 Kötü Adam Skoru", "İyi biri.", "Thanos'un asistanı.")
async def gururlu(u, c):   await _basit_yuzde(u, c, "😤 Gururlu Skoru", "Alçakgönüllü.", "Kibirden düşersin.")
async def tembel2(u, c):   await _basit_yuzde(u, c, "🛌 Uyuşukluk Skoru", "Aktif biri.", "Kanepe seni arıyor.")
async def hızlı(u, c):     await _basit_yuzde(u, c, "⚡ Hız Skoru", "Yavaş ama emin.", "Flash'a meydan okuyorsun.")
async def güçlü(u, c):     await _basit_yuzde(u, c, "💪 Güç Skoru", "Biraz antrenman şart.", "Hulk çekinir.")
async def esrarengiz(u, c):await _basit_yuzde(u, c, "🌙 Gizem Skoru", "Açık kitap gibisin.", "Kim bu insan?")
async def mizah(u, c):     await _basit_yuzde(u, c, "😆 Mizah Skoru", "Stand-up'a gitme.", "Güldürmek doğuştan var.")
async def hosgorulu(u, c): await _basit_yuzde(u, c, "🤗 Hoşgörü Skoru", "Biraz katı.", "Buddha'nın öğrencisi.")
async def kısmetli(u, c):  await _basit_yuzde(u, c, "🌟 Kısmet Skoru", "Kısmetin kapalı.", "Her yol sana açık.")
async def guvensiz(u, c):  await _basit_yuzde(u, c, "🔒 Güven Skoru", "Şüpheci biri.", "Sana her şeyi söylerim.")
async def masum(u, c):     await _basit_yuzde(u, c, "😇 Masumiyet Skoru", "Çok şey yaşamış.", "Melek kadar masum.")

# ════════════════════════════════════════════════════════════════════
#  TÜM OYUN HANDLER'LARINI KAYDET
# ════════════════════════════════════════════════════════════════════

def register_game_handlers(app):
    oyunlar = [
        ("zar",            zar),
        ("yazi_tura",      yazi_tura),
        ("iq",             iq),
        ("ask",            ask),
        ("evlen",          evlen),
        ("arkadas",        arkadas),
        ("sans",           sans),
        ("patron",         patron),
        ("zengin",         zengin),
        ("yakis",          yakis),
        ("guzel",          guzel),
        ("kac_yasinda",    kac_yasinda),
        ("boy",            boy),
        ("kilo",           kilo),
        ("8top",           top8),
        ("burc",           burç),
        ("falomi",         falomi),
        ("dua",            dua),
        ("siir",           siir),
        ("fikra",          fikra),
        ("caps",           caps),
        ("kufur",          kufur),
        ("ovgu",           ovgu),
        ("kader",          kader),
        ("renk",           renk),
        ("hayvan",         hayvan),
        ("meslek",         meslek),
        ("sehir",          sehir),
        ("yemek",          yemek),
        ("film",           film),
        ("dizi",           dizi),
        ("muzik_oner",     muzik_oner),
        ("motivasyon",     motivasyon),
        ("hakaret",        hakaret),
        ("deli",           deli),
        ("sinir",          sinir),
        ("tembellik",      tembellik),
        ("zeka",           zeka),
        ("spor",           spor),
        ("lider",          lider),
        ("romantik",       romantik),
        ("superhero",      superhero),
        ("karakter",       karakter),
        ("kotu",           kotu),
        ("uyku",           uyku),
        ("su",             su),
        ("kar",            kar_komutu),
        ("compliment",     compliment),
        ("sayi_tahmin",    sayi_tahmin),
        ("tahmin",         tahmin),
        ("kelime_oyunu",   kelime_oyunu),
        ("coz",            coz),
        # Ek 50+ komut
        ("cesaret",        cesaret),
        ("sabir",          sabir),
        ("mutluluk",       mutluluk),
        ("uzuntu",         uzsunluk),
        ("kiskanclik",     kıskanclık),
        ("yaraticilik",    yaratıcılık),
        ("gurur",          gurur),
        ("cimrilik",       cimrilik),
        ("yalanci",        yalanci),
        ("akilli",         akilli),
        ("sahtekar",       sahtekar),
        ("komiklik",       komiklik),
        ("uyaniklik",      uyanıklık),
        ("askerlik",       askerlik),
        ("dedektif",       dedektif),
        ("mucit",          mucit),
        ("hacker",         hacker),
        ("sporcu2",        sporcu),
        ("muzisyen",       muzisyen),
        ("ressam",         ressam),
        ("yazar2",         yazar),
        ("seref",          seref),
        ("ninja",          ninja),
        ("korsan",         korsanlık),
        ("astronot",       astronot),
        ("vampir",         vampir),
        ("zombi",          zombi),
        ("kahraman",       kahraman),
        ("kotubiri",       kötü),
        ("gururlu",        gururlu),
        ("uyusuk",         tembel2),
        ("hizli",          hızlı),
        ("guclu",          güçlü),
        ("esrarengiz",     esrarengiz),
        ("mizah",          mizah),
        ("hosgorulu",      hosgorulu),
        ("kismetli",       kısmetli),
        ("guvensiz",       guvensiz),
        ("masum",          masum),
    ]

    for komut, func in oyunlar:
        app.add_handler(CommandHandler(komut, func))
