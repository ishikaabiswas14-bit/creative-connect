import pandas as pd
import random
from datetime import datetime, timedelta

# Load artists and venues
artists = pd.read_csv('data/artists_dataset.csv')
venues = pd.read_csv('data/venues_dataset.csv')

interactions = []
interaction_id = 1

# Simulate 100,000 interactions
for _ in range(100000):
    venue = venues.sample(1).iloc[0]
    artist = artists.sample(1).iloc[0]
    
    # Random interaction type
    interaction_type = random.choices(
        ['view', 'click', 'bookmark', 'book', 'cancel'],
        weights=[70, 15, 10, 4, 1]  # 70% views, 4% bookings
    )[0]
    
    interactions.append({
        'interaction_id': interaction_id,
        'venue_id': venue['venue_id'],
        'artist_id': artist['artist_id'],
        'interaction_type': interaction_type,
        'timestamp': datetime.now() - timedelta(days=random.randint(1, 365)),
        'session_id': f'S{random.randint(1, 50000):05d}'
    })
    interaction_id += 1

df = pd.DataFrame(interactions)
df.to_csv('data/interactions.csv', index=False)

print(f"✅ Generated {len(df)} interactions")
print(df['interaction_type'].value_counts())