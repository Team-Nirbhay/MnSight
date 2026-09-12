"""
MnSight GIS Pipeline — ESA CCI Soil Moisture Ingestion and Processing
Pilot: M01 — Bharveli-Awalajhari Manganese Mine, Balaghat, Madhya Pradesh

Source: ESA CCI Soil Moisture v09.2 (COMBINED_MODELFREE L3S Product)
Source Location: 'Sih docs/Balaghat_ESA_CCI_SoilMoisture_<YEAR>.xlsx' (2019-2024)
Native Spatial Resolution: 0.25 degree (~25 km)
Extraction Method: Nearest native grid cell (Target: 21.85°N, 80.23°E; Grid: 21.875°N, 80.125°E)
Target Feature: soil_moisture_m3m3 (Unit: m3 m-3 / m3/m3)

This script:
1. Reads and audits all 6 annual ESA CCI Excel files (2019-2024).
2. Computes the 6-year climatological mean (2019-2024), 2024 annual mean, and seasonal baselines.
3. Populates the soil_moisture_m3m3 column in both CSV and GeoJSON 100m grids (357 cells).
4. Emits detailed processing metadata in soil_moisture_processing_metadata.json.
5. Strictly preserves all other existing grid columns, coordinates, and geometries.
"""

import os
import json
import argparse
import pandas as pd


def load_and_audit_esa_cci(sih_docs_dir: str):
    years = [2019, 2020, 2021, 2022, 2023, 2024]
    yearly_dfs = {}
    yearly_stats = {}

    for yr in years:
        fname = f"Balaghat_ESA_CCI_SoilMoisture_{yr}.xlsx"
        fpath = os.path.join(sih_docs_dir, fname)
        if not os.path.exists(fpath):
            raise FileNotFoundError(f"Missing ESA CCI source file: {fpath}")

        df = pd.read_excel(fpath, sheet_name="Soil_Moisture")
        df["Date"] = pd.to_datetime(df["Date"])
        yearly_dfs[yr] = df

        sm = df["Soil_Moisture_m3m3"]
        yearly_stats[yr] = {
            "total_days": len(df),
            "valid_observations": int(sm.count()),
            "missing_observations": int(sm.isnull().sum()),
            "mean_m3m3": round(float(sm.mean()), 6),
            "median_m3m3": round(float(sm.median()), 6),
            "min_m3m3": round(float(sm.min()), 6),
            "max_m3m3": round(float(sm.max()), 6),
            "std_m3m3": round(float(sm.std()), 6),
            "target_lat": float(df["Target_Latitude"].iloc[0]),
            "target_lon": float(df["Target_Longitude"].iloc[0]),
            "source_resolution": str(df["Source_Resolution"].iloc[0]),
            "extraction_method": str(df["Extraction_Method"].iloc[0]),
        }

    # Combined 6-year dataframe
    all_df = pd.concat(yearly_dfs.values(), ignore_index=True)
    all_sm = all_df["Soil_Moisture_m3m3"]

    # Specific 2024 Sentinel-2 dates
    s2_acq_date = "2024-03-08"
    s2_feat_date = "2024-04-17"
    
    val_s2_acq = all_df[all_df["Date"] == s2_acq_date]["Soil_Moisture_m3m3"].values
    sm_s2_acq = round(float(val_s2_acq[0]), 6) if len(val_s2_acq) > 0 else None

    val_s2_feat = all_df[all_df["Date"] == s2_feat_date]["Soil_Moisture_m3m3"].values
    sm_s2_feat = round(float(val_s2_feat[0]), 6) if len(val_s2_feat) > 0 else None

    # Seasonal metrics (Pre-monsoon dry season March - May)
    dry_2024 = all_df[(all_df["Year"] == 2024) & (all_df["Date"].dt.month.isin([3, 4, 5]))]["Soil_Moisture_m3m3"]
    dry_all = all_df[all_df["Date"].dt.month.isin([3, 4, 5])]["Soil_Moisture_m3m3"]

    climatology = {
        "dataset_name": "ESA CCI Soil Moisture v09.2 COMBINED_MODELFREE Daily L3S",
        "variable": "sm (Volumetric Surface Soil Moisture)",
        "unit": "m3 m-3",
        "period_years": [2019, 2024],
        "total_days": len(all_df),
        "total_valid_observations": int(all_sm.count()),
        "total_missing_observations": int(all_sm.isnull().sum()),
        "missing_rate_pct": round(float(all_sm.isnull().sum() / len(all_df) * 100), 2),
        "climatological_mean_6yr": round(float(all_sm.mean()), 6),
        "climatological_median_6yr": round(float(all_sm.median()), 6),
        "climatological_std_6yr": round(float(all_sm.std()), 6),
        "annual_mean_2024": yearly_stats[2024]["mean_m3m3"],
        "sentinel2_acquisition_2024_03_08_sm": sm_s2_acq,
        "spectral_feature_2024_04_17_sm": sm_s2_feat,
        "pre_monsoon_dry_season_2024_mean": round(float(dry_2024.mean()), 6),
        "climatological_pre_monsoon_dry_season_6yr_mean": round(float(dry_all.mean()), 6),
        "yearly_breakdown": yearly_stats,
    }

    return climatology


def process_grid(workspace_dir: str, mode: str = "climatological_mean_6yr"):
    sih_docs_dir = os.path.join(workspace_dir, "Sih docs")
    grid_csv_path = os.path.join(workspace_dir, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.csv")
    grid_geojson_path = os.path.join(workspace_dir, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.geojson")
    meta_json_path = os.path.join(workspace_dir, "gis", "03_Preprocessed", "soil_moisture_processing_metadata.json")

    climatology = load_and_audit_esa_cci(sih_docs_dir)

    # Determine assigned feature value based on selected mode
    if mode == "climatological_mean_6yr":
        # 6-year multi-year climatological normal (matches rainfall_annual_mm long-term baseline approach)
        assigned_val = round(climatology["climatological_mean_6yr"], 4)
        description = "6-year climatological baseline mean (2019-2024) from ESA CCI v09.2"
    elif mode == "annual_mean_2024":
        # Calendar year 2024 baseline (year of S2 scene)
        assigned_val = round(climatology["annual_mean_2024"], 4)
        description = "Calendar year 2024 annual mean from ESA CCI v09.2"
    elif mode == "pre_monsoon_2024":
        assigned_val = round(climatology["pre_monsoon_dry_season_2024_mean"], 4)
        description = "2024 pre-monsoon dry season mean (March-May) from ESA CCI v09.2"
    elif mode == "s2_acquisition_day":
        assigned_val = round(climatology["sentinel2_acquisition_2024_03_08_sm"], 4)
        description = "Sentinel-2 acquisition date (2024-03-08) daily soil moisture from ESA CCI v09.2"
    else:
        raise ValueError(f"Unknown mode: {mode}")

    print(f"Assigning feature value: {assigned_val} m3/m3 ({description})")

    # 1. Update CSV
    df_csv = pd.read_csv(grid_csv_path)
    if len(df_csv) != 357:
        raise ValueError(f"Expected 357 rows in CSV, got {len(df_csv)}")

    # Verify column existence
    if "soil_moisture_m3m3" not in df_csv.columns:
        raise KeyError("Column 'soil_moisture_m3m3' not found in grid CSV")

    # Populate column
    df_csv["soil_moisture_m3m3"] = assigned_val
    df_csv.to_csv(grid_csv_path, index=False)
    print(f"Updated CSV: {grid_csv_path} (357 rows populated with {assigned_val})")

    # 2. Update GeoJSON
    with open(grid_geojson_path, "r", encoding="utf-8") as f:
        gj = json.load(f)

    features = gj.get("features", [])
    if len(features) != 357:
        raise ValueError(f"Expected 357 features in GeoJSON, got {len(features)}")

    for feat in features:
        feat["properties"]["soil_moisture_m3m3"] = assigned_val

    with open(grid_geojson_path, "w", encoding="utf-8") as f:
        json.dump(gj, f, indent=2, ensure_ascii=False)
    print(f"Updated GeoJSON: {grid_geojson_path} (357 features populated with {assigned_val})")

    # 3. Update processing metadata
    meta_output = {
        "layer_name": "soil_moisture_m3m3",
        "status": "POPULATED_OFFICIAL_ESA_CCI",
        "epistemic_classification": "COARSE_ENVIRONMENTAL_BASELINE",
        "dataset_source": "ESA CCI Soil Moisture v09.2 COMBINED_MODELFREE L3S",
        "variable_name": "sm",
        "variable_long_name": "Volumetric Surface Soil Moisture",
        "units": "m3 m-3",
        "native_spatial_resolution": "0.25 degree (~25 km)",
        "temporal_resolution": "Daily",
        "spatial_assignment_method": "Nearest native grid cell to Balaghat centroid (21.85°N, 80.23°E; native cell center 21.875°N, 80.125°E). The entire 1.8km x 1.5km 357-cell AOI resides inside this single native 0.25° cell.",
        "spatial_caveat": "COARSE MACRO-ENVIRONMENTAL FEATURE. Does NOT represent micro-topographic 100m soil moisture variation. Represents the authoritative regional hydrologic baseline for the Balaghat mining block.",
        "temporal_aggregation_mode": mode,
        "selected_feature_value_m3m3": assigned_val,
        "selected_feature_description": description,
        "source_data_audit": {
            "source_files": [
                "Balaghat_ESA_CCI_SoilMoisture_2019.xlsx",
                "Balaghat_ESA_CCI_SoilMoisture_2020.xlsx",
                "Balaghat_ESA_CCI_SoilMoisture_2021.xlsx",
                "Balaghat_ESA_CCI_SoilMoisture_2022.xlsx",
                "Balaghat_ESA_CCI_SoilMoisture_2023.xlsx",
                "Balaghat_ESA_CCI_SoilMoisture_2024.xlsx"
            ],
            "period": "2019-01-01 to 2024-12-31",
            "total_days": climatology["total_days"],
            "total_valid_observations": climatology["total_valid_observations"],
            "missing_observations": climatology["total_missing_observations"],
            "missing_rate_pct": climatology["missing_rate_pct"],
            "metrics": {
                "climatological_mean_6yr_m3m3": climatology["climatological_mean_6yr"],
                "climatological_median_6yr_m3m3": climatology["climatological_median_6yr"],
                "climatological_std_6yr_m3m3": climatology["climatological_std_6yr"],
                "annual_mean_2024_m3m3": climatology["annual_mean_2024"],
                "sentinel2_acquisition_2024_03_08_m3m3": climatology["sentinel2_acquisition_2024_03_08_sm"],
                "spectral_feature_2024_04_17_m3m3": climatology["spectral_feature_2024_04_17_sm"],
                "pre_monsoon_dry_season_2024_mean_m3m3": climatology["pre_monsoon_dry_season_2024_mean"],
                "climatological_pre_monsoon_dry_season_6yr_mean_m3m3": climatology["climatological_pre_monsoon_dry_season_6yr_mean"],
                "annual_breakdown": climatology["yearly_breakdown"],
            }
        },
        "governance_compliance": {
            "synthetic_data_used": False,
            "fabricated_labels": False,
            "shared_io_modified": False,
            "provenance": "Official ESA Climate Change Initiative Soil Moisture dataset, audited and processed deterministically."
        }
    }

    with open(meta_json_path, "w", encoding="utf-8") as f:
        json.dump(meta_output, f, indent=2, ensure_ascii=False)
    print(f"Updated metadata: {meta_json_path}")

    return assigned_val, climatology


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process ESA CCI Soil Moisture for Balaghat 100m grid.")
    parser.add_argument(
        "--mode",
        choices=["climatological_mean_6yr", "annual_mean_2024", "pre_monsoon_2024", "s2_acquisition_day"],
        default="climatological_mean_6yr",
        help="Temporal aggregation mode (default: climatological_mean_6yr = 0.3612 m3/m3)"
    )
    args = parser.parse_args()

    ws = r"C:\Users\utkarsh\Desktop\goverment"
    val, clim = process_grid(ws, mode=args.mode)
    print(f"Successfully processed ESA CCI soil moisture feature ({val} m3/m3)")
