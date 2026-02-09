import sqlite3
from datetime import datetime, timedelta
import json

class PazandaAdmin:
    """Admin panel funksiyalari"""
    
    def __init__(self, admin_ids):
        self.admin_ids = admin_ids
        self.db_path = 'pazanda.db'
    
    def is_admin(self, user_id):
        return user_id in self.admin_ids
    
    def get_statistics(self):
        """Bot statistikasini olish"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Foydalanuvchilar soni
        c.execute("SELECT COUNT(*) FROM users")
        total_users = c.fetchone()[0]
        
        # Bugungi yangi foydalanuvchilar
        today = datetime.now().date()
        c.execute("SELECT COUNT(*) FROM users WHERE DATE(created_at) = ?", (today,))
        new_users_today = c.fetchone()[0]
        
        # Retseplar soni
        c.execute("SELECT COUNT(*) FROM recipes")
        total_recipes = c.fetchone()[0]
        
        # Eng ko'p qo'shilgan sevimlilar
        c.execute("""SELECT r.name, COUNT(*) as count 
                     FROM favorites f
                     JOIN recipes r ON f.recipe_id = r.id
                     GROUP BY r.id
                     ORDER BY count DESC
                     LIMIT 5""")
        top_recipes = c.fetchall()
        
        # Kategoriya bo'yicha retseplar
        c.execute("""SELECT category, COUNT(*) 
                     FROM recipes 
                     GROUP BY category""")
        recipes_by_category = c.fetchall()
        
        conn.close()
        
        return {
            'total_users': total_users,
            'new_users_today': new_users_today,
            'total_recipes': total_recipes,
            'top_recipes': top_recipes,
            'recipes_by_category': recipes_by_category
        }
    
    def add_recipe_bulk(self, recipes_data):
        """Ko'plab retseplarni qo'shish"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        added = 0
        for recipe in recipes_data:
            try:
                c.execute('''INSERT INTO recipes 
                             (name, category, ingredients, instructions, cooking_time, 
                              difficulty, servings, image_url, video_url, calories, tips)
                             VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                          (recipe['name'], recipe['category'], recipe['ingredients'],
                           recipe['instructions'], recipe['cooking_time'], recipe['difficulty'],
                           recipe['servings'], recipe.get('image_url', ''),
                           recipe.get('video_url', ''), recipe.get('calories', 0),
                           recipe.get('tips', '')))
                added += 1
            except Exception as e:
                print(f"Xato: {recipe['name']} - {e}")
        
        conn.commit()
        conn.close()
        
        return added
    
    def update_prices(self, prices_data):
        """Narxlarni yangilash"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        updated = 0
        for price in prices_data:
            c.execute('''INSERT OR REPLACE INTO product_prices 
                         (product_name, category, price, unit, market, updated_at)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                      (price['product_name'], price['category'], price['price'],
                       price['unit'], price['market'], datetime.now()))
            updated += 1
        
        conn.commit()
        conn.close()
        
        return updated
    
    def broadcast_message(self, message, user_ids=None):
        """Xabar yuborish (implementatsiya kerak)"""
        # Bu funksiya bot orqali amalga oshiriladi
        pass
    
    def get_user_activity(self, days=7):
        """Foydalanuvchilar faoliyati"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        start_date = datetime.now() - timedelta(days=days)
        
        c.execute("""SELECT DATE(created_at) as date, COUNT(*) as count
                     FROM users
                     WHERE created_at >= ?
                     GROUP BY DATE(created_at)
                     ORDER BY date""", (start_date,))
        
        activity = c.fetchall()
        conn.close()
        
        return activity


class RecipeCalculator:
    """Retsep kalkulyatori"""
    
    @staticmethod
    def calculate_ingredients(recipe_id, servings):
        """Porsiya bo'yicha mahsulotlarni hisoblash"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        c.execute("SELECT ingredients, servings FROM recipes WHERE id = ?", (recipe_id,))
        result = c.fetchone()
        conn.close()
        
        if not result:
            return None
        
        ingredients_text, original_servings = result
        
        # Oddiy hisoblash (real versiyada parsing kerak)
        ratio = servings / original_servings
        
        return {
            'ratio': ratio,
            'servings': servings,
            'ingredients': ingredients_text,
            'note': f"Mahsulotlar {ratio:.1f}x ko'paytirildi"
        }
    
    @staticmethod
    def calculate_cost(recipe_id):
        """Retsep narxini hisoblash"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        c.execute("SELECT ingredients FROM recipes WHERE id = ?", (recipe_id,))
        result = c.fetchone()
        
        if not result:
            return None
        
        # Bu yerda ingredient parsing va narx hisoblash kerak
        # Soddalashtirilgan versiya
        
        conn.close()
        return {"estimated_cost": "~50,000 so'm", "note": "Taxminiy narx"}
    
    @staticmethod
    def calculate_nutrition(recipe_id):
        """Oziq-ovqat qiymati"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        c.execute("SELECT calories, servings FROM recipes WHERE id = ?", (recipe_id,))
        result = c.fetchone()
        conn.close()
        
        if not result:
            return None
        
        calories, servings = result
        
        return {
            'calories_total': calories,
            'calories_per_serving': calories // servings,
            'servings': servings,
            'proteins': '~25g',  # Real versiyada hisoblash
            'fats': '~30g',
            'carbs': '~60g'
        }


class MealPlanner:
    """Ovqat rejasi yaratuvchi"""
    
    @staticmethod
    def generate_weekly_plan(preferences):
        """Haftalik ovqat rejasini yaratish"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        # Foydalanuvchi afzalliklari bo'yicha retseplarni tanlash
        category_filter = preferences.get('category', 'O\'zbek taomlari')
        difficulty = preferences.get('difficulty', 'O\'rta')
        
        c.execute("""SELECT id, name, category, cooking_time 
                     FROM recipes 
                     WHERE category = ? AND difficulty = ?
                     ORDER BY RANDOM()
                     LIMIT 21""", (category_filter, difficulty))
        
        recipes = c.fetchall()
        conn.close()
        
        # 7 kunlik, 3 mahal ovqat
        plan = {}
        days = ['Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba', 'Yakshanba']
        meals = ['Nonushta', 'Tushlik', 'Kechki ovqat']
        
        idx = 0
        for day in days:
            plan[day] = {}
            for meal in meals:
                if idx < len(recipes):
                    plan[day][meal] = {
                        'id': recipes[idx][0],
                        'name': recipes[idx][1],
                        'time': recipes[idx][3]
                    }
                    idx += 1
        
        return plan
    
    @staticmethod
    def generate_shopping_list(recipe_ids):
        """Xarid ro'yxatini yaratish"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        all_ingredients = []
        
        for recipe_id in recipe_ids:
            c.execute("SELECT ingredients FROM recipes WHERE id = ?", (recipe_id,))
            result = c.fetchone()
            if result:
                all_ingredients.append(result[0])
        
        conn.close()
        
        # Real versiyada ingredientlarni parsing qilish va birlashtirish kerak
        return {
            'ingredients': all_ingredients,
            'note': 'Mahsulotlar ro\'yxati'
        }


class RecipeRecommender:
    """Retsep tavsiya tizimi"""
    
    @staticmethod
    def recommend_similar(recipe_id, limit=5):
        """O'xshash retseplarni tavsiya qilish"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        # Joriy retsep ma'lumotlari
        c.execute("SELECT category, difficulty FROM recipes WHERE id = ?", (recipe_id,))
        result = c.fetchone()
        
        if not result:
            return []
        
        category, difficulty = result
        
        # O'xshash retseplar
        c.execute("""SELECT id, name, cooking_time, calories
                     FROM recipes 
                     WHERE category = ? AND difficulty = ? AND id != ?
                     ORDER BY RANDOM()
                     LIMIT ?""", (category, difficulty, recipe_id, limit))
        
        recommendations = c.fetchall()
        conn.close()
        
        return recommendations
    
    @staticmethod
    def recommend_by_season():
        """Fasl bo'yicha tavsiyalar"""
        current_month = datetime.now().month
        
        # Fasl bo'yicha kategoriyalar
        if current_month in [12, 1, 2]:
            season_recipes = ["Sho'rva", "Mastava", "Issiq taomlar"]
        elif current_month in [3, 4, 5]:
            season_recipes = ["Salatlar", "Yengil taomlar"]
        elif current_month in [6, 7, 8]:
            season_recipes = ["Salqin ichimliklar", "Mevali taomlar"]
        else:
            season_recipes = ["O'zbek taomlari"]
        
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        c.execute("""SELECT id, name, category
                     FROM recipes 
                     WHERE category IN ({})
                     ORDER BY RANDOM()
                     LIMIT 10""".format(','.join('?' * len(season_recipes))),
                  season_recipes)
        
        recommendations = c.fetchall()
        conn.close()
        
        return recommendations


class NotificationManager:
    """Bildirishnomalar boshqaruvi"""
    
    @staticmethod
    def schedule_daily_recipe():
        """Kunlik retsep yuborish"""
        conn = sqlite3.connect('pazanda.db')
        c = conn.cursor()
        
        c.execute("""SELECT id, name, category 
                     FROM recipes 
                     ORDER BY RANDOM() 
                     LIMIT 1""")
        
        recipe = c.fetchone()
        conn.close()
        
        if recipe:
            return {
                'recipe_id': recipe[0],
                'message': f"🍳 Bugungi retsep: {recipe[1]}\n\nKategoriya: {recipe[2]}"
            }
        
        return None
    
    @staticmethod
    def get_cooking_reminders(user_id):
        """Pishirish eslatmalari"""
        # Foydalanuvchi rejalashtirilgan ovqatlari
        # Bu funksiya kengaytirilishi mumkin
        return []


# Qo'shimcha utility funksiyalar

def export_recipes_to_json(filename='recipes_export.json'):
    """Retseplarni JSON formatda eksport qilish"""
    conn = sqlite3.connect('pazanda.db')
    c = conn.cursor()
    
    c.execute("SELECT * FROM recipes")
    recipes = c.fetchall()
    
    c.execute("PRAGMA table_info(recipes)")
    columns = [column[1] for column in c.fetchall()]
    
    conn.close()
    
    recipes_list = []
    for recipe in recipes:
        recipe_dict = dict(zip(columns, recipe))
        recipes_list.append(recipe_dict)
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(recipes_list, f, ensure_ascii=False, indent=2)
    
    return len(recipes_list)


def import_recipes_from_json(filename='recipes_import.json'):
    """JSON fayldan retseplarni import qilish"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            recipes_list = json.load(f)
        
        admin = PazandaAdmin([])
        return admin.add_recipe_bulk(recipes_list)
    except Exception as e:
        print(f"Import xatosi: {e}")
        return 0


def backup_database(backup_path='pazanda_backup.db'):
    """Database zaxira nusxasi"""
    import shutil
    try:
        shutil.copy2('pazanda.db', backup_path)
        return True
    except Exception as e:
        print(f"Backup xatosi: {e}")
        return False


# Test funksiyalari
if __name__ == '__main__':
    # Statistikani ko'rish
    admin = PazandaAdmin([123456789])  # Admin ID
    stats = admin.get_statistics()
    
    print("📊 Bot Statistikasi:")
    print(f"Foydalanuvchilar: {stats['total_users']}")
    print(f"Bugun qo'shildi: {stats['new_users_today']}")
    print(f"Retseplar: {stats['total_recipes']}")
    print("\nEng mashхur retseplar:")
    for recipe, count in stats['top_recipes']:
        print(f"  - {recipe}: {count} marta")
    
    # Retsep kalkulyatori
    calc = RecipeCalculator()
    nutrition = calc.calculate_nutrition(1)
    if nutrition:
        print(f"\n🔥 Oziqaviy qiymat:")
        print(f"Kaloriya: {nutrition['calories_per_serving']} kcal/porsiya")
    
    # Tavsiyalar
    recommender = RecipeRecommender()
    similar = recommender.recommend_similar(1, 3)
    print(f"\n💡 Tavsiya etiladigan retseplar:")
    for recipe in similar:
        print(f"  - {recipe[1]}")
