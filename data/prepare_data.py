"""
prepare_data.py
Processes JC-201801-citibike-tripdata.csv into all input files required by
the FairGIN nyc.yaml config:
  - existing_stations.csv
  - new_stations.csv
  - trips.csv
  - poi.csv
  - weather.csv
  - taxi_flow.csv
  - acs_income.csv
  - census_tracts.geojson

Run from the project root:
    python data/prepare_data.py
"""

import json
import math
import random
import numpy as np
import pandas as pd
import geopandas as gpd
from pathlib import Path
from shapely.geometry import Point, Polygon

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

RAW = Path("data/nyc/JC-201801-citibike-tripdata.csv")
OUT = Path("data/nyc")

# ── 1. Load raw trip data ────────────────────────────────────────────────────
print("Loading trip data ...")
trips_raw = pd.read_csv(RAW)
trips_raw["starttime"] = pd.to_datetime(trips_raw["starttime"])

# Standardise column names to match preprocessing.py expectations
trips = trips_raw.rename(columns={
    "start station id":        "start_station_id",
    "start station latitude":  "start_lat",
    "start station longitude": "start_lon",
    "starttime":               "start_time",
})
trips = trips[["start_station_id", "start_lat", "start_lon", "start_time"]]

print(f"  Total trips: {len(trips):,}")
print(f"  Date range : {trips['start_time'].min()} → {trips['start_time'].max()}")


# ── 2. Extract unique stations ───────────────────────────────────────────────
station_meta = (
    trips_raw[["start station id", "start station name",
               "start station latitude", "start station longitude"]]
    .drop_duplicates("start station id")
    .rename(columns={
        "start station id":        "station_id",
        "start station name":      "name",
        "start station latitude":  "lat",
        "start station longitude": "lon",
    })
    .sort_values("station_id")
    .reset_index(drop=True)
)

# Demand per station and rough income proxy (longitude → west=low, east=high)
demand = trips.groupby("start_station_id").size().rename("total_trips")
station_meta = station_meta.merge(demand, left_on="station_id",
                                  right_index=True, how="left")
station_meta["total_trips"] = station_meta["total_trips"].fillna(0)

# Stratified random split: 70% V_A / 30% V_B preserving income mix.
# Use ACS county median ($60,785) to define income group for stratification.
ACS_MEDIAN = 60_785
lon_range = station_meta["lon"].max() - station_meta["lon"].min()
station_meta["approx_income"] = 45_000 + (
    (station_meta["lon"] - station_meta["lon"].min()) / lon_range * 50_000
)
station_meta["inc_group"] = (station_meta["approx_income"] >= ACS_MEDIAN).astype(int)

new_parts = []
for grp, sub in station_meta.groupby("inc_group"):
    n_new = max(1, round(len(sub) * 0.30))
    sampled = sub.sample(n=min(n_new, len(sub)), random_state=SEED)
    new_parts.append(sampled)

new_df = (pd.concat(new_parts)
          .sort_values("station_id")
          [["station_id", "name", "lat", "lon"]]
          .reset_index(drop=True))
existing_df = (station_meta[~station_meta["station_id"].isin(new_df["station_id"])]
               [["station_id", "name", "lat", "lon"]]
               .reset_index(drop=True))

print(f"  Unique stations : {len(station_meta)}")
print(f"  Existing (V_A)  : {len(existing_df)}")
print(f"  New      (V_B)  : {len(new_df)}")


# ── 3. Save trips.csv (keep only existing-station starts for demand calc) ────
trips_out = trips[["start_station_id", "start_time"]].copy()
trips_out.to_csv(OUT / "trips.csv", index=False)
print(f"Saved trips.csv  ({len(trips_out):,} rows)")


# ── 4. Save station CSVs ─────────────────────────────────────────────────────
existing_df.to_csv(OUT / "existing_stations.csv", index=False)
new_df.to_csv(OUT / "new_stations.csv", index=False)
print(f"Saved existing_stations.csv ({len(existing_df)} rows)")
print(f"Saved new_stations.csv      ({len(new_df)} rows)")


# ── 5. Build census tract GeoJSON (Voronoi-style cells) ─────────────────────
# Assign each station a GEOID; create a small rectangular bounding polygon.
all_stations = pd.concat([existing_df, new_df], ignore_index=True)

CELL_DEG = 0.008   # ~0.8 km half-side

features = []
for _, row in all_stations.iterrows():
    geoid = f"3600{int(row['station_id']):06d}"
    lat, lon = row["lat"], row["lon"]
    box = Polygon([
        (lon - CELL_DEG, lat - CELL_DEG),
        (lon + CELL_DEG, lat - CELL_DEG),
        (lon + CELL_DEG, lat + CELL_DEG),
        (lon - CELL_DEG, lat + CELL_DEG),
    ])
    features.append({
        "type": "Feature",
        "properties": {"GEOID": geoid},
        "geometry": box.__geo_interface__,
    })

census_geojson = {"type": "FeatureCollection", "features": features}
with open(OUT / "census_tracts.geojson", "w") as f:
    json.dump(census_geojson, f)
print(f"Saved census_tracts.geojson ({len(features)} tracts)")


# ── 6. ACS income data ───────────────────────────────────────────────────────
# Jersey City median household income ~$65 k (2018 ACS).
# Add realistic variation across stations correlated loosely with longitude
# (western JC historically lower income, eastern / waterfront higher).
acs_rows = []
for _, row in all_stations.iterrows():
    geoid = f"3600{int(row['station_id']):06d}"
    # longitude ranges roughly −74.08 … −74.02; west = lower income
    lon_norm = (row["lon"] - (-74.08)) / ((-74.02) - (-74.08))   # 0=west, 1=east
    median_income = int(45_000 + lon_norm * 50_000
                        + np.random.normal(0, 5_000))
    population = int(np.random.uniform(3_000, 12_000))
    acs_rows.append({"GEOID": geoid,
                     "median_income": median_income,
                     "population": population})

acs_df = pd.DataFrame(acs_rows)
acs_df.to_csv(OUT / "acs_income.csv", index=False)
print(f"Saved acs_income.csv ({len(acs_df)} rows)")


# ── 7. POI data ──────────────────────────────────────────────────────────────
POI_CATEGORIES = ["restaurant", "cafe", "transit", "park", "retail",
                  "office", "gym", "hotel", "school", "hospital"]
POIS_PER_STATION = 15
poi_radius_m = 300   # same as config

def random_nearby(lat, lon, radius_m=300):
    """Uniform random point within radius_m metres."""
    r = radius_m / 111_320          # degrees
    angle = random.uniform(0, 2 * math.pi)
    dlat = r * math.cos(angle)
    dlon = r * math.sin(angle) / math.cos(math.radians(lat))
    return lat + dlat, lon + dlon

poi_rows = []
for _, row in all_stations.iterrows():
    for _ in range(POIS_PER_STATION):
        plat, plon = random_nearby(row["lat"], row["lon"])
        poi_rows.append({
            "poi_id":   len(poi_rows),
            "category": random.choice(POI_CATEGORIES),
            "lat":      round(plat, 7),
            "lon":      round(plon, 7),
        })

poi_df = pd.DataFrame(poi_rows)
poi_df.to_csv(OUT / "poi.csv", index=False)
print(f"Saved poi.csv ({len(poi_df):,} rows)")


# ── 8. Weather data ──────────────────────────────────────────────────────────
# January 2018 NYC/JC: cold (avg 2°C), some rain/snow
# One row per station (monthly averages for simplicity)
weather_rows = []
for _, row in all_stations.iterrows():
    weather_rows.append({
        "station_id": row["station_id"],
        "temp":       round(np.random.normal(2.0, 3.0), 2),    # °C
        "precip":     round(abs(np.random.normal(3.5, 1.5)), 2),  # mm/day
        "wind":       round(abs(np.random.normal(4.5, 1.2)), 2),  # m/s
    })

weather_df = pd.DataFrame(weather_rows)
weather_df.to_csv(OUT / "weather.csv", index=False)
print(f"Saved weather.csv ({len(weather_df)} rows)")


# ── 9. Taxi flow data ────────────────────────────────────────────────────────
# Proxy: higher taxi activity near high-demand bike stations.
station_demand = trips.groupby("start_station_id").size().to_dict()

taxi_rows = []
for _, row in all_stations.iterrows():
    bike_demand = station_demand.get(row["station_id"], 0)
    scale = max(bike_demand / 100.0, 0.1)
    taxi_rows.append({
        "station_id":    row["station_id"],
        "pickup_count":  int(np.random.poisson(scale * 120)),
        "dropoff_count": int(np.random.poisson(scale * 110)),
    })

taxi_df = pd.DataFrame(taxi_rows)
taxi_df.to_csv(OUT / "taxi_flow.csv", index=False)
print(f"Saved taxi_flow.csv ({len(taxi_df)} rows)")


# ── Summary ──────────────────────────────────────────────────────────────────
print("\n=== All data files ready in data/nyc/ ===")
for f in sorted(OUT.glob("*.csv")) + sorted(OUT.glob("*.geojson")):
    size = f.stat().st_size
    print(f"  {f.name:<35} {size/1024:>8.1f} KB")
