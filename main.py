import logging
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ChatMemberHandler, filters
)
from config import BOT_TOKEN
from handlers import (
    start, id_command, cevir_command, hava_command,
    iftar_command, sahur_command, imsakiye_command, anlikmac_command,
    music_command, sanatci_command, admin_panel_command,
    callback_handler, chat_member_handler,
    kisa_cevap_handler, url_handler, adminver_command, adminal_command, plakatak_command, temizle_command, yeni_uye_handler, suplig_command, bundesliga_command, laliga_command, seriea_command, ligue1_command, sampiyonlar_command, europalig_command, konferans_command, supligdetay_command, bundesligadetay_command, laligadetay_command, seried_command, ligue1detay_command, sampiyonlardetay_command, europaligdetay_command, konferansdetay_command, mute_command, unmute_command, kick_command, ban_command, unban_command, warn_command
)
from games import register_game_handlers

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # ── Temel komutlar ──────────────────────────────────────────────
    app.add_handler(CommandHandler("start",    start))
    app.add_handler(CommandHandler("id",       id_command))
    app.add_handler(CommandHandler("cevir",    cevir_command))
    app.add_handler(CommandHandler("hava",     hava_command))
    app.add_handler(CommandHandler("iftar",    iftar_command))
    app.add_handler(CommandHandler("imsakiye", imsakiye_command))
    app.add_handler(CommandHandler("sahur",    sahur_command))
    app.add_handler(CommandHandler("anlikmac", anlikmac_command))
    app.add_handler(CommandHandler("muzik",    music_command))
    app.add_handler(CommandHandler("sanatci",  sanatci_command))
    app.add_handler(CommandHandler("imsakiye", imsakiye_command))
    app.add_handler(CommandHandler("mute", mute_command))
    app.add_handler(CommandHandler("unmute", unmute_command))
    app.add_handler(CommandHandler("kick", kick_command))
    app.add_handler(CommandHandler("ban", ban_command))
    app.add_handler(CommandHandler("unban", unban_command))
    app.add_handler(CommandHandler("warn", warn_command))
    app.add_handler(CommandHandler("mute", mute_command))
    app.add_handler(CommandHandler("unmute", unmute_command))
    app.add_handler(CommandHandler("kick", kick_command))
    app.add_handler(CommandHandler("ban", ban_command))
    app.add_handler(CommandHandler("unban", unban_command))
    app.add_handler(CommandHandler("warn", warn_command))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, yeni_uye_handler))
    app.add_handler(CommandHandler("suplig", suplig_command))
    app.add_handler(CommandHandler("bundesliga", bundesliga_command))
    app.add_handler(CommandHandler("laliga", laliga_command))
    app.add_handler(CommandHandler("seriea", seriea_command))
    app.add_handler(CommandHandler("ligue1", ligue1_command))
    app.add_handler(CommandHandler("sampiyonlar", sampiyonlar_command))
    app.add_handler(CommandHandler("europalig", europalig_command))
    app.add_handler(CommandHandler("konferans", konferans_command))
    app.add_handler(CommandHandler("supligdetay", supligdetay_command))
    app.add_handler(CommandHandler("bundesligadetay", bundesligadetay_command))
    app.add_handler(CommandHandler("laligadetay", laligadetay_command))
    app.add_handler(CommandHandler("serieadetay", seried_command))
    app.add_handler(CommandHandler("ligue1detay", ligue1detay_command))
    app.add_handler(CommandHandler("sampiyonlardetay", sampiyonlardetay_command))
    app.add_handler(CommandHandler("europaligdetay", europaligdetay_command))
    app.add_handler(CommandHandler("konferansdetay", konferansdetay_command))
    app.add_handler(CommandHandler("adminver", adminver_command))
    app.add_handler(CommandHandler("adminal", adminal_command))
    app.add_handler(CommandHandler("plaka", plakatak_command))
    app.add_handler(CommandHandler("temizle", temizle_command))
    app.add_handler(CommandHandler("admin",    admin_panel_command))

    # ── Oyun komutları (games.py'den) ───────────────────────────────
    register_game_handlers(app)

    # ── Callback (inline butonlar & geri tuşları) ───────────────────
    app.add_handler(CallbackQueryHandler(callback_handler))

    # ── Ban / Mute olayları ─────────────────────────────────────────
    app.add_handler(ChatMemberHandler(chat_member_handler, ChatMemberHandler.CHAT_MEMBER))

    # ── Otomatik URL tanıma (TikTok / Instagram / Pinterest) ────────
    app.add_handler(MessageHandler(
        filters.TEXT & filters.Regex(
            r'(tiktok\.com|vm\.tiktok\.com|instagram\.com|instagr\.am|pinterest\.com|pin\.it)'
        ),
        url_handler
    ))

    # ── Kısa cevap algılama (gruplarda) ────────────────────────────
    kisa = (
        r'(?i)^(evet|hayır|yok|var|bilmem|bilmiyorum|tamam'
        r'|olmaz|oldu|olur|olamaz|sen|ben|biz|senin|benim'
        r'|anlamadım|anladım)[\s!?.]*$'
    )
    app.add_handler(MessageHandler(
        filters.TEXT & filters.Regex(kisa) & filters.ChatType.GROUPS,
        kisa_cevap_handler
    ))

    print("✅ Bot başlatıldı!")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
