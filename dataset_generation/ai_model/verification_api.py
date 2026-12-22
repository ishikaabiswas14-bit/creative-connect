# ai_model/verification_api.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from db_config import DB_CONFIG

app = Flask(__name__)
CORS(app)


def get_db():
    return mysql.connector.connect(**DB_CONFIG)

@app.route('/verify/submit', methods=['POST'])
def submit_verification():
    """User submits verification documents"""
    try:
        data = request.get_json()
        conn = get_db()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO verifications (user_email, user_type, verification_type, document_url)
            VALUES (%s, %s, %s, %s)
        """, (data['email'], data['user_type'], data['verification_type'], data['document_url']))
        
        conn.commit()
        verification_id = cursor.lastrowid
        cursor.close()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'message': 'Verification submitted. Our team will review within 24 hours.',
            'verification_id': verification_id
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/verify/status/<email>', methods=['GET'])
def get_verification_status(email):
    """Check verification status"""
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM verifications WHERE user_email = %s ORDER BY created_at DESC
        """, (email,))
        verifications = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success', 'verifications': verifications})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/badges/<email>', methods=['GET'])
def get_badges(email):
    """Get user badges"""
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM badges WHERE user_email = %s", (email,))
        badges = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success', 'badges': badges})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

if __name__ == '__main__':
    print("🛡️ Verification API running on http://localhost:5004")
    app.run(debug=True, port=5004)