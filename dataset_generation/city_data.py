import pandas as pd

df = pd.read_csv('data/raw/Top_500_Indian_Cities.csv')

CITIES = df['name_of_city'].tolist()

CITY_STATE_MAP = dict(zip(df['name_of_city'], df['state_name']))
CITY_POPULATION = dict(zip(df['name_of_city'], df['population_total']))
CITY_LITERACY = dict(zip(df['name_of_city'], df['effective_literacy_rate_total']))
CITY_GRADUATES = dict(zip(df['name_of_city'], df['total_graduates']))
CITY_LOCATION = dict(zip(df['name_of_city'], df['location']))

print(f"✅ Loaded {len(CITIES)} Indian cities!")
print(f"   Sample cities: {CITIES[:10]}")

if __name__ == "__main__":
    print("\n📊 City Data Sample:")
    for city in CITIES[:10]:
        print(f"   - {city}: {CITY_STATE_MAP.get(city, 'Unknown')}, "
              f"Population: {CITY_POPULATION.get(city, 'N/A')}")