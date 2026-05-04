"""
Telegram Mesaj Takip Botu
--------------------------
Belirli bir Telegram grubunda, belirlenen bir botun (örn. @randymbot) attığı
mesajları yakalar ve Pushbullet üzerinden telefonunuza anında bildirim gönderir.

Kullanım:
    1. `.env.example` dosyasını `.env` olarak kopyalayın.
    2. İçindeki tüm değerleri kendi bilgilerinizle doldurun.
    3. `pip install -r requirements.txt` komutunu çalıştırın.
    4. `python tg_mesajtakip.py` ile başlatın.
"""

import asyncio
import os
import time

from dotenv import load_dotenv
from pushbullet import Pushbullet
from telethon import TelegramClient, events

# .env dosyasındaki değişkenleri ortama yükle
load_dotenv()

# --- AYARLAR (.env dosyasından okunur) ---
# Telegram API kimlik bilgilerinizi https://my.telegram.org/apps adresinden alın
API_ID = int(os.getenv("API_ID", "0"))
API_HASH = os.getenv("API_HASH", "")

# Pushbullet erişim anahtarınızı https://www.pushbullet.com/#settings/account adresinden alın
PB_TOKEN = os.getenv("PB_TOKEN", "")

# Takip edilecek grup ID'si (kanal/supergroup için "-100" ile başlar)
HEDEF_GRUP_ID = int(os.getenv("HEDEF_GRUP_ID", "0"))

# Sadece bu kullanıcı adına sahip botun mesajlarını yakalar (başında @ olmadan)
TAKIP_EDILEN_BOT = os.getenv("TAKIP_EDILEN_BOT", "")

# Telethon oturum dosyasının adı (.session uzantısıyla diske yazılır)
OTURUM_ADI = os.getenv("OTURUM_ADI", "tg_oturum")

# Aynı bildirimden art arda gelmemesi için iki bildirim arası minimum saniye
BILDIRIM_BEKLEME_SN = int(os.getenv("BILDIRIM_BEKLEME_SN", "60"))

# Zorunlu ayarların eksik olup olmadığını kontrol et
if not all([API_ID, API_HASH, PB_TOKEN, HEDEF_GRUP_ID, TAKIP_EDILEN_BOT]):
    raise SystemExit(
        "Eksik yapılandırma! Lütfen .env dosyasını .env.example'a göre doldurun."
    )

# Pushbullet ve Telegram istemcilerini başlat
pb = Pushbullet(PB_TOKEN)
client = TelegramClient(OTURUM_ADI, API_ID, API_HASH)

# Son bildirim zamanını tutan global değişken (hız sınırı için kullanılır)
son_bildirim_zamani = 0


async def main():
    """Botu başlatır ve hedef grubu dinlemeye geçer."""
    global son_bildirim_zamani
    print(f"🚀 @{TAKIP_EDILEN_BOT} botunun mesajları takip ediliyor...")

    # Telegram'a bağlan (ilk çalıştırmada telefon doğrulaması ister)
    await client.start()

    # Sadece HEDEF_GRUP_ID'deki yeni mesajları dinleyen olay işleyicisi
    @client.on(events.NewMessage(chats=HEDEF_GRUP_ID))
    async def handler(event):
        global son_bildirim_zamani

        # Mesajı atan kullanıcı/bot bilgisini al
        sender = await event.get_sender()
        sender_username = getattr(sender, "username", "") or ""

        # Mesajı atan, takip etmek istediğimiz bot değilse hiçbir şey yapma
        if sender_username != TAKIP_EDILEN_BOT:
            return

        # Hız sınırı: belirlenen süre içinde tekrar bildirim göndermeyi engelle
        su_an = time.time()
        if su_an - son_bildirim_zamani < BILDIRIM_BEKLEME_SN:
            return

        # Mesajın doğrudan linkini oluştur (-100 öneki kaldırılır)
        grup_id_temiz = str(HEDEF_GRUP_ID).replace("-100", "")
        msg_link = f"https://t.me/c/{grup_id_temiz}/{event.id}"

        bildirim = (
            f"🚨 BOT YENİ MESAJ ATTI!\n\n"
            f"İçerik: {event.raw_text}\n\n"
            f"👉 Hemen Git: {msg_link}"
        )

        # Pushbullet üzerinden bildirimi gönder
        try:
            pb.push_note(f"@{TAKIP_EDILEN_BOT} Bildirimi", bildirim)
            son_bildirim_zamani = su_an
            print(f"✅ @{TAKIP_EDILEN_BOT} mesajı yakalandı ve bildirim gönderildi!")
        except Exception as e:
            print(f"⚠️ Bildirim gönderilirken hata oluştu: {e}")

    # İstemci bağlantısı kopana kadar çalışmaya devam et
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
