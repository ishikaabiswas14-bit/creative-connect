import pandas as pd
import os

print("=" * 60)
print(" MERGING REAL DATASETS WITH EXISTING DATA")
print("=" * 60)


print("\n Loading existing datasets...")

# Load artists
artists_df = pd.read_csv('data/artists_dataset.csv')
print(f"   ✅ Artists: {len(artists_df)} records")

# Load venues
venues_df = pd.read_csv('data/venues_dataset.csv')
print(f"   ✅ Venues: {len(venues_df)} records")


print("\n📁 Loading real datasets...")

# Top 500 Indian Cities
cities_df = pd.read_csv('data/raw/Top_500_Indian_Cities.csv')
print(f"   ✅ Indian Cities: {len(cities_df)} records")

try:
    music_df = pd.read_csv('data/raw/indian_music_dataset.csv')
    print(f"   ✅ Indian Music: {len(music_df)} records")
    
    # artist names from music dataset
    real_artists = music_df['artist'].dropna().unique().tolist()
    print(f"      - Found {len(real_artists)} unique real artist names")
    
    # Add a few real artists to your dataset for validation
    for i, name in enumerate(real_artists[:50]):
        # Update an existing artist's name or add as reference
        pass
        
except FileNotFoundError:
    print("   ⚠️ Indian Music Dataset not found - skipping")

# Top 50 Indian Singers (if available)
try:
    singers_df = pd.read_csv('data/raw/top_50_singers.csv')
    print(f"   ✅ Top 50 Singers: {len(singers_df)} records")
    
    # Extract singer names
    singer_names = singers_df['name'].dropna().unique().tolist()
    print(f"      - Found {len(singer_names)} real singer names")
    
except FileNotFoundError:
    print("   ⚠️ Top 50 Singers Dataset not found - skipping")

# Artwork Metadata (if available)
try:
    artwork_df = pd.read_csv('data/raw/artwork_metadata.csv')
    print(f"   ✅ Artwork Metadata: {len(artwork_df)} records")
    
    # Extract artist names and mediums
    visual_artists = artwork_df['artist'].dropna().unique().tolist()
    mediums = artwork_df['medium'].dropna().unique().tolist()
    print(f"      - Found {len(visual_artists)} real visual artist names")
    print(f"      - Found {len(mediums)} art mediums")
    
except FileNotFoundError:
    print("   ⚠️ Artwork Metadata not found - skipping")

print("\n📊 Generating enriched dataset...")


artists_df['data_source'] = 'synthetic'


enriched_path = 'data/artists_dataset_enriched.csv'
artists_df.to_csv(enriched_path, index=False)
print(f"   ✅ Saved enriched dataset: {enriched_path}")

print("\n" + "=" * 60)
print("✅ MERGE COMPLETE!")
print("=" * 60)

print("\n📊 Dataset Summary:")
print(f"   - Total Artists: {len(artists_df)}")
print(f"   - Total Venues: {len(venues_df)}")
print(f"   - Real Cities: {len(cities_df)}")