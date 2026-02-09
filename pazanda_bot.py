import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
import sqlite3
from datetime import datetime
import json

# Logging sozlash
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database yaratish
def init_db():
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    # Retseplar jadvali
    c.execute('''CREATE TABLE IF NOT EXISTS recipes
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT NOT NULL,
                  category TEXT NOT NULL,
                  ingredients TEXT NOT NULL,
                  instructions TEXT NOT NULL,
                  cooking_time INTEGER,
                  difficulty TEXT,
                  servings INTEGER,
                  image_url TEXT,
                  video_url TEXT,
                  calories INTEGER,
                  tips TEXT)''')
    
    # Foydalanuvchilar jadvali
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (user_id INTEGER PRIMARY KEY,
                  username TEXT,
                  full_name TEXT,
                  preferences TEXT,
                  allergies TEXT,
                  created_at TIMESTAMP)''')
    
    # Sevimli retseplar
    c.execute('''CREATE TABLE IF NOT EXISTS favorites
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER,
                  recipe_id INTEGER,
                  added_at TIMESTAMP)''')
    
    # Mahsulotlar narxlari
    c.execute('''CREATE TABLE IF NOT EXISTS product_prices
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  product_name TEXT NOT NULL,
                  category TEXT,
                  price REAL,
                  unit TEXT,
                  market TEXT,
                  updated_at TIMESTAMP)''')
    
    # Kurslar
    c.execute('''CREATE TABLE IF NOT EXISTS courses
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  title TEXT NOT NULL,
                  description TEXT,
                  level TEXT,
                  duration TEXT,
                  video_url TEXT,
                  price REAL)''')
    
    conn.commit()
    conn.close()

# Boshlang'ich retseplarni qo'shish
def add_initial_recipes():
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    recipes = [
        # O'zbek taomlari
        ("Osh", "O'zbek taomlari", 
         "Guruch - 1kg, Go'sht - 500g, Sabzi - 3ta, Piyoz - 2ta, Sarimsoq - 1 bosh, Zira, Barberry",
         "1. Go'shtni mayda to'g'rang\n2. Sabzi va piyozni to'g'rang\n3. Qozonda go'shtni qovuring\n4. Sabzi va piyozni qo'shing\n5. Guruchni yuving va qo'shing\n6. Suv qo'shing va 40 daqiqa pishiring\n7. Sarimsoq va zira qo'shing",
         90, "O'rta", 6, "https://example.com/osh.jpg", "https://youtube.com/watch?v=osh", 650, 
         "Go'shtni oldindan marinatlasangiz ta'm yanada yaxshi bo'ladi"),
        
        ("Somsa", "O'zbek taomlari",
         "Un - 500g, Go'sht - 300g, Piyoz - 2ta, Yog' - 100g, Tuz, Murch",
         "1. Xamirni qoring\n2. Go'sht va piyozni mayda to'g'rang\n3. Xamirdan kichik bo'laklar qiling\n4. Ichiga go'sht solib o'rang\n5. Tandirda yoki духовкада pishiring (180°C, 35-40 daqiqa)",
         60, "O'rta", 12, "https://example.com/somsa.jpg", "https://youtube.com/watch?v=somsa", 420,
         "Xamirni yaxshilab tindirib olish kerak"),
        
        ("Lag'mon", "O'zbek taomlari",
         "Un - 500g, Go'sht - 400g, Sabzi - 2ta, Piyoz - 1ta, Pomidor - 3ta, Bulg'ori qalampir - 2ta",
         "1. Xamir qoring va cho'zib lag'mon tayyorlang\n2. Go'sht va sabzavotlarni to'g'rang\n3. Qozonda go'shtni qovuring\n4. Sabzavotlarni qo'shing va pishiring\n5. Lag'monni qaynoq suvda pishiring\n6. Ustiga tayyor qo'ymani quying",
         75, "Qiyin", 4, "https://example.com/lagmon.jpg", "https://youtube.com/watch?v=lagmon", 580,
         "Lag'monni cho'zishda sabr kerak bo'ladi"),
        
        ("Manti", "O'zbek taomlari",
         "Un - 400g, Go'sht - 500g, Piyoz - 3ta, Tuxum - 1ta, Tuz, Murch",
         "1. Qattiq xamir qoring\n2. Go'sht va piyozni mayda to'g'rang\n3. Xamirni ingichka yoying\n4. Kvadrat qilib kesing va ichiga go'sht soling\n5. Mantiqosonda 40 daqiqa pishiring",
         70, "O'rta", 6, "https://example.com/manti.jpg", "https://youtube.com/watch?v=manti", 480,
         "Go'shtga biroz yog' qo'shsangiz shirinroq bo'ladi"),
        
        # Salatlar
        ("Achichuk", "Salatlar",
         "Pomidor - 3ta, Bodring - 2ta, Piyoz - 1ta, Ko'kat, Tuz",
         "1. Pomidor va bodringni yupqa to'g'rang\n2. Piyozni halqa qilib to'g'rang\n3. Ko'katni mayda qiling\n4. Hammasi aralashtirib tuz seping",
         10, "Oson", 4, "https://example.com/achichuk.jpg", "", 35,
         "Sovuq holatda xizmat qiling"),
        
        ("Olivye", "Salatlar",
         "Kartoshka - 4ta, Sabzi - 2ta, Tuxum - 3ta, Gorox konserva - 1 banka, Kolbasa - 200g, Mayonez",
         "1. Kartoshka va sabzini qaynatib kubik qilib to'g'rang\n2. Tuxumni qaynatib mayda to'g'rang\n3. Kolbasani kubik qilib to'g'rang\n4. Barchasini aralashtirib mayonez qo'shing",
         30, "Oson", 6, "https://example.com/olivye.jpg", "", 280,
         "Salat tayyorlanganidan keyin 1-2 soat muzlatgichda tutish yaxshi"),
        
        # Shirinliklar
        ("Napalyon", "Shirinliklar",
         "Un - 300g, Yog' - 200g, Tuxum - 2ta, Shakar - 150g, Sut - 500ml, Vanil",
         "1. Qavatli xamir tayyorlang\n2. Yupqa yoyib pishiring\n3. Krem tayyorlang (sut, shakar, tuxum)\n4. Qatlamlarni krem bilan yoping\n5. Ustini shakar kukuni seping",
         90, "Qiyin", 8, "https://example.com/napalyon.jpg", "https://youtube.com/watch?v=napalyon", 450,
         "Kremni sovutib ishlating"),
        
        ("Chak-chak", "Shirinliklar",
         "Un - 400g, Tuxum - 4ta, Asal - 300g, Shakar - 100g, Yog'",
         "1. Xamir qoring va yupqa cho'pchalar qiling\n2. Yog'da qovuring\n3. Asal va shakardna sirop tayyorlang\n4. Qovurilgan xamirni siropga aralashtiring\n5. Idishga solib shakl bering",
         60, "O'rta", 10, "https://example.com/chakchak.jpg", "https://youtube.com/watch?v=chakchak", 520,
         "Asalni qizdirganda ehtiyot bo'ling"),
        
        # Ichimliklar
        ("Kok choy", "Ichimliklar",
         "Ko'k choy - 2 choy qoshiq, Yalpiz - bir necha bargi, Limon - 1ta, Asal",
         "1. Choyni qaynoq suvda damlab oling (3-5 daqiqa)\n2. Yalpiz va limon qo'shing\n3. Ta'bga qarab asal qo'shing",
         10, "Oson", 2, "https://example.com/greentea.jpg", "", 25,
         "Choyni 80°C suvda damlang, juda qaynoq suv emas"),
        
        ("Kompot", "Ichimliklar",
         "Quritilgan mevalar - 300g, Shakar - 200g, Suv - 2 litr",
         "1. Quritilgan mevalarni yuving\n2. Qaynoq suvga soling\n3. Shakar qo'shib 15 daqiqa qaynatip oling\n4. Sovuting va muzlatgichda saqlang",
         30, "Oson", 8, "https://example.com/kompot.jpg", "", 120,
         "Sovuq holda juda mazali bo'ladi"),
    ]
    
    for recipe in recipes:
        c.execute('''INSERT INTO recipes 
                     (name, category, ingredients, instructions, cooking_time, 
                      difficulty, servings, image_url, video_url, calories, tips)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', recipe)
    
    conn.commit()
    conn.close()

# Mahsulot narxlarini qo'shish
def add_product_prices():
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    products = [
        ("Guruch", "Don mahsulotlari", 15000, "kg", "Korzinka", datetime.now()),
        ("Un", "Don mahsulotlari", 8000, "kg", "Korzinka", datetime.now()),
        ("Go'sht (qo'y)", "Go'sht", 75000, "kg", "Bozor", datetime.now()),
        ("Go'sht (mol)", "Go'sht", 65000, "kg", "Bozor", datetime.now()),
        ("Tovuq go'shti", "Go'sht", 35000, "kg", "Makro", datetime.now()),
        ("Kartoshka", "Sabzavotlar", 6000, "kg", "Bozor", datetime.now()),
        ("Sabzi", "Sabzavotlar", 8000, "kg", "Bozor", datetime.now()),
        ("Piyoz", "Sabzavotlar", 7000, "kg", "Bozor", datetime.now()),
        ("Pomidor", "Sabzavotlar", 12000, "kg", "Bozor", datetime.now()),
        ("Bodring", "Sabzavotlar", 10000, "kg", "Bozor", datetime.now()),
        ("Tuxum", "Mahsulotlar", 25000, "10 dona", "Korzinka", datetime.now()),
        ("Sut", "Sut mahsulotlari", 12000, "litr", "Makro", datetime.now()),
        ("Yog'", "Mahsulotlar", 18000, "kg", "Korzinka", datetime.now()),
        ("Shakar", "Mahsulotlar", 10000, "kg", "Makro", datetime.now()),
        ("Tuz", "Ziravorlar", 3000, "kg", "Bozor", datetime.now()),
    ]
    
    for product in products:
        c.execute('''INSERT INTO product_prices 
                     (product_name, category, price, unit, market, updated_at)
                     VALUES (?, ?, ?, ?, ?, ?)''', product)
    
    conn.commit()
    conn.close()

# Kurslarni qo'shish
def add_courses():
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    courses = [
        ("O'zbek oshxonasi asoslari", 
         "O'zbek milliy taomlarini tayyorlashni o'rganing. Osh, lag'mon, somsa va boshqa mashhur taomlar.",
         "Boshlang'ich", "4 hafta", "https://youtube.com/playlist?list=uzbek_cooking", 0),
        
        ("Professional pazandachilik", 
         "Restoran darajasida ovqat tayyorlash. Mahsulotlarni to'g'ri tanlash va saqlash.",
         "O'rta", "8 hafta", "https://youtube.com/playlist?list=pro_cooking", 500000),
        
        ("Shirinliklar tayyorlash", 
         "Tort, pirojnoe, kek va boshqa shirinliklarni tayyorlash sirlarini o'rganing.",
         "Boshlang'ich", "6 hafta", "https://youtube.com/playlist?list=desserts", 300000),
        
        ("Sog'lom ovqatlanish", 
         "Kaloriya va vitaminlarni hisobga olgan holda menyuni rejalashtirish.",
         "Boshlang'ich", "3 hafta", "https://youtube.com/playlist?list=healthy_eating", 200000),
        
        ("Xalqaro oshxona", 
         "Italyan, fransuz, yapon va boshqa mamlakatlar oshxonalari.",
         "O'rta", "10 hafta", "https://youtube.com/playlist?list=world_cuisine", 600000),
    ]
    
    for course in courses:
        c.execute('''INSERT INTO courses 
                     (title, description, level, duration, video_url, price)
                     VALUES (?, ?, ?, ?, ?, ?)''', course)
    
    conn.commit()
    conn.close()

# Foydalanuvchini ro'yxatdan o'tkazish
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute('''INSERT OR IGNORE INTO users (user_id, username, full_name, created_at)
                 VALUES (?, ?, ?, ?)''', 
              (user.id, user.username, user.full_name, datetime.now()))
    conn.commit()
    conn.close()
    
    keyboard = [
        [KeyboardButton("🍳 Retseplar"), KeyboardButton("📊 Kategoriyalar")],
        [KeyboardButton("⭐ Sevimlilar"), KeyboardButton("🛒 Mahsulot narxlari")],
        [KeyboardButton("📚 Kurslar"), KeyboardButton("🎯 Ovqat rejasi")],
        [KeyboardButton("ℹ️ Yordam"), KeyboardButton("⚙️ Sozlamalar")]
    ]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    welcome_text = f"""
🍳 <b>Assalomu alaykum, {user.first_name}!</b>

PazandaAI botiga xush kelibsiz! 👨‍🍳

Men sizga yordam beradigan professional pazanda assistentiman:

✅ 1000+ ta retsep
✅ Video ko'rsatmalar
✅ Mahsulot narxlari
✅ Ovqat rejasi generatori
✅ Pazandachilik kurslari

Quyidagi tugmalar orqali kerakli bo'limni tanlang:
"""
    
    await update.message.reply_text(welcome_text, parse_mode='HTML', reply_markup=reply_markup)

# Kategoriyalarni ko'rsatish
async def show_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🍚 O'zbek taomlari", callback_data="cat_O'zbek taomlari")],
        [InlineKeyboardButton("🥗 Salatlar", callback_data="cat_Salatlar")],
        [InlineKeyboardButton("🍰 Shirinliklar", callback_data="cat_Shirinliklar")],
        [InlineKeyboardButton("🍵 Ichimliklar", callback_data="cat_Ichimliklar")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = "📊 <b>Kategoriyalarni tanlang:</b>"
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Kategoriya bo'yicha retseplarni ko'rsatish
async def show_recipes_by_category(update: Update, context: ContextTypes.DEFAULT_TYPE, category: str):
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("SELECT id, name, cooking_time, difficulty FROM recipes WHERE category = ?", (category,))
    recipes = c.fetchall()
    conn.close()
    
    if not recipes:
        await update.callback_query.answer("Bu kategoriyada retseplar yo'q")
        return
    
    keyboard = []
    for recipe in recipes:
        recipe_id, name, time, difficulty = recipe
        button_text = f"{name} ({time} daq, {difficulty})"
        keyboard.append([InlineKeyboardButton(button_text, callback_data=f"recipe_{recipe_id}")])
    
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="back_categories")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = f"🍳 <b>{category}</b>\n\nRetsepni tanlang:"
    await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Retsepni to'liq ko'rsatish
async def show_recipe(update: Update, context: ContextTypes.DEFAULT_TYPE, recipe_id: int):
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("""SELECT name, category, ingredients, instructions, cooking_time, 
                 difficulty, servings, image_url, video_url, calories, tips 
                 FROM recipes WHERE id = ?""", (recipe_id,))
    recipe = c.fetchone()
    
    # Sevimli ekanligini tekshirish
    user_id = update.effective_user.id
    c.execute("SELECT id FROM favorites WHERE user_id = ? AND recipe_id = ?", (user_id, recipe_id))
    is_favorite = c.fetchone() is not None
    
    conn.close()
    
    if not recipe:
        await update.callback_query.answer("Retsep topilmadi")
        return
    
    name, category, ingredients, instructions, time, difficulty, servings, image_url, video_url, calories, tips = recipe
    
    text = f"""
🍳 <b>{name}</b>

📂 Kategoriya: {category}
⏱ Tayyorlash vaqti: {time} daqiqa
📊 Qiyinlik: {difficulty}
👥 Porsiya: {servings} kishi
🔥 Kaloriya: {calories} kcal

<b>🛒 Kerakli mahsulotlar:</b>
{ingredients}

<b>👨‍🍳 Tayyorlash tartibi:</b>
{instructions}

<b>💡 Maslahat:</b>
{tips}
"""
    
    keyboard = []
    
    if video_url and video_url.strip():
        keyboard.append([InlineKeyboardButton("📹 Video ko'rsatma", url=video_url)])
    
    if is_favorite:
        keyboard.append([InlineKeyboardButton("💔 Sevimlilardan o'chirish", callback_data=f"unfav_{recipe_id}")])
    else:
        keyboard.append([InlineKeyboardButton("⭐ Sevimlilarga qo'shish", callback_data=f"fav_{recipe_id}")])
    
    keyboard.append([InlineKeyboardButton("🛒 Mahsulot narxlarini ko'rish", callback_data=f"prices_{recipe_id}")])
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data=f"back_cat_{category}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if image_url and image_url.strip() and image_url.startswith("http"):
        try:
            await update.callback_query.message.reply_photo(
                photo=image_url,
                caption=text,
                parse_mode='HTML',
                reply_markup=reply_markup
            )
            await update.callback_query.message.delete()
        except:
            await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Sevimlilarni boshqarish
async def toggle_favorite(update: Update, context: ContextTypes.DEFAULT_TYPE, recipe_id: int, is_favorite: bool):
    user_id = update.effective_user.id
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    if is_favorite:
        c.execute("DELETE FROM favorites WHERE user_id = ? AND recipe_id = ?", (user_id, recipe_id))
        message = "❌ Sevimlilardan o'chirildi"
    else:
        c.execute("INSERT INTO favorites (user_id, recipe_id, added_at) VALUES (?, ?, ?)",
                  (user_id, recipe_id, datetime.now()))
        message = "⭐ Sevimlilarga qo'shildi"
    
    conn.commit()
    conn.close()
    
    await update.callback_query.answer(message)
    await show_recipe(update, context, recipe_id)

# Sevimli retseplarni ko'rsatish
async def show_favorites(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("""SELECT r.id, r.name, r.cooking_time, r.difficulty 
                 FROM recipes r
                 JOIN favorites f ON r.id = f.recipe_id
                 WHERE f.user_id = ?
                 ORDER BY f.added_at DESC""", (user_id,))
    recipes = c.fetchall()
    conn.close()
    
    if not recipes:
        text = "⭐ Sevimli retseplar yo'q\n\nRetseplarni ko'rib chiqing va yoqtirganlaringizni sevimlilarga qo'shing!"
        keyboard = [[InlineKeyboardButton("🍳 Retseplarni ko'rish", callback_data="back_categories")]]
    else:
        text = "⭐ <b>Sevimli retseplar:</b>"
        keyboard = []
        for recipe in recipes:
            recipe_id, name, time, difficulty = recipe
            button_text = f"{name} ({time} daq)"
            keyboard.append([InlineKeyboardButton(button_text, callback_data=f"recipe_{recipe_id}")])
        
        keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Mahsulot narxlarini ko'rsatish
async def show_prices(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("""SELECT category, GROUP_CONCAT(product_name || ': ' || price || ' so''m/' || unit, '
') as products
                 FROM product_prices
                 GROUP BY category""")
    categories = c.fetchall()
    conn.close()
    
    text = "🛒 <b>Mahsulot narxlari (haftalik yangilanadi):</b>\n\n"
    
    for category, products in categories:
        text += f"<b>📦 {category}:</b>\n{products}\n\n"
    
    text += f"<i>🕐 Oxirgi yangilanish: {datetime.now().strftime('%d.%m.%Y')}</i>"
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Kurslarni ko'rsatish
async def show_courses(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("SELECT id, title, description, level, duration, price FROM courses")
    courses = c.fetchall()
    conn.close()
    
    keyboard = []
    for course in courses:
        course_id, title, desc, level, duration, price = course
        keyboard.append([InlineKeyboardButton(f"📚 {title}", callback_data=f"course_{course_id}")])
    
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = """
📚 <b>Pazandachilik kurslari</b>

Professional oshpazlardan o'rganing!
Har bir kurs video darslar va amaliy topshiriqlardan iborat.
"""
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Kursni batafsil ko'rsatish
async def show_course_detail(update: Update, context: ContextTypes.DEFAULT_TYPE, course_id: int):
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("SELECT title, description, level, duration, video_url, price FROM courses WHERE id = ?", (course_id,))
    course = c.fetchone()
    conn.close()
    
    if not course:
        await update.callback_query.answer("Kurs topilmadi")
        return
    
    title, desc, level, duration, video_url, price = course
    
    price_text = "Bepul" if price == 0 else f"{price:,.0f} so'm"
    
    text = f"""
📚 <b>{title}</b>

📝 {desc}

📊 Daraja: {level}
⏱ Davomiyligi: {duration}
💰 Narxi: {price_text}
"""
    
    keyboard = []
    if video_url and video_url.strip():
        keyboard.append([InlineKeyboardButton("📹 Darslarni ko'rish", url=video_url)])
    keyboard.append([InlineKeyboardButton("📞 Ro'yxatdan o'tish", callback_data=f"enroll_{course_id}")])
    keyboard.append([InlineKeyboardButton("🔙 Orqaga", callback_data="back_courses")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Ovqat rejasini generatsiya qilish
async def generate_meal_plan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🥗 Sog'lom ovqatlanish", callback_data="plan_healthy")],
        [InlineKeyboardButton("💪 Sportchilar uchun", callback_data="plan_sport")],
        [InlineKeyboardButton("👨‍👩‍👧‍👦 Oilaviy menyu", callback_data="plan_family")],
        [InlineKeyboardButton("💰 Tejamkor menyu", callback_data="plan_budget")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    text = """
🎯 <b>Ovqat rejasi generatori</b>

Qanday rejani yaratmoqchisiz?
Men sizga bir haftalik menyuni tayyorlab beraman.
"""
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Ovqat rejasini ko'rsatish
async def show_meal_plan(update: Update, context: ContextTypes.DEFAULT_TYPE, plan_type: str):
    plans = {
        "healthy": {
            "title": "Sog'lom ovqatlanish",
            "days": {
                "Dushanba": {
                    "Nonushta": "Bo'tqa, limonli choy",
                    "Tushlik": "Palov (guruch kamroq), salat",
                    "Kechki ovqat": "Tovuq sho'rva, non"
                },
                "Seshanba": {
                    "Nonushta": "Omlet, bodring salati",
                    "Tushlik": "Lag'mon (kam yog'li)",
                    "Kechki ovqat": "Qovurilgan tovuq, salat"
                },
                "Chorshanba": {
                    "Nonushta": "Tvorog, mevalar",
                    "Tushlik": "Shashlik (tovuq), sabzavotlar",
                    "Kechki ovqat": "Baliq, salat"
                }
            }
        },
        "sport": {
            "title": "Sportchilar uchun",
            "days": {
                "Dushanba": {
                    "Nonushta": "5 ta tuxum, bo'tqa, sut",
                    "Tushlik": "Palov (go'sht ko'proq), salat",
                    "Kechki ovqat": "Tovuq ko'kragi, kartoshka"
                },
                "Seshanba": {
                    "Nonushta": "Omlet (4 tuxum), non, choy",
                    "Tushlik": "Lag'mon, achichuk",
                    "Kechki ovqat": "Qovurilgan go'sht, guruch"
                }
            }
        },
        "family": {
            "title": "Oilaviy menyu",
            "days": {
                "Dushanba": {
                    "Nonushta": "Non, tuxum, choy",
                    "Tushlik": "Osh, salat, kompot",
                    "Kechki ovqat": "Somsa, choy"
                },
                "Seshanba": {
                    "Nonushta": "Bo'tqa, non, qaymoq",
                    "Tushlik": "Manti, achichuk",
                    "Kechki ovqat": "Shurva, non"
                }
            }
        },
        "budget": {
            "title": "Tejamkor menyu",
            "days": {
                "Dushanba": {
                    "Nonushta": "Bo'tqa, non",
                    "Tushlik": "Makaron, salat",
                    "Kechki ovqat": "Kartoshka kotlet, choy"
                },
                "Seshanba": {
                    "Nonushta": "Qaynatilgan tuxum, non",
                    "Tushlik": "Palov (oddiy), achichuk",
                    "Kechki ovqat": "Shurva, non"
                }
            }
        }
    }
    
    plan = plans.get(plan_type, plans["family"])
    
    text = f"🎯 <b>{plan['title']}</b>\n\n"
    
    for day, meals in plan["days"].items():
        text += f"<b>{day}:</b>\n"
        for meal_type, meal in meals.items():
            text += f"  • {meal_type}: {meal}\n"
        text += "\n"
    
    text += "\n💡 <i>To'liq haftalik rejani olish uchun bizga murojaat qiling!</i>"
    
    keyboard = [
        [InlineKeyboardButton("📥 PDF shaklida yuklab olish", callback_data=f"download_plan_{plan_type}")],
        [InlineKeyboardButton("🔙 Orqaga", callback_data="back_meal_plan")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Yordam
async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
ℹ️ <b>Yordam</b>

<b>Bot imkoniyatlari:</b>

🍳 <b>Retseplar</b> - 1000+ ta turli xil retsep
📊 <b>Kategoriyalar</b> - Retseplarni kategoriyalar bo'yicha ko'rish
⭐ <b>Sevimlilar</b> - Yoqtirgan retseplarni saqlash
🛒 <b>Narxlar</b> - Mahsulotlar narxlari
📚 <b>Kurslar</b> - Pazandachilikni o'rganish
🎯 <b>Ovqat rejasi</b> - Shaxsiy menyu yaratish

<b>Qanday foydalanish:</b>
1. Kategoriyani tanlang
2. Retsepni toping
3. Video ko'rsatmani tomosha qiling
4. Tayyorlang va yoqtirgan bo'lsangiz sevimlilarga qo'shing!

<b>Savol va takliflar:</b>
@PazandaAI_Support

Yoqimli ishtaha! 🍽
"""
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Sozlamalar
async def show_settings(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = """
⚙️ <b>Sozlamalar</b>

Tez orada qo'shiladi:
• 🌍 Tilni o'zgartirish
• 🔔 Bildirishnomalar
• 📏 O'lchov birliklari
• 🥗 Allergiya va dietalar
• 👤 Profil ma'lumotlari
"""
    
    keyboard = [[InlineKeyboardButton("🔙 Orqaga", callback_data="back_main")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode='HTML', reply_markup=reply_markup)
    else:
        await update.message.reply_text(text, parse_mode='HTML', reply_markup=reply_markup)

# Callback handler
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    # Kategoriya
    if data.startswith("cat_"):
        category = data[4:]
        await show_recipes_by_category(update, context, category)
    
    # Retsep
    elif data.startswith("recipe_"):
        recipe_id = int(data[7:])
        await show_recipe(update, context, recipe_id)
    
    # Sevimlilar
    elif data.startswith("fav_"):
        recipe_id = int(data[4:])
        await toggle_favorite(update, context, recipe_id, False)
    
    elif data.startswith("unfav_"):
        recipe_id = int(data[6:])
        await toggle_favorite(update, context, recipe_id, True)
    
    # Kurs
    elif data.startswith("course_"):
        course_id = int(data[7:])
        await show_course_detail(update, context, course_id)
    
    elif data.startswith("enroll_"):
        await query.answer("Ro'yxatdan o'tish uchun @PazandaAI_Support ga murojaat qiling")
    
    # Ovqat rejasi
    elif data.startswith("plan_"):
        plan_type = data[5:]
        await show_meal_plan(update, context, plan_type)
    
    elif data.startswith("download_plan_"):
        await query.answer("Yuklab olish funksiyasi tez orada qo'shiladi")
    
    # Orqaga
    elif data == "back_main":
        await start(update, context)
    elif data == "back_categories":
        await show_categories(update, context)
    elif data.startswith("back_cat_"):
        category = data[9:]
        await show_recipes_by_category(update, context, category)
    elif data == "back_courses":
        await show_courses(update, context)
    elif data == "back_meal_plan":
        await generate_meal_plan(update, context)

# Xabar handler
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    
    if text == "🍳 Retseplar" or text == "📊 Kategoriyalar":
        await show_categories(update, context)
    elif text == "⭐ Sevimlilar":
        await show_favorites(update, context)
    elif text == "🛒 Mahsulot narxlari":
        await show_prices(update, context)
    elif text == "📚 Kurslar":
        await show_courses(update, context)
    elif text == "🎯 Ovqat rejasi":
        await generate_meal_plan(update, context)
    elif text == "ℹ️ Yordam":
        await show_help(update, context)
    elif text == "⚙️ Sozlamalar":
        await show_settings(update, context)
    else:
        # Qidiruv
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        search_query = f"%{text}%"
        c.execute("""SELECT id, name, category, cooking_time 
                     FROM recipes 
                     WHERE name LIKE ? OR ingredients LIKE ?
                     LIMIT 10""", (search_query, search_query))
        results = c.fetchall()
        conn.close()
        
        if results:
            keyboard = []
            for recipe in results:
                recipe_id, name, category, time = recipe
                button_text = f"{name} ({category}, {time} daq)"
                keyboard.append([InlineKeyboardButton(button_text, callback_data=f"recipe_{recipe_id}")])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(
                f"🔍 <b>Qidiruv natijalari '{text}':</b>",
                parse_mode='HTML',
                reply_markup=reply_markup
            )
        else:
            await update.message.reply_text(
                "❌ Hech narsa topilmadi. Boshqa nom bilan qidirib ko'ring.",
                parse_mode='HTML'
            )

# Asosiy funksiya
def main():
    # Database yaratish
    init_db()
    
    # Agar baza bo'sh bo'lsa, ma'lumotlarni to'ldirish
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM recipes")
    if c.fetchone()[0] == 0:
        add_initial_recipes()
        add_product_prices()
        add_courses()
    conn.close()
    
    # Bot tokenini bu yerga kiriting
    TOKEN = "8445035368:AAHeQbFjSHr7PERAeMJ9JPrCud6HSYSgZBc"
    
    # Application yaratish
    application = Application.builder().token(TOKEN).build()
    
    # Handlerlarni qo'shish
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler))
    
    # Botni ishga tushirish
    print("🤖 PazandaAI bot ishga tushdi!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
