from werkzeug.security import generate_password_hash

from app import db, Category, Product, User, app

with app.app_context():
    # Пересоздаём базу (если нужно очистить)
    db.drop_all()
    db.create_all()

    # === Категории ===
    categories = {
        'home': Category(name='Дом'),
        'beauty': Category(name='Красота'),
        'kids': Category(name='Детям'),
        'sport': Category(name='Спорт'),
        'auto': Category(name='Авто'),
        'electronics': Category(name='Электроника')  # добавим, чтобы не было пустой ссылки
    }

    db.session.add_all(categories.values())
    db.session.commit()

    # === Товары ===
    products = [
        {'id': 1, 'title': 'Наушники AirLite X', 'price': 3490, 'cat': 'electronics', 'rating': 4.6, 'cover': '🎧'},
        {'id': 2, 'title': 'Термокружка SteelCup', 'price': 990, 'cat': 'home', 'rating': 4.2, 'cover': '🥤'},
        {'id': 3, 'title': 'Смарт-часы Pulse 5', 'price': 5990, 'cat': 'electronics', 'rating': 4.4, 'cover': '⌚'},
        {'id': 4, 'title': 'Гантели 2×5 кг', 'price': 2590, 'cat': 'sport', 'rating': 4.8, 'cover': '🏋️'},
        {'id': 5, 'title': 'Щётка-выпрямитель', 'price': 1490, 'cat': 'beauty', 'rating': 4.1, 'cover': '🪮'},
        {'id': 6, 'title': 'Детский конструктор', 'price': 1290, 'cat': 'kids', 'rating': 4.7, 'cover': '🧩'},
        {'id': 7, 'title': 'Автодержатель MagMount', 'price': 790, 'cat': 'auto', 'rating': 4.0, 'cover': '🧲'},
        {'id': 8, 'title': 'Колонка PocketBoom', 'price': 2190, 'cat': 'electronics', 'rating': 4.5, 'cover': '🔊'},
        {'id': 9, 'title': 'Робот-пылесос Mini', 'price': 13990, 'cat': 'home', 'rating': 4.3, 'cover': '🤖'},
        {'id': 10, 'title': 'Тонометр WristCare', 'price': 2290, 'cat': 'beauty', 'rating': 4.2, 'cover': '🩺'}
    ]

    for p in products:
        category = categories.get(p['cat'])
        if category:
            product = Product(
                name=p['title'],
                price=p['price'],
                category_id=category.id,
                rating=p['rating'],
                image=p['cover']
            )
            db.session.add(product)

    db.session.commit()

    # === Пользователи ===
    users = [
        {'name': 'admin', 'email': 'adm@abc.com', 'password': 'adm', 'address': 'Moscow', 'is_admin': True},
        {'name': 'Alex', 'email': 'qwe@abc.com', 'password': '1', 'address': 'Vladivostok', 'is_admin': False}
    ]

    for u in users:
        user = User(
            username=u['name'],
            email=u['email'],
            password=generate_password_hash(u['password']),
            address=u['address'],
            is_admin=u['is_admin']
        )
        db.session.add(user)

    db.session.commit()

    print("✅ База данных успешно инициализирована!")
