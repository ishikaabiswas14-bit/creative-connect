import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


df = pd.read_csv('../data/artists_enriched.csv')


# MODEL 1: POPULARITY-BASED (Baseline)

def popularity_recommend(category, city, budget):
    
    filtered = df[(df['category'] == category) & 
                  (df['city'].str.contains(city, case=False, na=False)) & 
                  (df['price_min'] <= budget)].copy()
    
    
    filtered['rating_temp'] = filtered['rating'].fillna(0)
    filtered = filtered.sort_values(by='rating_temp', ascending=False)
    return filtered.head(5)


# MODEL 2: CONTENT-BASED (Your Model)

def content_based_recommend(category, city, budget):
    # Create text features (Removed 'specialization' since it's not in the CSV)
    df['combined'] = df['category'] + " " + df['city'] + " " + df['state'] + " " + df['city_tier']
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(df['combined'])
    
    # Query vector
    query = vectorizer.transform([f"{category} {city}"])
    scores = cosine_similarity(query, matrix).flatten()
    
    # Add scores to dataframe
    df['match_score'] = scores
    filtered = df[(df['price_min'] <= budget)]
    
    # Sort by match score
    filtered = filtered.sort_values(by='match_score', ascending=False)
    return filtered.head(5)


# TEST & COMPARE

print("🔍 TESTING: Singer in Mumbai under ₹800\n")

print("--- ❌ MODEL 1: Popularity-Based (Baseline) ---")
pop_results = popularity_recommend('Singer', 'Mumbai', 800)
if pop_results.empty:
    print("No results found.")
for _, row in pop_results.iterrows():
    rating = row['rating'] if pd.notna(row['rating']) else "New Artist"
    print(f"{row['name']} | Rating: {rating} | Bookings: {row['total_bookings']}")

print("\n--- ✅ MODEL 2: Content-Based (Ours) ---")
cb_results = content_based_recommend('Singer', 'Mumbai', 800)
for _, row in cb_results.iterrows():
    rating = row['rating'] if pd.notna(row['rating']) else "New Artist (Cold-Start)"
    print(f"{row['name']} | Match: {row['match_score']*100:.1f}% | Rating: {rating}")