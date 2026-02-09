from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import sqlite3
from datetime import datetime
import json
from admin_tools import PazandaAdmin, RecipeCalculator, MealPlanner

app = Flask(__name__)
app.secret_key = 'pazanda_secret_key_2024'  # O'zgartiring!

# Admin ID'lar (sozlang)
ADMIN_IDS = [967992676]  # O'z Telegram ID'ingizni kiriting
admin = PazandaAdmin(ADMIN_IDS)

def get_db():
    conn = sqlite3.connect('pazanda.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    """Asosiy sahifa"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    stats = admin.get_statistics()
    
    return render_template('dashboard.html', stats=stats)

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login sahifasi"""
    if request.method == 'POST':
        admin_id = request.form.get('admin_id')
        password = request.form.get('password')
        
        # Oddiy parol tekshiruvi (real versiyada xavfsizroq qiling)
        if password == 'pazanda2024' and int(admin_id) in ADMIN_IDS:
            session['admin_id'] = admin_id
            return redirect(url_for('index'))
        else:
            return render_template('login.html', error='Noto\'g\'ri ma\'lumotlar')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin_id', None)
    return redirect(url_for('login'))

@app.route('/recipes')
def recipes_list():
    """Retseplar ro'yxati"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    category = request.args.get('category', '')
    search = request.args.get('search', '')
    
    conn = get_db()
    query = "SELECT * FROM recipes WHERE 1=1"
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if search:
        query += " AND (name LIKE ? OR ingredients LIKE ?)"
        params.extend([f'%{search}%', f'%{search}%'])
    
    query += " ORDER BY id DESC"
    
    recipes = conn.execute(query, params).fetchall()
    
    # Kategoriyalar
    categories = conn.execute("SELECT DISTINCT category FROM recipes").fetchall()
    
    conn.close()
    
    return render_template('recipes.html', recipes=recipes, categories=categories)

@app.route('/recipe/add', methods=['GET', 'POST'])
def recipe_add():
    """Retsep qo'shish"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        conn = get_db()
        
        conn.execute('''INSERT INTO recipes 
                        (name, category, ingredients, instructions, cooking_time, 
                         difficulty, servings, image_url, video_url, calories, tips)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (request.form['name'],
                      request.form['category'],
                      request.form['ingredients'],
                      request.form['instructions'],
                      request.form['cooking_time'],
                      request.form['difficulty'],
                      request.form['servings'],
                      request.form.get('image_url', ''),
                      request.form.get('video_url', ''),
                      request.form.get('calories', 0),
                      request.form.get('tips', '')))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('recipes_list'))
    
    return render_template('recipe_form.html', recipe=None)

@app.route('/recipe/edit/<int:recipe_id>', methods=['GET', 'POST'])
def recipe_edit(recipe_id):
    """Retsepni tahrirlash"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    
    if request.method == 'POST':
        conn.execute('''UPDATE recipes SET
                        name=?, category=?, ingredients=?, instructions=?, 
                        cooking_time=?, difficulty=?, servings=?, 
                        image_url=?, video_url=?, calories=?, tips=?
                        WHERE id=?''',
                     (request.form['name'],
                      request.form['category'],
                      request.form['ingredients'],
                      request.form['instructions'],
                      request.form['cooking_time'],
                      request.form['difficulty'],
                      request.form['servings'],
                      request.form.get('image_url', ''),
                      request.form.get('video_url', ''),
                      request.form.get('calories', 0),
                      request.form.get('tips', ''),
                      recipe_id))
        
        conn.commit()
        conn.close()
        
        return redirect(url_for('recipes_list'))
    
    recipe = conn.execute('SELECT * FROM recipes WHERE id = ?', (recipe_id,)).fetchone()
    conn.close()
    
    return render_template('recipe_form.html', recipe=recipe)

@app.route('/recipe/delete/<int:recipe_id>')
def recipe_delete(recipe_id):
    """Retsepni o'chirish"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    conn.execute('DELETE FROM recipes WHERE id = ?', (recipe_id,))
    conn.commit()
    conn.close()
    
    return redirect(url_for('recipes_list'))

@app.route('/users')
def users_list():
    """Foydalanuvchilar ro'yxati"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    users = conn.execute('SELECT * FROM users ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('users.html', users=users)

@app.route('/prices')
def prices_list():
    """Mahsulot narxlari"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    prices = conn.execute('SELECT * FROM product_prices ORDER BY category, product_name').fetchall()
    conn.close()
    
    return render_template('prices.html', prices=prices)

@app.route('/price/update', methods=['POST'])
def price_update():
    """Narxni yangilash"""
    if 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.json
    
    conn = get_db()
    conn.execute('''UPDATE product_prices SET price = ?, updated_at = ?
                    WHERE id = ?''',
                 (data['price'], datetime.now(), data['id']))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/courses')
def courses_list():
    """Kurslar ro'yxati"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    conn = get_db()
    courses = conn.execute('SELECT * FROM courses ORDER BY id DESC').fetchall()
    conn.close()
    
    return render_template('courses.html', courses=courses)

@app.route('/statistics')
def statistics():
    """Batafsil statistika"""
    if 'admin_id' not in session:
        return redirect(url_for('login'))
    
    stats = admin.get_statistics()
    activity = admin.get_user_activity(30)
    
    return render_template('statistics.html', stats=stats, activity=activity)

@app.route('/api/search')
def api_search():
    """Qidiruv API"""
    query = request.args.get('q', '')
    
    if not query:
        return jsonify([])
    
    conn = get_db()
    results = conn.execute('''SELECT id, name, category, cooking_time 
                              FROM recipes 
                              WHERE name LIKE ? OR ingredients LIKE ?
                              LIMIT 10''',
                           (f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    
    return jsonify([dict(row) for row in results])

@app.route('/api/recipe/<int:recipe_id>')
def api_recipe(recipe_id):
    """Retsep ma'lumotlari API"""
    conn = get_db()
    recipe = conn.execute('SELECT * FROM recipes WHERE id = ?', (recipe_id,)).fetchone()
    conn.close()
    
    if not recipe:
        return jsonify({'error': 'Not found'}), 404
    
    return jsonify(dict(recipe))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
