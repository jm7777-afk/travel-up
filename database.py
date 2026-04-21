import sqlite3
import hashlib
from datetime import datetime, timedelta

DB_PATH = 'travelup.db'

def get_db_connection():
    return sqlite3.connect(DB_PATH)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    with get_db_connection() as conn:
        c = conn.cursor()
        
        # Tabla users
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Agregar columna is_admin si no existe
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        if 'is_admin' not in columns:
            c.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")
            print("✅ Columna is_admin agregada a users")
        
        # Tabla destinations
        c.execute('''CREATE TABLE IF NOT EXISTS destinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            image_url TEXT NOT NULL,
            category TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Agregar columnas a destinations
        c.execute("PRAGMA table_info(destinations)")
        dest_columns = [col[1] for col in c.fetchall()]
        if 'price' not in dest_columns:
            c.execute("ALTER TABLE destinations ADD COLUMN price REAL DEFAULT 0")
            print("✅ Columna price agregada a destinations")
        if 'rating' not in dest_columns:
            c.execute("ALTER TABLE destinations ADD COLUMN rating REAL DEFAULT 0")
            print("✅ Columna rating agregada a destinations")
        
        # Tabla bookings
        c.execute('''CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT DEFAULT 'pendiente',
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (destination_id) REFERENCES destinations (id)
        )''')
        
        # Agregar columnas a bookings
        c.execute("PRAGMA table_info(bookings)")
        booking_columns = [col[1] for col in c.fetchall()]
        if 'travel_date' not in booking_columns:
            c.execute("ALTER TABLE bookings ADD COLUMN travel_date DATE")
            print("✅ Columna travel_date agregada a bookings")
        if 'travelers' not in booking_columns:
            c.execute("ALTER TABLE bookings ADD COLUMN travelers INTEGER DEFAULT 1")
            print("✅ Columna travelers agregada a bookings")
        if 'total_price' not in booking_columns:
            c.execute("ALTER TABLE bookings ADD COLUMN total_price REAL")
            print("✅ Columna total_price agregada a bookings")
        if 'payment_status' not in booking_columns:
            c.execute("ALTER TABLE bookings ADD COLUMN payment_status TEXT DEFAULT 'pendiente'")
            print("✅ Columna payment_status agregada a bookings")
        
        # Tabla reviews
        c.execute('''CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (destination_id) REFERENCES destinations (id)
        )''')
        print("✅ Tabla reviews creada/verificada")
        
        # Tabla favorites
        c.execute('''CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            destination_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (destination_id) REFERENCES destinations (id),
            UNIQUE(user_id, destination_id)
        )''')
        print("✅ Tabla favorites creada/verificada")
        
        # Tabla promotions
        c.execute('''CREATE TABLE IF NOT EXISTS promotions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            discount_percent INTEGER DEFAULT 10,
            valid_until DATE,
            active INTEGER DEFAULT 1
        )''')
        print("✅ Tabla promotions creada/verificada")
        
        # Tabla newsletter
        c.execute('''CREATE TABLE IF NOT EXISTS newsletter (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        print("✅ Tabla newsletter creada/verificada")
        
        # Insertar admin por defecto
        c.execute("SELECT COUNT(*) FROM users WHERE email = 'admin@travelup.com'")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, ?)",
                     ('Administrador', 'admin@travelup.com', hash_password('admin123'), 1))
            print("✅ Usuario admin creado (admin@travelup.com / admin123)")
        
        # Insertar promoción de ejemplo
        c.execute("SELECT COUNT(*) FROM promotions")
        if c.fetchone()[0] == 0:
            future_date = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
            c.execute("INSERT INTO promotions (code, discount_percent, valid_until) VALUES (?, ?, ?)",
                     ('VIAJE10', 10, future_date))
            print("✅ Promoción VIAJE10 creada (10% de descuento)")
        
        # Insertar destinos de ejemplo si no existen
        c.execute("SELECT COUNT(*) FROM destinations")
        if c.fetchone()[0] == 0:
            sample_destinations = [
                ("Descubre el Mundo", "Explora los destinos más increíbles del planeta con Travel Up", 
                 "https://images.unsplash.com/photo-1469854523086-cc02fe5d8800", "Aventura", 1299, 4.5),
                ("Playas Paradisíacas", "Relájate en las playas más exóticas y cristalinas del mundo",
                 "https://images.unsplash.com/photo-1507525428034-b723cf961d3e", "Playa", 899, 4.8),
                ("Cultura y Aventura", "Sumérgete en culturas fascinantes y vive experiencias únicas",
                 "https://images.unsplash.com/photo-1467269204594-9661b134dd2b", "Cultural", 1499, 4.6),
                ("Naturaleza Salvaje", "Conecta con la naturaleza en los paisajes más impresionantes",
                 "https://images.unsplash.com/photo-1418065460487-3e41a6c84dc5", "Naturaleza", 1099, 4.7)
            ]
            c.executemany("INSERT INTO destinations (title, description, image_url, category, price, rating) VALUES (?,?,?,?,?,?)", 
                         sample_destinations)
            print("✅ 4 destinos de ejemplo creados")
        
        conn.commit()
        print("🎉 Base de datos inicializada correctamente!")

# ==================== FUNCIONES DE USUARIO ====================
def register_user(name, email, password):
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO users (name, email, password_hash) VALUES (?,?,?)",
                     (name, email, hash_password(password)))
        return True, "Usuario registrado"
    except sqlite3.IntegrityError:
        return False, "El email ya existe"

def verify_user(email, password):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name, password_hash, is_admin FROM users WHERE email = ?", (email,))
        user = c.fetchone()
    if user and user[2] == hash_password(password):
        return True, {"id": user[0], "name": user[1], "email": email, "is_admin": user[3] if len(user) > 3 else 0}
    return False, "Credenciales incorrectas"

def get_user_by_id(user_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name, email, is_admin FROM users WHERE id = ?", (user_id,))
        user = c.fetchone()
    if user:
        return {"id": user[0], "name": user[1], "email": user[2], "is_admin": user[3] if len(user) > 3 else 0}
    return None

def update_user_profile(user_id, name, email):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET name = ?, email = ? WHERE id = ?", (name, email, user_id))
        conn.commit()

def change_password(user_id, new_password):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new_password), user_id))
        conn.commit()

# ==================== FUNCIONES DE DESTINOS ====================
def get_all_destinations():
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, title, description, image_url, category, price, rating FROM destinations ORDER BY id DESC")
        return [{"id": r[0], "title": r[1], "description": r[2], "image_url": r[3], "category": r[4], "price": r[5], "rating": r[6]} for r in c.fetchall()]

def get_destination_by_id(dest_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, title, description, image_url, category, price, rating FROM destinations WHERE id = ?", (dest_id,))
        r = c.fetchone()
    if r:
        return {"id": r[0], "title": r[1], "description": r[2], "image_url": r[3], "category": r[4], "price": r[5], "rating": r[6]}
    return None

def add_destination(title, description, image_url, category, price):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO destinations (title, description, image_url, category, price) VALUES (?,?,?,?,?)",
                 (title, description, image_url, category, price))
        conn.commit()
        return c.lastrowid

def delete_destination(dest_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM bookings WHERE destination_id = ?", (dest_id,))
        c.execute("DELETE FROM favorites WHERE destination_id = ?", (dest_id,))
        c.execute("DELETE FROM reviews WHERE destination_id = ?", (dest_id,))
        c.execute("DELETE FROM destinations WHERE id = ?", (dest_id,))
        conn.commit()

# ==================== FUNCIONES DE RESERVAS ====================
def create_booking(user_id, destination_id, travel_date, travelers, total_price):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO bookings (user_id, destination_id, travel_date, travelers, total_price) VALUES (?,?,?,?,?)",
                 (user_id, destination_id, travel_date, travelers, total_price))
        conn.commit()
        return c.lastrowid

def get_user_bookings(user_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT b.id, d.title, d.image_url, b.travel_date, b.travelers, b.total_price, b.status, b.payment_status
            FROM bookings b
            JOIN destinations d ON b.destination_id = d.id
            WHERE b.user_id = ?
            ORDER BY b.booking_date DESC
        ''', (user_id,))
        return [{"id": r[0], "title": r[1], "image_url": r[2], "travel_date": r[3], "travelers": r[4], "total_price": r[5], "status": r[6], "payment_status": r[7]} for r in c.fetchall()]

def get_all_bookings():
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT b.id, u.name, u.email, d.title, b.travel_date, 
                   b.travelers, b.total_price, b.status, b.payment_status,
                   b.booking_date
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN destinations d ON b.destination_id = d.id
            ORDER BY b.booking_date DESC
        ''')
        rows = c.fetchall()
        return [{
            'id': r[0],
            'user_name': r[1],
            'user_email': r[2],
            'destination': r[3],
            'travel_date': r[4],
            'travelers': r[5],
            'total_price': r[6],
            'status': r[7],
            'payment_status': r[8],
            'booking_date': r[9]
        } for r in rows]

def update_booking_status(booking_id, status):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE bookings SET status = ? WHERE id = ?", (status, booking_id))
        conn.commit()

def update_payment_status(booking_id, payment_status):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE bookings SET payment_status = ? WHERE id = ?", (payment_status, booking_id))
        conn.commit()

# ==================== FUNCIONES DE COMENTARIOS ====================
def add_review(user_id, destination_id, rating, comment):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO reviews (user_id, destination_id, rating, comment) VALUES (?,?,?,?)",
                 (user_id, destination_id, rating, comment))
        c.execute("SELECT AVG(rating) FROM reviews WHERE destination_id = ?", (destination_id,))
        avg_rating = c.fetchone()[0] or 0
        c.execute("UPDATE destinations SET rating = ? WHERE id = ?", (round(avg_rating, 1), destination_id))
        conn.commit()

def get_reviews(destination_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT r.rating, r.comment, r.created_at, u.name
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            WHERE r.destination_id = ?
            ORDER BY r.created_at DESC
        ''', (destination_id,))
        return [{"rating": r[0], "comment": r[1], "date": r[2], "user": r[3]} for r in c.fetchall()]

# ==================== FUNCIONES DE FAVORITOS ====================
def add_favorite(user_id, destination_id):
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO favorites (user_id, destination_id) VALUES (?,?)", (user_id, destination_id))
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def remove_favorite(user_id, destination_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM favorites WHERE user_id = ? AND destination_id = ?", (user_id, destination_id))
        conn.commit()

def get_user_favorites(user_id):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute('''
            SELECT d.id, d.title, d.description, d.image_url, d.category, d.price
            FROM favorites f
            JOIN destinations d ON f.destination_id = d.id
            WHERE f.user_id = ?
        ''', (user_id,))
        return [{"id": r[0], "title": r[1], "description": r[2], "image_url": r[3], "category": r[4], "price": r[5]} for r in c.fetchall()]

# ==================== FUNCIONES DE PROMOCIONES ====================
def validate_promo_code(code, total_price):
    with get_db_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT discount_percent, valid_until FROM promotions WHERE code = ? AND active = 1", (code.upper(),))
        promo = c.fetchone()
    if promo:
        valid_until = datetime.strptime(promo[1], '%Y-%m-%d')
        if valid_until >= datetime.now():
            discount = total_price * (promo[0] / 100)
            return True, discount, promo[0]
    return False, 0, 0

# ==================== FUNCIONES DE NEWSLETTER ====================
def subscribe_newsletter(email):
    try:
        with get_db_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO newsletter (email) VALUES (?)", (email,))
            conn.commit()
        return True, "¡Suscrito exitosamente! Recibirás nuestras ofertas"
    except sqlite3.IntegrityError:
        return False, "Este email ya está suscrito"

# ==================== FUNCIONES DE ADMIN ====================
def get_admin_stats():
    with get_db_connection() as conn:
        c = conn.cursor()
        
        c.execute("SELECT COUNT(*) FROM users")
        total_users = c.fetchone()[0]
        
        c.execute("SELECT COUNT(*) FROM bookings")
        total_bookings = c.fetchone()[0]
        
        c.execute("SELECT SUM(total_price) FROM bookings WHERE payment_status = 'pagado'")
        total_revenue = c.fetchone()[0] or 0
        
        c.execute("SELECT COUNT(*) FROM destinations")
        total_destinations = c.fetchone()[0]
        
        return {
            'total_users': total_users,
            'total_bookings': total_bookings,
            'total_revenue': total_revenue,
            'total_destinations': total_destinations
        }
    