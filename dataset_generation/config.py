import pandas as pd

df = pd.read_csv('data/raw/Top_500_Indian_Cities.csv')

CITIES = df['name_of_city'].tolist()

GENRES = [
    'Pop', 'Rock', 'Jazz', 'EDM', 'Classical',
    'Hip-Hop', 'RnB', 'Folk', 'Blues', 'Reggae'
]

SPECIALIZATIONS = {
    'Singer': ['Vocal Jazz', 'Bollywood', 'Classical', 'Pop', 'Rock'],
    'DJ': ['EDM', 'House', 'Techno', 'Hip-Hop', 'Wedding'],
    'Dancer': ['Classical', 'Contemporary', 'Hip-Hop', 'Bollywood', 'Salsa'],
    'Painter': ['Portrait', 'Landscape', 'Abstract', 'Mural', 'Live Wedding'],
    'Photographer': ['Wedding', 'Portrait', 'Event', 'Fashion', 'Product'],
    'Chef': ['Private', 'Live Cooking', 'Pastry', 'Bakery'],
    'Makeup Artist': ['Bridal', 'SFX', 'Fashion', 'Editorial'],
    'Mehndi Artist': ['Bridal', 'Contemporary', 'Traditional']
}

VENUE_TYPES = ['Hotel', 'Restaurant', 'Event Venue', 'Wedding Hall', 'Corporate Space', 'Nightclub']

def generate_price_ranges(df):
    ranges = {}
    for _, row in df.iterrows():
        city = row['name_of_city']
        pop = row['population_total']
        base_min = 100 + (pop / 1000000) * 20
        base_max = 400 + (pop / 1000000) * 40
        ranges[city] = (int(base_min), int(base_max))
    return ranges

PRICE_RANGES = generate_price_ranges(df)

print(f"✅ Loaded {len(CITIES)} Indian cities!")
print(f"   Sample: {CITIES[:10]}")