from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = 'secret_key_ozod'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///shop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -----------------------------
# МОДЕЛИ БД
# -----------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    email = db.Column(db.String(120), unique=True)
    password = db.Column(db.String(200))
    address = db.Column(db.String(200))
    is_admin = db.Column(db.Boolean, default=False)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True)
    products = db.relationship('Product', backref='category', lazy=True)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Float)
    rating = db.Column(db.Text)
    image = db.Column(db.String(200))  # здесь будет эмодзи
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    items = db.Column(db.Text)  # JSON или строка с товарами
    total = db.Column(db.Float)
    status = db.Column(db.String(50), default="Новый")
    user = db.relationship('User', backref=db.backref('orders', lazy=True))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Требуются права администратора.')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# -----------------------------
# ГЛАВНЫЕ СТРАНИЦЫ
# -----------------------------
@app.route('/')
@app.route('/index')
def index():
    categories = Category.query.all()
    products = Product.query.all()
    return render_template('index.html', categories=categories, products=products)

@app.route('/category/<int:cat_id>')
def category(cat_id):
    category = Category.query.get_or_404(cat_id)
    products = Product.query.filter_by(category_id=cat_id).all()
    return render_template('category.html', category=category, products=products)

@app.route('/product/<int:prod_id>')
def product(prod_id):
    product = Product.query.get_or_404(prod_id)
    return render_template('product.html', product=product)

# -----------------------------
# РЕГИСТРАЦИЯ / ВХОД
# -----------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        address = request.form['address']
        user = User(username=username, email=email, password=password, address=address)
        db.session.add(user)
        db.session.commit()
        flash('Регистрация прошла успешно!')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash('Добро пожаловать, ' + user.username)
            return redirect(url_for('admin_dashboard' if user.is_admin else 'index'))
        flash('Неверный логин или пароль')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Вы вышли из системы')
    return redirect(url_for('index'))

# -----------------------------
# КОРЗИНА
# -----------------------------
@app.route('/cart')
def cart():
    cart_items = session.get('cart', [])
    total = sum(item['price'] for item in cart_items)
    return render_template('cart.html', cart=cart_items, total=total)

@app.route('/add_to_cart/<int:prod_id>')
def add_to_cart(prod_id):
    product = Product.query.get_or_404(prod_id)
    cart = session.get('cart', [])
    cart.append({'id': product.id, 'name': product.name, 'price': product.price})
    session['cart'] = cart
    flash(f'{product.name} добавлен в корзину!')
    return redirect(url_for('cart'))

@app.route('/checkout')
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cart = session.get('cart', [])
    if not cart:
        flash('Корзина пуста!')
        return redirect(url_for('cart'))
    total = sum(item['price'] for item in cart)
    order = Order(user_id=session['user_id'], items=str(cart), total=total)
    db.session.add(order)
    db.session.commit()
    session['cart'] = []
    flash('Заказ оформлен!')
    return redirect(url_for('profile'))

# -----------------------------
# ЛИЧНЫЙ КАБИНЕТ
# -----------------------------
@app.route('/account')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    orders = Order.query.filter_by(user_id=user.id).all()
    return render_template('profile.html', user=user, orders=orders)

# -----------------------------
# АДМИН-ПАНЕЛЬ
# -----------------------------
@app.route('/admin')
@admin_required
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('index'))
    products = Product.query.all()
    return render_template('admin/dashboard.html', products=products)

@app.route('/admin/add_product', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    categories = Category.query.all()
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        category_id = request.form['category_id']
        description = request.form['description']
        image = request.form['image']

        product = Product(name=name, price=price, description=description, image=image, category_id=category_id)
        db.session.add(product)
        db.session.commit()
        flash('Товар успешно добавлен!')
        return redirect(url_for('admin_dashboard'))

    return render_template('admin/add_product.html', categories=categories)

@app.route('/admin/edit_product/<int:prod_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(prod_id):
    product = Product.query.get_or_404(prod_id)
    categories = Category.query.all()

    if request.method == 'POST':
        # читаем данные из формы
        product.name = request.form.get('name')
        product.price = float(request.form.get('price', 0))
        product.description = request.form.get('description')
        product.image = request.form.get('image')
        product.category_id = int(request.form.get('category_id'))

        # сохраняем в БД
        db.session.commit()
        flash('✅ Изменения сохранены!')
        return redirect(url_for('admin_dashboard'))

    return render_template('admin/edit_product.html', product=product, categories=categories)

@app.route('/admin/delete_product/<int:prod_id>', methods=['POST'])
@admin_required
def admin_delete_product(prod_id):
    product = Product.query.get_or_404(prod_id)
    db.session.delete(product)
    db.session.commit()
    flash('Товар удалён!')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/orders')
@admin_required
def admin_orders():
    orders = Order.query.all()
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/update_order/<int:order_id>', methods=['POST'])
@admin_required
def admin_update_order(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form['status']
    order.status = new_status
    db.session.commit()
    flash('Статус заказа обновлён!')
    return redirect(url_for('admin_orders'))

# -----------------------------
# ИНИЦИАЛИЗАЦИЯ
# -----------------------------
if __name__ == '__main__':
    with app.app_context():
        # если нет категорий — добавим одну
        if not Category.query.first():
            db.session.add(Category(name="Общая"))
            db.session.commit()

    app.run(debug=True)
