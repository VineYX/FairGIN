import os
import yaml
import pandas as pd
import geopandas as gpd
import numpy as np
from data.preprocessing import (
    assign_income_groups,
    build_temporal_features,
    build_spatial_features,
)
from data.graph_builder import build_graph_data


def load_config(config_path):
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def _compute_demand_for_new(trips_df, station_ids, tp_scaler, time_steps):
    """
    Apply the V_A-fitted tp_scaler to compute normalised demand for V_B stations.
    Used only for ground-truth evaluation labels — never seen by the model at inference.
    """
    df = trips_df.copy()
    df['hour'] = pd.to_datetime(df['start_time']).dt.hour
    demand = df.groupby(['start_station_id', 'hour']).size().unstack(fill_value=0)
    demand = demand.reindex(index=station_ids, columns=range(time_steps), fill_value=0)
    scaled = tp_scaler.transform(demand.values).astype(np.float32)
    return scaled


def load_dataset(config_path):
    cfg = load_config(config_path)
    dp  = cfg['dataset']

    existing_df    = pd.read_csv(dp['existing_stations_path'])
    new_df         = pd.read_csv(dp['new_stations_path'])
    trips_df       = pd.read_csv(dp['trips_path'])
    acs_df         = pd.read_csv(dp['acs_path'], dtype={'GEOID': str})
    census_tracts  = gpd.read_file(dp['census_tracts_path'])
    poi_df         = pd.read_csv(dp['poi_path'])
    weather_df     = pd.read_csv(dp['weather_path'])
    taxi_df        = pd.read_csv(dp['taxi_path'])

    poi_radius = cfg['features']['poi_radius']
    time_steps = cfg['features']['temporal_steps']

    # ── Spatial features ──────────────────────────────────────────────────
    # IMPORTANT: scaler is fit on V_A (existing) stations only.
    # V_B (new) stations are transformed with the V_A-fitted scaler to avoid
    # leaking their feature distribution into the normalisation statistics —
    # a requirement of strict cold-start evaluation.
    spatial_feats_A, sp_scaler = build_spatial_features(
        existing_df, poi_df, weather_df, taxi_df, poi_radius=poi_radius
    )
    spatial_feats_B, _ = build_spatial_features(
        new_df, poi_df, weather_df, taxi_df,
        poi_radius=poi_radius, scaler=sp_scaler
    )

    # ── Temporal features (V_A only; V_B has zeros at inference) ──────────
    temporal_feats_A, tp_scaler = build_temporal_features(
        trips_df, existing_df['station_id'].tolist(), time_steps=time_steps
    )

    # Demand target: mean normalised hourly demand across the day
    demand_A = temporal_feats_A.mean(axis=1)

    # V_B ground-truth demand: transform using the V_A-fitted scaler
    # (ground truth only — not given to the model)
    temporal_feats_B = _compute_demand_for_new(
        trips_df, new_df['station_id'].tolist(), tp_scaler, time_steps
    )
    demand_B = temporal_feats_B.mean(axis=1)

    # ── Income group assignment ───────────────────────────────────────────
    # Use the county-wide ACS median as the authoritative threshold.
    city_median = float(acs_df['median_income'].median())
    income_info_A, _ = assign_income_groups(
        existing_df, acs_df, census_tracts, city_median=city_median
    )
    income_info_B, _ = assign_income_groups(
        new_df, acs_df, census_tracts, city_median=city_median
    )

    existing_df = existing_df.merge(income_info_A, on='station_id', how='left')
    new_df      = new_df.merge(income_info_B,      on='station_id', how='left')

    income_labels_A = existing_df['income_group'].fillna(0).values
    income_labels_B = new_df['income_group'].fillna(0).values
    population_A    = existing_df['population'].fillna(1.0).values
    population_B    = new_df['population'].fillna(1.0).values

    # Global population normalisation (consistent with RFG metric)
    total_pop    = population_A.sum() + population_B.sum()
    population_A = population_A / total_pop
    population_B = population_B / total_pop

    # ── Build graph ───────────────────────────────────────────────────────
    data = build_graph_data(
        existing_df, new_df,
        spatial_feats_A, spatial_feats_B,
        temporal_feats_A, demand_A,
        income_labels_A, income_labels_B,
        population_A, population_B,
        cfg,
        demand_B=demand_B,
    )

    N = len(existing_df)
    M = len(new_df)
    G_plus  = int((income_labels_B == 1).sum())
    G_minus = int((income_labels_B == 0).sum())
    print(f'[Dataset] V_A={N}  V_B={M}  (G+={G_plus}, G-={G_minus})')
    print(f'[Dataset] Edges={data.edge_index.shape[1]}  '
          f'sp_dim={data.x_sp.shape[1]}  tp_dim={data.x_tp.shape[1]}')
    print(f'[Dataset] City median income: ${city_median:,.0f}')

    return data, cfg, {
        'sp_scaler':    sp_scaler,
        'tp_scaler':    tp_scaler,
        'city_median':  city_median,
        'existing_df':  existing_df,
        'new_df':       new_df,
    }
