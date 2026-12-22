from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
import hashlib
from db_config import DB_CONFIG

app = Flask(__name__)
CORS(app)


def get_db():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as err:
        print(f"❌ DB CONNECTION ERROR: {err}")
        raise

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

@app.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        email = data.get('email')
        password = hash_password(data.get('password'))
        role = data.get('role', 'venue')
        
        conn = get_db()
        cursor = conn.cursor()
        
        # Checking if user exists
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            return jsonify({'status': 'error', 'message': 'Email already registered'}), 400
        
        # Insert user
        cursor.execute(
            "INSERT INTO users (email, password, role) VALUES (%s, %s, %s)",
            (email, password, role)
        )
        conn.commit()
        
        # Creating wallet for this user
        cursor.execute("INSERT INTO wallets (user_email) VALUES (%s)", (email,))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Registration successful!', 'role': role})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = hash_password(data.get('password'))
        
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE email = %s AND password = %s",
            (email, password)
        )
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user:
            return jsonify({
                'status': 'success',
                'message': 'Login successful!',
                'user': {
                    'email': user['email'],
                    'role': user['role'],
                    'user_id': user['user_id']
                }
            })
        else:
            return jsonify({'status': 'error', 'message': 'Invalid credentials'}), 401
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/wallet/<email>', methods=['GET'])
def get_wallet(email):
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM wallets WHERE user_email = %s", (email,))
        wallet = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if wallet:
            return jsonify({'status': 'success', 'wallet': wallet})
        else:
            return jsonify({'status': 'error', 'message': 'Wallet not found'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

if __name__ == '__main__':
    print("🔐 Auth API running on http://localhost:5002")
    app.run(debug=True, port=5002, use_reloader=False)