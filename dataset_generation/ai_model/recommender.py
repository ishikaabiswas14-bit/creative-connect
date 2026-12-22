import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
from pathlib import Path

class ArtistRecommender:
    def __init__(self):
        data_path = Path(__file__).resolve().parent.parent / "data" / "artists_dataset.csv"
        self.artists_df = pd.read_csv(data_path)
        self.vectorizer = TfidfVectorizer()
        self._build_features()
    
    def _build_features(self):
        
        self.artists_df['combined'] = self.artists_df.apply(
            lambda x: f"{x['category']} {x['specialization']} {x['city']} {x['experience_years']}",
            axis=1
        )
        self.feature_matrix = self.vectorizer.fit_transform(self.artists_df['combined'])
    
    def recommend(self, category, city, budget=1000, top_n=5):
        
        dummy_text = f"{category} {city}"
        dummy_vector = self.vectorizer.transform([dummy_text])
        
        scores = cosine_similarity(dummy_vector, self.feature_matrix).flatten()
        
        indices = scores.argsort()[-top_n*2:][::-1] 
        
        results = []
        for idx in indices:
            artist = self.artists_df.iloc[idx]
            
            if artist['price_min'] > budget:
                continue
            
            rating = artist['rating']
            if pd.isna(rating):
                rating = 'No ratings yet'
            
            results.append({
                'name': artist['name'],
                'category': artist['category'],
                'specialization': artist['specialization'],
                'city': artist['city'],
                'experience': int(artist['experience_years']),
                'price_min': int(artist['price_min']),
                'price_max': int(artist['price_max']),
                'rating': rating,
                'total_bookings': int(artist['total_bookings']),
                'match_score': round(scores[idx] * 100, 2),
                'is_new': pd.isna(artist['rating'])
            })
            
            if len(results) >= top_n:
                break
        
        return results

if __name__ == "__main__":
    print("🚀 Testing AI Recommendation Model...")
    print("-" * 60)
    
    rec = ArtistRecommender()
    
    test_cases = [
        {'category': 'Singer', 'city': 'Mumbai', 'budget': 800},
        {'category': 'DJ', 'city': 'Bangalore', 'budget': 600},
        {'category': 'Photographer', 'city': 'Delhi', 'budget': 1000}
    ]
    
    for test in test_cases:
        print(f"\n🎯 Recommendations for {test['category']} in {test['city']} (Budget: ₹{test['budget']})")
        print("-" * 50)
        
        results = rec.recommend(**test)
        
        for i, artist in enumerate(results, 1):
            new_badge = "🆕 NEW!" if artist['is_new'] else "⭐ Established"
            print(f"{i}. {artist['name']} - {artist['category']} ({artist['specialization']})")
            print(f"   📍 {artist['city']} | ⭐ {artist['rating']} | 💰 ₹{artist['price_min']}-{artist['price_max']}")
            print(f"   🎯 Match: {artist['match_score']}% | {new_badge}")
            print(f"   📊 Experience: {artist['experience']} years | Bookings: {artist['total_bookings']}")
            print()