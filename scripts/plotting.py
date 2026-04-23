import pandas as pd
import plotly.express as px

print("1. Loading Data...")
results_df = pd.read_csv(r'__') #results.csv path
cities_df = pd.read_csv(r'__', encoding='utf-8-sig') #cities_data.csv path

print("2. Merging Coordinates...")
# --- UNIVERSAL STATE TRANSLATOR ---
state_mapping = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA",
    "colorado": "CO", "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA",
    "hawaii": "HI", "idaho": "ID", "illinois": "IL", "indiana": "IN", "iowa": "IA",
    "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS", "missouri": "MO",
    "montana": "MT", "nebraska": "NE", "nevada": "NV", "new hampshire": "NH", "new jersey": "NJ",
    "new mexico": "NM", "new york": "NY", "north carolina": "NC", "north dakota": "ND", "ohio": "OH",
    "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA", "rhode island": "RI", "south carolina": "SC",
    "south dakota": "SD", "tennessee": "TN", "texas": "TX", "utah": "UT", "vermont": "VT",
    "virginia": "VA", "washington": "WA", "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
    "district of columbia": "DC"
}

def standardize_state(val):
    if pd.isna(val): return ""
    v = str(val).strip().lower()
    return v.upper() if len(v) == 2 else state_mapping.get(v, v.upper())

cities_df['State_Code'] = cities_df['State'].apply(standardize_state)

results_df['Clean_City'] = results_df['City'].str.lower().str.strip()
cities_df['Clean_City'] = cities_df['City'].str.lower().str.strip()
cities_df = cities_df.drop_duplicates(subset=['Clean_City', 'State_Code'])

map_df = pd.merge(
    results_df, 
    cities_df[['Clean_City', 'State_Code', 'Latitude', 'Longitude']], 
    left_on=['Clean_City', 'State'], 
    right_on=['Clean_City', 'State_Code'], 
    how='inner'
)

print(f"   Matched {len(map_df)} out of {len(results_df)} DMAs for mapping.")

print("3. Generating the Interactive Heatmap...")
fig = px.density_mapbox(
    map_df,
    lat='Latitude',
    lon='Longitude',
    z='Search_Volume',                
    radius=28,                         
    center=dict(lat=38.0, lon=-95.0),  
    zoom=3.5,
    mapbox_style="carto-darkmatter",   
    hover_name="DMA",
    hover_data={'Latitude': False, 'Longitude': False, 'Search_Volume': True, 'Distance_to_Center_km': True},
    title="Eclipse 'Eyes Hurt' Search Volume Heatmap",
    color_continuous_scale="inferno" 
)

fig.update_layout(margin={"r":0,"t":40,"l":0,"b":0})

# Save to an interactive HTML file
html_file = "heatMap.html"
fig.write_html(html_file)

print(f"\nSUCCESS! Map saved as '{html_file}'.")