# 🍳 PazandaAI - To'liq O'rnatish va Ishga Tushirish Qo'llanmasi

## 📦 Barcha Fayllar

```
pazanda_bot/
├── pazanda_bot.py          # Asosiy bot fayli
├── admin_tools.py          # Admin funksiyalari
├── web_admin.py            # Web admin panel
├── requirements.txt        # Python kutubxonalar
├── README.md              # Qo'llanma
├── templates/             # Web sahifalar
│   ├── dashboard.html
│   ├── login.html
│   ├── recipes.html
│   └── ...
└── pazanda.db            # Database (avtomatik yaratiladi)
```

## 🚀 Bosqichma-bosqich O'rnatish

### 1-qadam: Python o'rnatish

```bash
# Python 3.8+ versiyasini tekshiring
python --version

# Agar yo'q bo'lsa, o'rnating:
# Ubuntu/Debian:
sudo apt update
sudo apt install python3 python3-pip

# Windows: python.org dan yuklab oling
```

### 2-qadam: Virtual environment yaratish (tavsiya)

```bash
# Virtual environment yaratish
python -m venv venv

# Aktivlashtirish
# Linux/Mac:
source venv/bin/activate

# Windows:
venv\Scripts\activate
```

### 3-qadam: Kutubxonalarni o'rnatish

```bash
pip install python-telegram-bot==21.0
pip install flask
```

### 4-qadam: Telegram Bot yaratish

1. Telegramda [@BotFather](https://t.me/BotFather) ga o'ting
2. `/newbot` yuboring
3. Bot nomi: `PazandaAI` (yoki o'zingiznikini)
4. Bot username: `YourPazandaBot` (unikal bo'lishi kerak)
5. Token olasiz, masalan: `7891234567:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw`

### 5-qadam: Bot tokenini sozlash

`pazanda_bot.py` faylini oching va quyidagi qatorni toping:

```python
TOKEN = "YOUR_BOT_TOKEN_HERE"
```

O'z tokeningizni kiriting:

```python
TOKEN = "7891234567:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw"
```

### 6-qadam: Admin ID olish

1. Telegramda [@userinfobot](https://t.me/userinfobot) ga o'ting
2. `/start` yuboring
3. Sizning ID ingiz ko'rsatiladi (masalan: 123456789)

### 7-qadam: Admin ID ni sozlash

`pazanda_bot.py` va `web_admin.py` fayllarida:

```python
ADMIN_IDS = [123456789]  # O'z ID ingizni kiriting
```

Web admin parolini ham o'zgartiring (`web_admin.py`):

```python
if password == 'pazanda2024':  # O'zgartiring!
```

### 8-qadam: Botni ishga tushirish

```bash
python pazanda_bot.py
```

Konsolda ko'rasiz:
```
🤖 PazandaAI bot ishga tushdi!
```

### 9-qadam: Web Admin panelni ishga tushirish (ixtiyoriy)

Yangi terminal oching va:

```bash
python web_admin.py
```

Keyin brauzerda: `http://localhost:5000`

Login:
- Admin ID: 123456789 (sizniki)
- Parol: pazanda2024 (o'zgartirilgan bo'lsa)

## ✅ Tekshirish

1. Telegramda botingizni toping
2. `/start` yuboring
3. Menyu ko'rinishi kerak
4. "🍳 Retseplar" tugmasini bosing
5. Retseplarni ko'ring

## 🎨 Botni Moslashtirish

### Retsep qo'shish

`pazanda_bot.py` faylida `add_initial_recipes()` funksiyasiga yangi retsep qo'shing:

```python
("Yangi Taom", "Kategoriya", 
 "Mahsulotlar ro'yxati",
 "Tayyorlash ko'rsatmasi",
 60, "O'rta", 4, "image_url", "video_url", 500, 
 "Maslahat"),
```

Keyin databaseni qayta yarating:

```bash
rm pazanda.db
python pazanda_bot.py
```

### Kategoriya qo'shish

`show_categories()` funksiyasida:

```python
[InlineKeyboardButton("🥘 Yangi Kategoriya", callback_data="cat_Yangi Kategoriya")],
```

### Mahsulot narxi qo'shish

`add_product_prices()` funksiyasida:

```python
("Mahsulot", "Kategoriya", 15000, "kg", "Do'kon", datetime.now()),
```

## 🌐 Serverga Joylashtirish

### Option 1: Heroku (bepul)

1. Heroku hisobi oching
2. Heroku CLI o'rnating
3. Loyihani yuklang:

```bash
heroku login
heroku create pazanda-bot
git init
git add .
git commit -m "Initial commit"
git push heroku main
```

### Option 2: VPS (Digital Ocean, Linode)

1. Ubuntu server oling
2. SSH orqali ulanish
3. Fayllarni yuklash (FTP/SFTP)
4. O'rnatish:

```bash
sudo apt update
sudo apt install python3 python3-pip
pip3 install python-telegram-bot==21.0 flask
```

5. Botni daemonize qilish (systemd):

```bash
sudo nano /etc/systemd/system/pazandabot.service
```

```ini
[Unit]
Description=PazandaAI Telegram Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/pazanda_bot
ExecStart=/usr/bin/python3 /home/ubuntu/pazanda_bot/pazanda_bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl start pazandabot
sudo systemctl enable pazandabot
sudo systemctl status pazandabot
```

### Option 3: PythonAnywhere (bepul)

1. PythonAnywhere hisobi oching
2. Console da:

```bash
git clone <your-repo>
cd pazanda_bot
pip install --user python-telegram-bot==21.0
```

3. Files → Upload fayllarni yuklang
4. Always-on tasks da botni ishga tushiring

## 📊 Database Backup

```bash
# Zaxira yaratish
cp pazanda.db pazanda_backup_$(date +%Y%m%d).db

# Avtomatik backup (cron)
crontab -e

# Har kuni soat 2 da
0 2 * * * cp /path/to/pazanda.db /backup/pazanda_$(date +\%Y\%m\%d).db
```

## 🔧 Kengaytirish Rejalari

### 1. AI Integratsiyasi

```python
import anthropic

client = anthropic.Anthropic(api_key="your-key")

def get_ai_recipe_suggestion(ingredients):
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        messages=[{
            "role": "user", 
            "content": f"Bu mahsulotlar bilan retsep tayyorla: {ingredients}"
        }]
    )
    return message.content
```

### 2. To'lov Tizimi (Payme, Click)

```python
# Click to'lovi
@app.route('/payment/click')
def click_payment():
    # Click API
    pass
```

### 3. Telegram Web App

```javascript
// Mini app yaratish
Telegram.WebApp.ready();
```

### 4. Push Bildirishnomalar

```python
import schedule

def send_daily_recipe():
    # Har kuni soat 10:00 da
    pass

schedule.every().day.at("10:00").do(send_daily_recipe)
```

## ❓ Tez-tez So'raladigan Savollar

**Q: Bot javob bermayapti?**
A: Token to'g'ri kiritilganligini tekshiring, internetni tekshiring.

**Q: Database xatosi?**
A: `pazanda.db` faylini o'chiring va qayta ishga tushiring.

**Q: Retseplar ko'rinmayapti?**
A: `add_initial_recipes()` funksiyasi ishlaganligini tekshiring.

**Q: Web admin ishlamayapti?**
A: Flask o'rnatilganligini va portni tekshiring.

**Q: Qanday qilib yangi til qo'shaman?**
A: Barcha matnlarni `translations.json` fayliga ko'chiring va til tanlash funksiyasini qo'shing.

## 📞 Yordam

- Email: support@pazandaai.uz
- Telegram: @PazandaAI_Support
- GitHub Issues: github.com/pazandaai/bot/issues

## 📜 Litsenziya

MIT License - ochiq va bepul foydalanish mumkin.

## 🙏 Minnatdorchilik

- python-telegram-bot jamiyati
- O'zbekiston pazanda jamoasi
- Barcha beta testerlar

---

**Omad va yoqimli dasturlash! 🚀**
