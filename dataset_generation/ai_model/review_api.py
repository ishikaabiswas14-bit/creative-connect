# ai_model/review_api.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from db_config import DB_CONFIG

app = Flask(__name__)
CORS(app)

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/review', methods=['POST'])
def add_review():
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO reviews (booking_id, artist_id, reviewer_email, rating, comment)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['booking_id'], data['artist_id'], data['reviewer_email'], 
              data['rating'], data.get('comment', '')))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'status': 'success', 'message': 'Review added!'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/reviews/<artist_id>', methods=['GET'])
def get_reviews(artist_id):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM reviews WHERE artist_id = %s ORDER BY created_at DESC
        """, (artist_id,))
        reviews = cursor.fetchall()
        
        # Calculate average
        cursor.execute("SELECT AVG(rating) as avg_rating FROM reviews WHERE artist_id = %s", (artist_id,))
        avg = cursor.fetchone()
        
        cursor.close()
        conn.close()
        return jsonify({
            'status': 'success',
            'reviews': reviews,
            'average_rating': float(avg['avg_rating']) if avg['avg_rating'] else 0,
            'total_reviews': len(reviews)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

if __name__ == '__main__':
    print("⭐ Review API running on http://localhost:5006")
    app.run(debug=True, port=5006)