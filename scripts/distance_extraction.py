import pandas as pd
import geopandas as gpd

print("Loading city data...")
cities_df = pd.read_csv(r'S:\SNIoE\MAT1007\Poster\cities_data.csv', encoding='utf-8-sig')
cities_df.columns = cities_df.columns.str.strip()

# Create GeoDataFrame from city coordinates
cities_gdf = gpd.GeoDataFrame(
    cities_df, 
    geometry=gpd.points_from_xy(cities_df['Longitude'], cities_df['Latitude']),
    crs="EPSG:4326" 
)

print("Loading NASA Centerline (center.shp)...")
# Using center.shp
center_gdf = gpd.read_file(r'___') #relative path

# Ensuring coordinate systems match
if center_gdf.crs is None:
    center_gdf = center_gdf.set_crs("EPSG:4326")
else:
    center_gdf = center_gdf.to_crs("EPSG:4326")

print("Projecting map to North America Albers (EPSG:5070) for accurate distance math...")
cities_projected = cities_gdf.to_crs("EPSG:5070")
center_projected = center_gdf.to_crs("EPSG:5070")

print("Calculating unique distances to centerline... (Processing 20,000+ points)")
# Calculating the distance before rounding to ensure maximum precision for ranking
cities_gdf['Raw_Distance_m'] = cities_projected.geometry.apply(
    lambda city_point: center_projected.distance(city_point).min()
)

print("Enforcing unique ranks and cleaning up...")
final_df = cities_gdf[['City', 'State', 'Raw_Distance_m']].copy()

# Convert meters to km
final_df['Distance_to_Center_km'] = (final_df['Raw_Distance_m'] / 1000).round(4)

# method='first' breaks any microscopic ties to ensure a perfect 1 to N ranking
final_df['Center_Distance_Rank'] = final_df['Raw_Distance_m'].rank(method='first')

output_df = final_df[['City', 'State', 'Distance_to_Center_km', 'Center_Distance_Rank']]

# Export to CSV
output_df.to_csv('center_distance_by_city.csv', index=False)

print(f"Success! {len(output_df)} cities processed.")
print("Results saved to center_distance_by_city.csv.")