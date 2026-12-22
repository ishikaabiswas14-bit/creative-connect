from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors
import mysql.connector
from pathlib import Path

app = Flask(__name__)
CORS(app)

from db_config import DB_CONFIG

# ADVANCED RECOMMENDER WITH FEATURE EXTRACTION
class AdvancedRecommender:
    def __init__(self):
        print("📊 Loading enriched artists from CSV...")
        DATA_DIR = Path(__file__).resolve().parent.parent / "data"
        self.artists_df = pd.read_csv(DATA_DIR / "artists_enriched.csv")
        print(f"✅ Loaded {len(self.artists_df)} artists")
        self._build_features()
        self.cluster_artists()

    def cluster_artists(self):
        print("🧠 Running K-Means Clustering on 10,000 artists...")
        X = self.artists_df[['price_min', 'experience_years']].fillna(0)
        kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
        self.artists_df['cluster'] = kmeans.fit_predict(X)
        
        centers = kmeans.cluster_centers_
        sorted_indices = centers[:, 0].argsort()
        labels = {sorted_indices[0]: 'Budget', sorted_indices[1]: 'Mid-Tier', sorted_indices[2]: 'Premium'}
        self.artists_df['tier'] = self.artists_df['cluster'].map(labels)
        
        print("✅ Clusters mapped successfully:")
        print(self.artists_df['tier'].value_counts())

    def _build_features(self):
        """Multi-dimensional feature extraction"""
        # 1. Text features
        self.artists_df['text_features'] = self.artists_df.apply(
            lambda x: f"{x['category']} {x['city']} {x['state']} {x['city_tier']}",
            axis=1
        )
        self.text_vectorizer = TfidfVectorizer(max_features=2000)
        self.text_matrix = self.text_vectorizer.fit_transform(
            self.artists_df['text_features']
        )
        
        # 2. Numerical features
        self.scaler = StandardScaler()
        numerical_cols = ['experience_years', 'price_min', 'price_max']
        self.numerical_matrix = self.scaler.fit_transform(
            self.artists_df[numerical_cols].fillna(0)
        )
        
        # 3. Combined
        self.combined_matrix = np.hstack([
            self.text_matrix.toarray(),
            self.numerical_matrix
        ])
        print(f"✅ Feature extraction: {self.combined_matrix.shape[1]} dimensions")
    
    
    def get_hybrid_recommendations(self, category, city, budget, venue_email, top_n=6):
        category = (category or '').strip().lower()
        city = (city or '').strip().lower()
        budget = float(budget or 0)

        df = self.artists_df

        # 1. Strict Category filter
        if category:
            cat_mask = df['category'].fillna('').astype(str).str.strip().str.lower() == category
            if cat_mask.any():
                df = df[cat_mask]

        if df.empty:
            return []

        # 2. City filter: restrict to requested city if matches exist in this category
        if city:
            city_mask = df['city'].fillna('').astype(str).str.strip().str.lower() == city
            if city_mask.any():
                df = df[city_mask]

        # 3. Budget filter: price_min <= budget
        if budget > 0:
            budget_mask = df['price_min'].fillna(0) <= budget
            if budget_mask.any():
                df = df[budget_mask]

        if df.empty:
            return []

        orig_indices = df.index.to_numpy()

        # 4. Content-Based scores (Text TF-IDF + Numerical)
        query_text = f"{category} {city}".strip()
        query_vec = self.text_vectorizer.transform([query_text])
        text_scores = cosine_similarity(query_vec, self.text_matrix[orig_indices]).flatten()

        query_num = self.scaler.transform(
            [[5, budget * 0.7 if budget > 0 else 1000, budget if budget > 0 else 2000]]
        )
        num_scores = cosine_similarity(query_num, self.numerical_matrix[orig_indices]).flatten()

        cb_scores = 0.75 * text_scores + 0.25 * num_scores

        # 5. Collaborative score (k-NN) only when venue has booking history
        cf_scores = np.zeros(len(df))

        if venue_email:
            try:
                conn = mysql.connector.connect(**DB_CONFIG)
                cursor = conn.cursor(dictionary=True)

                cursor.execute(
                    "SELECT artist_id FROM interactions WHERE venue_id = %s AND interaction_type = 'book'",
                    (venue_email,)
                )
                my_booked_artists = [row['artist_id'] for row in cursor.fetchall()]

                if my_booked_artists:
                    cursor.execute("SELECT venue_id, artist_id FROM interactions")
                    all_interactions = cursor.fetchall()

                    if all_interactions:
                        df_int = pd.DataFrame(all_interactions)
                        matrix = pd.crosstab(df_int['venue_id'], df_int['artist_id'])

                        if not matrix.empty:
                            knn = NearestNeighbors(n_neighbors=3, metric='cosine')
                            knn.fit(matrix.T)

                            for booked_id in my_booked_artists:
                                if booked_id in matrix.columns:
                                    idx = matrix.columns.get_loc(booked_id)
                                    distances, indices = knn.kneighbors([matrix.T.iloc[idx].values])
                                    for similar_idx in indices[0]:
                                        similar_artist_id = matrix.columns[similar_idx]
                                        cf_scores[df['artist_id'] == similar_artist_id] += 1.0

                    if cf_scores.max() > 0:
                        cf_scores = cf_scores / cf_scores.max()

                cursor.close()
                conn.close()
            except Exception as e:
                print(f"⚠️ CF Error: {e}. Falling back to Content-Based.")
                cf_scores = np.zeros(len(df))

        # 6. Hybrid combination — do not dilute when CF has no signal
        if cf_scores.max() > 0:
            final_scores = (0.7 * cb_scores) + (0.3 * cf_scores)
        else:
            final_scores = cb_scores

        # 7. Sort and return top N
        top_k = min(len(df), top_n * 3)
        indices = final_scores.argsort()[-top_k:][::-1]
        results = []

        for pos in indices:
            artist = df.iloc[pos]
            rating = artist['rating'] if pd.notna(artist['rating']) else 'No ratings yet'

            results.append({
                'artist_id': artist['artist_id'],
                'name': artist['name'],
                'category': artist['category'],
                'city': artist['city'],
                'experience': int(artist['experience_years']),
                'price_min': int(artist['price_min']),
                'price_max': int(artist['price_max']),
                'rating': rating,
                'total_bookings': int(artist['total_bookings']),
                'match_score': round(float(final_scores[pos]) * 100, 2),
                'is_new': pd.isna(artist['rating']),
                'tier': artist['tier']
            })

            if len(results) >= top_n:
                break

        return results

# Initialize the recommender
recommender = AdvancedRecommender()

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json()
        results = recommender.get_hybrid_recommendations(
            category=data.get('category', ''),
            city=data.get('city', ''),
            budget=int(data.get('budget', 1000)),
            venue_email=data.get('venue_email', ''),
            top_n=int(data.get('top_n', 6))
        )
        return jsonify({'status': 'success', 'count': len(results), 'recommendations': results})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'API is running!', 'artists_loaded': len(recommender.artists_df)})

if __name__ == '__main__':
    print("🚀 Advanced AI API on http://localhost:5001")
    app.run(debug=True, port=5001, use_reloader=False )