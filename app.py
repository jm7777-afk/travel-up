from flask import Flask, request, jsonify, render_template, session, redirect
from database import *
import os
from datetime import datetime
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'travelup-secret-key-2025'

with app.app_context():
    init_db()

# ==================== PÁGINAS PRINCIPALES ====================
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/')
    user = get_user_by_id(session['user_id'])
    bookings = get_user_bookings(session['user_id'])
    favorites = get_user_favorites(session['user_id'])
    return render_template('profile.html', user=user, bookings=bookings, favorites=favorites)

@app.route('/admin')
def admin_panel():
    if 'user_id' not in session:
        return redirect('/')
    user = get_user_by_id(session['user_id'])
    if not user or not user.get('is_admin', 0):
        return redirect('/')
    return render_template('admin.html')

# ==================== PÁGINAS LEGALES ====================
@app.route('/privacy')
def privacy():
    return render_template('privacy.html')

@app.route('/terms')
def terms():
    return render_template('terms.html')

@app.route('/cookies')
def cookies():
    return render_template('cookies.html')

# ==================== API - USUARIOS ====================
@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    success, msg = register_user(data.get('name'), data.get('email'), data.get('password'))
    return jsonify({'success': success, 'message': msg}), 200 if success else 400

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    success, result = verify_user(data.get('email'), data.get('password'))
    if success:
        session['user_id'] = result['id']
        session['user_name'] = result['name']
        session['is_admin'] = result.get('is_admin', 0)
        return jsonify({'success': True, 'message': 'Login exitoso', 'user': result['name'], 'is_admin': result.get('is_admin', 0)})
    return jsonify({'success': False, 'message': result}), 401

@app.route('/api/logout')
def logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/user')
def get_user():
    if 'user_id' in session:
        user = get_user_by_id(session['user_id'])
        return jsonify({'success': True, 'user': user})
    return jsonify({'success': False}), 401

@app.route('/api/user/update', methods=['PUT'])
def update_user():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data = request.get_json()
    update_user_profile(session['user_id'], data.get('name'), data.get('email'))
    return jsonify({'success': True})

@app.route('/api/user/password', methods=['PUT'])
def update_password():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data = request.get_json()
    change_password(session['user_id'], data.get('password'))
    return jsonify({'success': True})

# ==================== API - DESTINOS ====================
@app.route('/api/destinations')
def get_destinations():
    return jsonify(get_all_destinations())

@app.route('/api/destinations/<int:dest_id>')
def destination_detail(dest_id):
    dest = get_destination_by_id(dest_id)
    reviews = get_reviews(dest_id)
    return jsonify({'destination': dest, 'reviews': reviews})

# ==================== API - RESERVAS ====================
@app.route('/api/book', methods=['POST'])
def book():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Debes iniciar sesión'}), 401
    data = request.get_json()
    dest = get_destination_by_id(data['destination_id'])
    total_price = dest['price'] * data.get('travelers', 1)
    
    # Aplicar código promocional si existe
    promo_code = data.get('promo_code')
    if promo_code:
        valid, discount, percent = validate_promo_code(promo_code, total_price)
        if valid:
            total_price -= discount
    
    booking_id = create_booking(
        session['user_id'], 
        data['destination_id'],
        data.get('travel_date'),
        data.get('travelers', 1),
        total_price
    )
    return jsonify({'success': True, 'booking_id': booking_id, 'total_price': total_price})

@app.route('/api/my-bookings')
def my_bookings():
    if 'user_id' not in session:
        return jsonify([])
    return jsonify(get_user_bookings(session['user_id']))

# ==================== API - COMENTARIOS ====================
@app.route('/api/reviews', methods=['POST'])
def add_review_api():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data = request.get_json()
    add_review(session['user_id'], data['destination_id'], data['rating'], data.get('comment', ''))
    return jsonify({'success': True})

@app.route('/api/reviews/<int:destination_id>')
def get_reviews_api(destination_id):
    return jsonify(get_reviews(destination_id))

# ==================== API - FAVORITOS ====================
@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    if 'user_id' not in session:
        return jsonify([])
    return jsonify(get_user_favorites(session['user_id']))

@app.route('/api/favorites', methods=['POST'])
def add_favorite_api():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data = request.get_json()
    success = add_favorite(session['user_id'], data['destination_id'])
    return jsonify({'success': success})

@app.route('/api/favorites', methods=['DELETE'])
def remove_favorite_api():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    data = request.get_json()
    remove_favorite(session['user_id'], data['destination_id'])
    return jsonify({'success': True})

# ==================== API - PROMOCIONES ====================
@app.route('/api/validate-promo', methods=['POST'])
def validate_promo():
    data = request.get_json()
    valid, discount, percent = validate_promo_code(data['code'], data['total'])
    return jsonify({'valid': valid, 'discount': discount, 'percent': percent})

# ==================== API - NEWSLETTER ====================
@app.route('/api/subscribe', methods=['POST'])
def subscribe():
    data = request.get_json()
    success, message = subscribe_newsletter(data['email'])
    return jsonify({'success': success, 'message': message})

# ==================== API - ADMIN (TODAS LAS RUTAS) ====================
@app.route('/api/admin/stats')
def admin_stats():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    return jsonify(get_admin_stats())

@app.route('/api/admin/bookings')
def admin_bookings():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    return jsonify(get_all_bookings())

@app.route('/api/admin/bookings/<int:booking_id>', methods=['PUT'])
def admin_update_booking(booking_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    data = request.get_json()
    if 'status' in data:
        update_booking_status(booking_id, data['status'])
    if 'payment_status' in data:
        update_payment_status(booking_id, data['payment_status'])
    return jsonify({'success': True})

@app.route('/api/admin/destinations', methods=['POST'])
def admin_add_destination():
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    data = request.get_json()
    dest_id = add_destination(
        data['title'], 
        data['description'], 
        data['image_url'], 
        data['category'], 
        data['price']
    )
    return jsonify({'success': True, 'id': dest_id})

@app.route('/api/admin/destinations/<int:dest_id>', methods=['DELETE'])
def admin_delete_destination(dest_id):
    if 'user_id' not in session or not session.get('is_admin'):
        return jsonify({'success': False}), 401
    delete_destination(dest_id)
    return jsonify({'success': True})

#if __name__ == '__main__':
    #app.run(debug=True, port=5000)
if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
