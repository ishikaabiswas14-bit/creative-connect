from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from db_config import DB_CONFIG

app = Flask(__name__)
CORS(app)

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/book', methods=['POST'])
def create_booking():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO bookings (artist_id, venue_name, event_date, event_type, amount, status)
            VALUES (%s, %s, %s, %s, %s, 'PENDING')
        """, (data.get('artist_id'), data.get('venue_name'), data.get('event_date'),
              data.get('event_type'), data.get('amount')))
        conn.commit()

        
        cursor.execute("""
           INSERT INTO notifications (user_email, title, message, type)
           VALUES (%s, %s, %s, 'BOOKING')
        """, (data.get('venue_name'), 'New Booking Created', 
        f'Your booking for {data.get("event_type")} on {data.get("event_date")} is pending.'))
        conn.commit()
        booking_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Booking request sent!', 'booking_id': booking_id})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/bookings/<user_id>', methods=['GET'])
def get_bookings(user_id):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        # Search for the user as either a Venue OR an Artist
        cursor.execute("""
            SELECT * FROM bookings 
            WHERE venue_name = %s OR artist_id = %s 
            ORDER BY created_at DESC
        """, (user_id, user_id))
        bookings = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'bookings': bookings})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/booking/<int:booking_id>/<status>', methods=['PUT'])
def update_booking_status(booking_id, status):
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("UPDATE bookings SET status = %s WHERE booking_id = %s", (status, booking_id))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': f'Booking {status}'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

# Add this to booking_api.py

@app.route('/message/send', methods=['POST'])
def send_message():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages (sender_email, receiver_email, booking_id, message_text)
            VALUES (%s, %s, %s, %s)
        """, (data['sender'], data['receiver'], data['booking_id'], data['text']))
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Message sent'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/message/history/<user1>/<user2>', methods=['GET'])
def get_messages(user1, user2):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        
        # Get messages between user1 and user2 (in both directions)
        cursor.execute("""
            SELECT * FROM messages 
            WHERE (sender_email = %s AND receiver_email = %s) 
               OR (sender_email = %s AND receiver_email = %s)
            ORDER BY created_at ASC
        """, (user1, user2, user2, user1))
        
        messages = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'messages': messages})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400    


@app.route('/wallet/deposit', methods=['POST'])
def deposit_to_escrow():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        # 1. Update booking status
        cursor.execute("UPDATE bookings SET status = 'FUNDS_HELD' WHERE booking_id = %s", (data['booking_id'],))
        
        # 2. Move money to escrow (pending_amount)
        cursor.execute("UPDATE wallets SET pending_amount = pending_amount + %s WHERE user_email = %s", (data['amount'], data['venue_email']))
        
        # 3. Log transaction
        cursor.execute("INSERT INTO transactions (booking_id, gross_amount, status) VALUES (%s, %s, 'COMPLETED')", (data['booking_id'], data['amount']))
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Funds securely held in escrow!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400  
@app.route('/negotiate/offer', methods=['POST'])
def make_offer():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        # Save the offer as a special message
        offer_text = f"OFFER: {data['price']}"
        cursor.execute("""
            INSERT INTO messages (sender_email, receiver_email, booking_id, message_text, message_type)
            VALUES (%s, %s, %s, %s, 'PRICE_OFFER')
        """, (data['sender'], data['receiver'], data['booking_id'], offer_text))
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Offer sent!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/negotiate/accept', methods=['POST'])
def accept_offer():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        # Force the price to be an integer
        new_price = int(data['new_price'])
        
        # 1. Update the Booking Price
        cursor.execute("""
            UPDATE bookings SET amount = %s, is_negotiated = TRUE WHERE booking_id = %s
        """, (new_price, data['booking_id']))
        
        # 2. Send an acceptance message
        cursor.execute("""
            INSERT INTO messages (sender_email, receiver_email, booking_id, message_text, message_type)
            VALUES (%s, %s, %s, %s, 'PRICE_ACCEPT')
        """, (data['sender'], data['receiver'], data['booking_id'], f"ACCEPTED: {new_price}"))
        
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Price agreed!'})
    except Exception as e:
        print(f"❌ ERROR: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/booking/<int:booking_id>/complete', methods=['PUT'])
def complete_booking(booking_id):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        
        # 1. Verify the booking exists and funds are held
        cursor.execute("SELECT * FROM bookings WHERE booking_id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking:
            return jsonify({'status': 'error', 'message': 'Booking not found'}), 404
        if booking['status'] != 'FUNDS_HELD':
            return jsonify({'status': 'error', 'message': 'Funds must be held before completing'}), 400
            
        amount = booking['amount']
        venue_email = booking['venue_name']
        artist_id = booking['artist_id']
        
        # 2. Update booking status to COMPLETED
        cursor.execute("UPDATE bookings SET status = 'COMPLETED' WHERE booking_id = %s", (booking_id,))
        
        # 3. Deduct from Venue's pending amount
        cursor.execute("UPDATE wallets SET pending_amount = pending_amount - %s WHERE user_email = %s", (amount, venue_email))
        
        # 4. Add to Artist's balance (we use artist_id as their wallet identifier for this demo)
        cursor.execute("SELECT * FROM wallets WHERE user_email = %s", (artist_id,))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO wallets (user_email, balance) VALUES (%s, %s)", (artist_id, amount))
        else:
            cursor.execute("UPDATE wallets SET balance = balance + %s WHERE user_email = %s", (amount, artist_id))
            
        # 5. Log the final transaction
        cursor.execute("INSERT INTO transactions (booking_id, gross_amount, status) VALUES (%s, %s, 'COMPLETED')", (booking_id, amount))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Funds successfully released to artist!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400    

@app.route('/favorite/toggle', methods=['POST'])
def toggle_favorite():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        
        # Check if already favorited
        cursor.execute("SELECT * FROM favorites WHERE user_email = %s AND artist_id = %s", 
                       (data['user_email'], data['artist_id']))
        existing = cursor.fetchone()
        
        if existing:
            # Remove from favorites
            cursor.execute("DELETE FROM favorites WHERE user_email = %s AND artist_id = %s", 
                           (data['user_email'], data['artist_id']))
            message = "Removed from favorites"
        else:
            # Add to favorites
            cursor.execute("INSERT INTO favorites (user_email, artist_id) VALUES (%s, %s)", 
                           (data['user_email'], data['artist_id']))
            message = "Added to favorites"
            
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': message})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/favorites/<user_email>', methods=['GET'])
def get_favorites(user_email):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        
        # Join with artists table to get full details
        cursor.execute("""
            SELECT a.* FROM favorites f 
            JOIN artists a ON f.artist_id = a.artist_id 
            WHERE f.user_email = %s
        """, (user_email,))
        
        favorites = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'favorites': favorites})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

if __name__ == '__main__':
    print("📅 Booking API running on http://localhost:5003")
    app.run(debug=True, port=5003, use_reloader=False)