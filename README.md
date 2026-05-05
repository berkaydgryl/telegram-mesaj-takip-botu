# Telegram Mesaj Takip Botu

Belirli bir Telegram grubunda, belirlediğiniz bir botun (örneğin `@randymbot`) attığı mesajları **gerçek zamanlı** olarak yakalar ve **Pushbullet** üzerinden telefonunuza anında bildirim gönderir.

İlgilendiğiniz bir kişinin mesajlarını kaçırmamak için birebirdir: drop alarmı, fırsat bildirimleri, oyun botu duyuruları vb.

---

## Özellikler

- 🎯 Sadece belirlediğiniz **tek bir kişinin** mesajlarını dinler, diğer mesajları yok sayar.
- 📲 **Pushbullet** ile telefonunuza anında push bildirim gönderir.
- 🔗 Bildirime mesajın **doğrudan linkini** ekler — tek tıkla mesaja gidersiniz.
- 🛡️ Yapılandırılabilir **hız sınırı** sayesinde bildirim spam'i olmaz.
- 🔐 Tüm hassas veriler `.env` dosyasında saklanır, kod içine gömülmez.

---

## Gereksinimler

- Python 3.9 veya üzeri
- Aktif bir Telegram hesabı
- [Pushbullet](https://www.pushbullet.com/) hesabı (ücretsiz) ve telefonda yüklü uygulama

---

## Kurulum

### 1. Projeyi klonlayın

```bash
git clone https://github.com/<kullanici-adi>/telegram-mesaj-takip-botu.git
cd telegram-mesaj-takip-botu
```

### 2. Bağımlılıkları yükleyin

```bash
pip install -r requirements.txt
```

> İsteğe bağlı: Sanal ortam kullanmak için önce `python -m venv .venv` çalıştırın ve aktif edin.

### 3. Yapılandırma dosyasını oluşturun

`.env.example` dosyasını `.env` olarak kopyalayın:

```bash
# Linux / macOS
cp .env.example .env

# Windows (PowerShell)
Copy-Item .env.example .env
```

Ardından `.env` dosyasını açıp içindeki değerleri kendi bilgilerinizle doldurun.

---

## Yapılandırma Bilgileri Nereden Alınır?

### `API_ID` ve `API_HASH` (Telegram)

1. [https://my.telegram.org/apps](https://my.telegram.org/apps) adresine gidin.
2. Telegram hesabınızla giriş yapın.
3. "Create new application" diyerek bir uygulama oluşturun.
4. Size verilen `App api_id` ve `App api_hash` değerlerini `.env` dosyasına yazın.

### `PB_TOKEN` (Pushbullet)

1. [https://www.pushbullet.com/#settings/account](https://www.pushbullet.com/#settings/account) adresine gidin.
2. "Access Tokens" bölümünden **Create Access Token** butonuna tıklayın.
3. Çıkan `o.xxxxxxxx...` formatındaki tokenı `.env` dosyasına yapıştırın.

### `HEDEF_GRUP_ID` (Telegram Grup ID)

Supergroup/kanal ID'leri `-100` ön ekiyle başlar (örn. `-1001234567890`). ID'yi şu şekilde öğrenebilirsiniz:

- Telegram'da `@userinfobot` ile konuşun ve hedef gruba/kanala bir mesaj iletin (forward).
- Veya Telegram Desktop'ta grup linkine sağ tıklayıp "Copy Link" seçin: `t.me/c/1234567890/1` ise ID'niz `-1001234567890` olur.

### `TAKIP_EDILEN_KISI`

Takip etmek istediğiniz kiişinin kullanıcı adı, **başında `@` olmadan**. Örneğin `@katıl` için `katıl` yazın.

---

## Çalıştırma

```bash
python tg_mesajtakip.py
```

İlk çalıştırmada Telethon, telefon numaranızı ve Telegram'dan gelen doğrulama kodunu isteyecektir. Bu işlem yalnızca **bir kez** yapılır; sonrasında oluşturulan `.session` dosyası sayesinde tekrar giriş yapmanız gerekmez.

Başarılı çalıştığında konsolda şu mesajı görürsünüz:

```
🚀 @ornekbot botunun mesajları takip ediliyor...
```

Hedef kişi bir mesaj attığında telefonunuza Pushbullet bildirimi düşer ve konsolda şu satır belirir:

```
✅ @ornekbot mesajı yakalandı ve bildirim gönderildi!
```

---

## Nasıl Çalışır?

1. **Telethon**, Telegram istemci API'sine bağlanır ve hedef grubu dinler.
2. Her yeni mesajda gönderenin kullanıcı adı, takip edilen bot ile karşılaştırılır.
3. Eşleşme varsa mesajın linki oluşturulur ve **Pushbullet API**'si üzerinden bir push bildirimi gönderilir.
4. Spam'i önlemek için ardışık iki bildirim arasında en az `BILDIRIM_BEKLEME_SN` saniye olur (varsayılan 60 sn).

---

## Sıkça Sorulan Sorular

**S: `.session` dosyası nedir, paylaşmalı mıyım?**
H: Hayır! `.session` dosyası Telegram hesabınıza giriş yapmış oturumu içerir. **Asla** paylaşmayın veya repoya pushlamayın. `.gitignore` zaten engelliyor.

**S: Bot çalışmaya devam etsin diye sürekli bilgisayarın açık olması gerekiyor mu?**
H: Evet. Sürekli çalışması için bir VPS veya Raspberry Pi üzerinde `nohup` / `systemd` / `pm2` gibi araçlarla arka planda başlatabilirsiniz.

**S: Aynı anda birden fazla botu takip edebilir miyim?**
H: Şu anki sürüm tek bir botu destekliyor. Birden fazla bot için kodu kolayca uyarlayabilirsiniz (TAKIP_EDILEN_BOT'u listeye dönüştürmek yeterli).

**S: Pushbullet yerine başka bir bildirim servisi kullanabilir miyim?**
H: Evet. `pb.push_note(...)` çağrısını dilediğiniz servisle (Telegram bot, Discord webhook, ntfy, vb.) değiştirebilirsiniz.

---

## Güvenlik Uyarıları

- `.env` dosyasını **asla** repoya pushlamayın.
- API kimlik bilgilerinizi ve Pushbullet tokenınızı kimseyle paylaşmayın — bu bilgiler hesabınıza tam erişim verir.
- Eğer kazara hassas veri pushladıysanız tokenları **derhal** Telegram ve Pushbullet panelinden iptal edip yenileyin.

---

## Lisans

MIT Lisansı altında dağıtılmıştır. Dilediğiniz gibi kullanabilir, değiştirebilir ve dağıtabilirsiniz.

---

## Katkı

Pull request'ler ve issue'lar memnuniyetle karşılanır. Büyük değişiklikler için lütfen önce bir issue açıp tartışalım.
