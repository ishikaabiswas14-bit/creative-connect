from faker import Faker
import random
import pandas as pd
from config import VENUE_TYPES, CITIES, GENRES, PRICE_RANGES

fake = Faker('en_IN')

def generate_venue(venue_id):
    venue_type = random.choice(VENUE_TYPES)
    city = random.choice(CITIES)
    price_min, price_max = PRICE_RANGES[city]
    
    return {
        'venue_id': f'V{venue_id:04d}',
        'name': fake.company(),
        'type': venue_type,
        'city': city,
        'capacity': random.randint(50, 500),
        'budget_min': price_min - 50,
        'budget_max': price_max + 100,
        'preferred_genre': random.choice(GENRES),
        'rating': round(random.uniform(3.5, 5.0), 1)
    }

def generate_venues(count=5000):
    print(f"🏢 Generating {count} venues...")
    venues = [generate_venue(i+1) for i in range(count)]
    df = pd.DataFrame(venues)
    df.to_csv('data/venues_dataset.csv', index=False)
    print(f"✅ Generated {len(venues)} venues!")
    return df

if __name__ == "__main__":
    generate_venues(5000)