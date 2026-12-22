# dataset_generation/generate_artists_enriched.py

import pandas as pd
import random
from faker import Faker

fake = Faker('en_IN')

# Load real city data
cities_df = pd.read_csv('data/raw/Top_500_Indian_Cities.csv')

# Create lookup dictionaries
CITY_INFO = {}
for _, row in cities_df.iterrows():
    CITY_INFO[row['name_of_city']] = {
        'state': row['state_name'],
        'population': row['population_total'],
        'literacy': row['effective_literacy_rate_total'],
        'graduates': row['total_graduates'],
        'sex_ratio': row['sex_ratio']
    }

def generate_artist(artist_id):
    # Pick a real city
    city = random.choice(list(CITY_INFO.keys()))
    city_info = CITY_INFO[city]
    
    # Tier cities by population
    if city_info['population'] > 5000000:
        tier = 'Tier 1'  # Mumbai, Delhi, Bangalore
        price_multiplier = 2.0
    elif city_info['population'] > 1000000:
        tier = 'Tier 2'  # Jaipur, Lucknow
        price_multiplier = 1.4
    else:
        tier = 'Tier 3'  # Smaller cities
        price_multiplier = 1.0
    
    base_price = random.randint(200, 800)
    
    return {
        'artist_id': f'A{artist_id:05d}',
        'name': fake.name(),
        'category': random.choice(['Singer', 'DJ', 'Dancer', 'Photographer', 'Painter', 'Makeup Artist', 'Chef']),
        'city': city,
        'state': city_info['state'],
        'city_tier': tier,
        'city_population': city_info['population'],
        'city_literacy': city_info['literacy'],
        'city_graduates': city_info['graduates'],
        'experience_years': random.randint(1, 25),
        'price_min': int(base_price * price_multiplier),
        'price_max': int(base_price * price_multiplier * 3),
        'rating': None if random.random() < 0.3 else round(random.uniform(3.0, 5.0), 1),
        'total_bookings': 0 if random.random() < 0.3 else random.randint(5, 200),
        'is_active': True,
        'data_source': 'synthetic_v2',
        'created_at': pd.Timestamp.now()
    }

# Generate 10,000 enriched artists
artists = [generate_artist(i+1) for i in range(10000)]
df = pd.DataFrame(artists)
df.to_csv('data/artists_enriched.csv', index=False)

print(f"✅ Generated {len(df)} enriched artists")
print(f"   Cities: {df['city'].nunique()}")
print(f"   Tier 1: {len(df[df['city_tier'] == 'Tier 1'])}")
print(f"   Tier 2: {len(df[df['city_tier'] == 'Tier 2'])}")
print(f"   Tier 3: {len(df[df['city_tier'] == 'Tier 3'])}")