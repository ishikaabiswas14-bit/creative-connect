# ai_model/revenue_api.py

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from db_config import DB_CONFIG

app = Flask(__name__)
CORS(app)
# Business Config
PLATFORM_FEE_PERCENT = 8.0        # 8% commission
PAYMENT_GATEWAY_PERCENT = 2.0     # 2% Razorpay/Stripe
GST_PERCENT = 18.0                # 18% GST on platform fee

def calculate_revenue(gross_amount):
    """Calculate revenue split"""
    platform_fee = gross_amount * (PLATFORM_FEE_PERCENT / 100)
    gateway_fee = gross_amount * (PAYMENT_GATEWAY_PERCENT / 100)
    gst_on_fee = platform_fee * (GST_PERCENT / 100)
    net_revenue = platform_fee - gst_on_fee
    artist_amount = gross_amount - platform_fee - gateway_fee
    
    return {
        'gross_amount': round(gross_amount, 2),
        'platform_fee': round(platform_fee, 2),
        'payment_gateway_fee': round(gateway_fee, 2),
        'gst_on_platform_fee': round(gst_on_fee, 2),
        'net_revenue': round(net_revenue, 2),
        'artist_amount': round(artist_amount, 2)
    }

@app.route('/revenue/calculate', methods=['POST'])
def calculate():
    """Calculate revenue for a booking amount"""
    data = request.get_json()
    gross = float(data['amount'])
    result = calculate_revenue(gross)
    return jsonify({'status': 'success', 'breakdown': result})

@app.route('/revenue/projection', methods=['GET'])
def projection():
    """Business projection"""
    # Example: 1000 bookings/month at avg ₹5000
    bookings_per_month = 1000
    avg_booking = 5000
    
    monthly_gross = bookings_per_month * avg_booking
    monthly = calculate_revenue(monthly_gross)
    
    return jsonify({
        'status': 'success',
        'scenario': '1,000 bookings/month at ₹5,000 average',
        'monthly': {
            'gross_volume': monthly_gross,
            'platform_revenue': monthly['net_revenue'],
            'artist_payout': monthly['artist_amount']
        },
        'yearly': {
            'gross_volume': monthly_gross * 12,
            'platform_revenue': monthly['net_revenue'] * 12,
            'artist_payout': monthly['artist_amount'] * 12
        },
        'subscriptions': {
            'pro_artists': {'count': 500, 'price': 499, 'monthly': 500 * 499},
            'business_venues': {'count': 100, 'price': 2999, 'monthly': 100 * 2999}
        }
    })

if __name__ == '__main__':
    print("💰 Revenue API running on http://localhost:5005")
    app.run(debug=True, port=5005)