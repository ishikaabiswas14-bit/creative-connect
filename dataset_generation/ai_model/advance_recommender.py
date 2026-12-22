import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import pickle

class AdvancedRecommender:
    def __init__(self):
        # Load enriched artists
        self.artists_df = pd.read_csv('../data/artists_enriched.csv')
        
        # Build multi-dimensional feature vector
        self._build_features()
        
    def _build_features(self):
        """Create rich feature representation"""
        
        # 1. Text features (category, specialization, city)
        self.artists_df['text_features'] = self.artists_df.apply(
            lambda x: f"{x['category']} {x['city']} {x['state']} {x['city_tier']}",
            axis=1
        )
        self.text_vectorizer = TfidfVectorizer(max_features=100)
        self.text_matrix = self.text_vectorizer.fit_transform(
            self.artists_df['text_features']
        )
        
        # 2. Numerical features (experience, price, rating)
        self.scaler = StandardScaler()
        numerical_cols = ['experience_years', 'price_min', 'price_max']
        self.numerical_matrix = self.scaler.fit_transform(
            self.artists_df[numerical_cols].fillna(0)
        )
        
        # 3. Combined feature matrix
        self.combined_matrix = np.hstack([
            self.text_matrix.toarray(),
            self.numerical_matrix
        ])
        
        print(f"✅ Feature extraction complete")
        print(f"   Text features: {self.text_matrix.shape[1]}")
        print(f"   Numerical features: {self.numerical_matrix.shape[1]}")
        print(f"   Total: {self.combined_matrix.shape[1]}")
    
    def save_model(self, path='models/recommender_v2.pkl'):
        """Save model for production"""
        import os
        os.makedirs('models', exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump({
                'text_vectorizer': self.text_vectorizer,
                'scaler': self.scaler,
                'combined_matrix': self.combined_matrix,
                'artists_df': self.artists_df
            }, f)
        print(f"✅ Model saved: {path}")

if __name__ == "__main__":
    rec = AdvancedRecommender()
    rec.save_model()