from flask import Flask, request, jsonify
from flask_cors import CORS
from recommender import ArtistRecommender

app = Flask(__name__)
CORS(app)

recommender = ArtistRecommender()

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'API is running!'})

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()
        results = recommender.recommend(
            category=data.get('category', ''),
            city=data.get('city', ''),
            budget=data.get('budget', 1000),
            top_n=data.get('top_n', 5)
        )
        return jsonify({'status': 'success', 'count': len(results), 'recommendations': results})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/artists', methods=['GET'])
def get_artists():
    artists = recommender.artists_df.head(100).to_dict('records')
    return jsonify({'status': 'success', 'count': len(artists), 'artists': artists})

if __name__ == '__main__':
    app.run(debug=True, port=5001)