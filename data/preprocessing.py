import math
import numpy as np
import pandas as pd
import geopandas as gpd
from math import radians, cos, sin, asin, sqrt
from sklearn.preprocessing import StandardScaler


def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * R * asin(sqrt(a))


def _haversine_matrix(lats1, lons1, lats2, lons2):
    """
    Vectorised Haversine distances between two sets of coordinates.
    Returns [N, M] matrix in metres.
    """
    R = 6_371_000.0
    lat1 = np.radians(lats1)[:, None]   # [N, 1]
    lon1 = np.radians(lons1)[:, None]
    lat2 = np.radians(lats2)[None, :]   # [1, M]
    lon2 = np.radians(lons2)[None, :]
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * R * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))


def assign_income_groups(stations_df, acs_df, census_tracts_gdf, city_median=None):
    """
    Assign G+ / G- income labels to stations via census tract spatial join.
    stations_df: DataFrame with columns [station_id, lat, lon]
    acs_df:      DataFrame with columns [GEOID, median_income, population]
    census_tracts_gdf: GeoDataFrame with census tract geometries
    """
    stations_gdf = gpd.GeoDataFrame(
        stations_df,
        geometry=gpd.points_from_xy(stations_df.lon, stations_df.lat),
        crs="EPSG:4326"
    )
    census_tracts_gdf = census_tracts_gdf.to_crs("EPSG:4326")
    joined = gpd.sjoin(stations_gdf, census_tracts_gdf[['GEOID', 'geometry']],
                       how='left', predicate='within')
    joined = joined.merge(acs_df[['GEOID', 'median_income', 'population']],
                          on='GEOID', how='left')

    if city_median is None:
        city_median = joined['median_income'].median()

    joined['income_group'] = (joined['median_income'] >= city_median).astype(int)
    joined['population'] = joined['population'].fillna(joined['population'].median())
    return joined[['station_id', 'GEOID', 'median_income', 'income_group', 'population']], city_median


def build_temporal_features(trips_df, stations, time_steps=24):
    """
    Aggregate trip counts into hourly demand sequences per station.
    Returns array of shape [N, time_steps] (z-score normalised) and the fitted scaler.
    """
    trips_df = trips_df.copy()
    trips_df['hour'] = pd.to_datetime(trips_df['start_time']).dt.hour
    demand = trips_df.groupby(['start_station_id', 'hour']).size().unstack(fill_value=0)
    demand = demand.reindex(index=stations, columns=range(time_steps), fill_value=0)
    scaler = StandardScaler()
    demand_scaled = scaler.fit_transform(demand.values)
    return demand_scaled.astype(np.float32), scaler


def build_spatial_features(stations_df, poi_df, weather_df, taxi_df,
                            poi_radius=300, scaler=None):
    """
    Build location-based feature vector for each station.
    Available for both existing and new stations.

    Args:
        stations_df: DataFrame with [station_id, lat, lon]
        poi_df:      DataFrame with [poi_id, category, lat, lon]
        weather_df:  DataFrame with [station_id, temp, precip, wind]
        taxi_df:     DataFrame with [station_id, pickup_count, dropoff_count]
        poi_radius:  catchment radius in metres
        scaler:      fitted StandardScaler; if None, one is fit on these stations.
                     Pass a pre-fitted scaler when transforming new (cold-start) stations
                     to avoid leaking their distribution into the normalization.

    Returns:
        feat_matrix: [N, F] float32 normalised features
        scaler:      fitted or passed-through StandardScaler
    """
    poi_cats = sorted(poi_df['category'].unique())

    slats = stations_df['lat'].values
    slons = stations_df['lon'].values
    plats = poi_df['lat'].values
    plons = poi_df['lon'].values

    # Vectorised distance matrix: [N_stations, N_pois] in metres
    dist_mat = _haversine_matrix(slats, slons, plats, plons)
    within = dist_mat <= poi_radius               # [N, M_poi] bool
    poi_categories = poi_df['category'].values    # [M_poi]

    # Index weather and taxi by station_id for O(1) lookup
    weather_idx = weather_df.set_index('station_id')[['temp', 'precip', 'wind']]
    taxi_idx = taxi_df.set_index('station_id')[['pickup_count', 'dropoff_count']]

    features = []
    for i, (_, row) in enumerate(stations_df.iterrows()):
        sid = row['station_id']

        # POI counts by category
        nearby_cats = poi_categories[within[i]]
        cat_series = pd.Series(nearby_cats).value_counts()
        poi_vec = np.array([cat_series.get(c, 0) for c in poi_cats], dtype=np.float32)

        # Weather — graceful fallback to zeros if station not found
        if sid in weather_idx.index:
            weather_row = weather_idx.loc[sid].values.astype(np.float32)
            if weather_row.ndim > 1:          # multiple rows → average
                weather_vec = weather_row.mean(axis=0)
            else:
                weather_vec = weather_row
        else:
            weather_vec = np.zeros(3, dtype=np.float32)

        # Taxi
        if sid in taxi_idx.index:
            taxi_row = taxi_idx.loc[sid].values.astype(np.float32)
            if taxi_row.ndim > 1:
                taxi_vec = taxi_row.mean(axis=0)
            else:
                taxi_vec = taxi_row
        else:
            taxi_vec = np.zeros(2, dtype=np.float32)

        features.append(np.concatenate([poi_vec, weather_vec, taxi_vec]))

    feat_matrix = np.stack(features, axis=0)

    if scaler is None:
        scaler = StandardScaler()
        feat_matrix = scaler.fit_transform(feat_matrix).astype(np.float32)
    else:
        feat_matrix = scaler.transform(feat_matrix).astype(np.float32)

    return feat_matrix, scaler
