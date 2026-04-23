import pandas as pd
import re
from difflib import get_close_matches

print("1. Loading Nationwide DMA Data...")
#use geoMap.csv
trends_df = pd.read_csv('__') #relative path
trends_df.columns = trends_df.columns.str.strip()

trends_df['Search_Volume'] = trends_df['Search_Volume'].astype(str).str.replace('<1', '0')
trends_df['Search_Volume'] = pd.to_numeric(trends_df['Search_Volume'], errors='coerce').fillna(0)

print("2. Parsing DMAs to extract Primary City & State...")
parsed_dmas = []
for _, row in trends_df.iterrows():
    dma_raw = str(row['DMA'])
    vol = row['Search_Volume']
    
    states = re.findall(r'\b[A-Z]{2}\b', dma_raw)
    city_part = re.split(r'[-,\(]', dma_raw)[0].strip()
    
    for st in states:
        if city_part.endswith(" " + st):
            city_part = city_part[:-(len(st)+1)].strip()
            
    parsed_dmas.append({
        'DMA': dma_raw, 
        'Primary_City': city_part.lower(), 
        'States': states, 
        'Search_Volume': vol
    })

print("3. Loading Physics Distance Data...")
dist_df = pd.read_csv('center_distance_by_city.csv')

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

dist_df['Standard_State'] = dist_df['State'].apply(standardize_state)
dist_df['Clean_City'] = dist_df['City'].str.lower().str.strip()
physics_cities = dist_df['Clean_City'].tolist()

print("4. Executing Aggressive Spatial Merge...")
matched_rows = []

for dma in parsed_dmas:
    target_city = dma['Primary_City']
    target_states = dma['States']
    
    matches = dist_df[dist_df['Clean_City'] == target_city]
    
    if matches.empty:
        fuzzy = get_close_matches(target_city, physics_cities, n=1, cutoff=0.7)
        if fuzzy:
            matches = dist_df[dist_df['Clean_City'] == fuzzy[0]]
            
    if not matches.empty and target_states:
        for state_code in target_states:
            state_matches = matches[matches['Standard_State'] == state_code]
            if not state_matches.empty:
                best_match = state_matches.iloc[0]
                matched_rows.append({
                    'DMA': dma['DMA'],
                    'City': best_match['City'],
                    'State': best_match['Standard_State'],
                    'Distance_to_Center_km': best_match['Distance_to_Center_km'],
                    'Search_Volume': dma['Search_Volume']
                })
                break 

final_df = pd.DataFrame(matched_rows).drop_duplicates(subset=['DMA'])
final_df = final_df.sort_values('Distance_to_Center_km')
final_df.to_csv('results.csv', index=False)

print(f"\nSUCCESS! Matched {len(final_df)} DMAs (Including the Zeros!).")
