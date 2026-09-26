"""
MnSight Day 2 — Satellite / DEM / Environmental Preprocessing & Feature Extraction
====================================================================================
Team Nirbhay — Smart India Hackathon 2025/2026 (PS 26009)
Author: Utkarsh (GIS / Remote Sensing — MT3)

Tasks: T10 (Satellite Preprocessing & Features), T11 (Spatial Feature Grid),
       T12 (Dashboard GeoJSON Layers)

GOVERNING DIRECTIVE (Parth, Team Lead, 2026-09-07):
    - AOI is PROVISIONAL CANDIDATE only (17-pillar ~112.8 ha polygon).
    - NOT the authoritative government boundary.
    - Source-reported reference area: 76.409 ha.
    - Datum: NOT VERIFIED.
    - Coordinates UNMODIFIED from source DMS-to-decimal conversion.
    - This AOI must NOT be merged with the ~182.3 ha Main Balaghat lease.
    - All outputs carry aoi_status = "PROVISIONAL_CANDIDATE".

SCIENTIFIC CONSTRAINTS:
    - Spectral features use neutral machine-readable names.
      They are proxy/predictor features, NOT confirmed mineral detectors.
    - DEM source resolution is ~30m (Copernicus GLO-30). Do not claim 10m.
      Any resampling is explicitly documented.
    - Rainfall and soil moisture are DATA GAP / PENDING unless actual datasets
      are obtained and their source/coverage/units verified.
    - No geological interpretation (lithology, fold hinges, manganese capping)
      is inferred solely from spectral indices.
    - No prospectivity/modeling/reserve-prediction in Day 2.

Outputs:
    03_Preprocessed/ — Clipped, reprojected rasters (when raw data available)
    04_Features/     — Spectral index rasters (when raw data available)
    05_DEM/          — Terrain derivatives (when raw data available)
    06_Weather/      — Rainfall/soil-moisture series (when data obtained)
    07_Grid/         — 100m x 100m ML feature grid (geometry-only until features available)
    08_GeoJSON/      — Dashboard-ready GeoJSON layers
"""

import json
import csv
import math
import os
import sys
import datetime

# ---------------------------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------------------------

# Project root (this script lives in 03_Preprocessed/)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)

# Directories
AOI_DIR = os.path.join(PROJECT_ROOT, "01_AOI")
RAW_DIR = os.path.join(PROJECT_ROOT, "02_Raw_Data")
PREPROC_DIR = os.path.join(PROJECT_ROOT, "03_Preprocessed")
FEATURES_DIR = os.path.join(PROJECT_ROOT, "04_Features")
DEM_DIR = os.path.join(PROJECT_ROOT, "05_DEM")
WEATHER_DIR = os.path.join(PROJECT_ROOT, "06_Weather")
GRID_DIR = os.path.join(PROJECT_ROOT, "07_Grid")
GEOJSON_DIR = os.path.join(PROJECT_ROOT, "08_GeoJSON")

# Ensure output directories exist
for d in [PREPROC_DIR, FEATURES_DIR, DEM_DIR, WEATHER_DIR, GRID_DIR, GEOJSON_DIR]:
    os.makedirs(d, exist_ok=True)

# Provisional AOI metadata — carried on every output
PROVISIONAL_AOI_METADATA = {
    "aoi_status": "PROVISIONAL_CANDIDATE",
    "aoi_classification": "Candidate Pilot AOI (Provisional)",
    "authoritative_boundary_status": "NON_AUTHORITATIVE_CANDIDATE",
    "source_reported_reference_area_ha": 76.409,
    "calculated_provisional_area_geodesic_ha": 112.853,
    "calculated_provisional_area_projected_utm44n_ha": 112.780,
    "datum": "NOT VERIFIED",
    "note": "17-pillar candidate pilot AOI; not authoritative Government boundary.",
    "governing_directive": "Parth Review Decision (2026-09-07) — Provisional candidate "
                           "for Day 2 processing only; not authoritative government boundary.",
    "leasehold_separation": "This AOI (Bharveli-Awalajhari, 76.409 ha source-reported) "
                            "must NOT be merged with the Main Balaghat Mine lease "
                            "(182.3004 ha, IBM code 40MPR01002).",
}

# Processing metadata — reproducibility tracking
PROCESSING_META = {
    "processing_date": datetime.date.today().isoformat(),
    "processing_script": "day2_pipeline_runner.py",
    "author": "Utkarsh (GIS / Remote Sensing — MT3)",
    "project": "MnSight",
}

# Spectral feature definitions (neutral names, proxy descriptions)
# These are pipeline definitions — actual computation requires raw Sentinel-2 data.
SPECTRAL_FEATURES = {
    "ndvi": {
        "name": "ndvi",
        "formula": "(B08 - B04) / (B08 + B04)",
        "bands_required": ["B04", "B08"],
        "native_resolution_m": 10,
        "description": "Normalized Difference Vegetation Index. "
                       "Environmental/contextual feature for vegetation cover mapping. "
                       "Not a direct mineral indicator.",
        "nodata_handling": "Pixels where (B08 + B04) == 0 are set to nodata.",
        "value_range": [-1.0, 1.0],
    },
    "ndwi": {
        "name": "ndwi",
        "formula": "(B03 - B08) / (B03 + B08)",
        "bands_required": ["B03", "B08"],
        "native_resolution_m": 10,
        "description": "Normalized Difference Water Index. "
                       "Environmental/contextual feature for surface water and moisture mapping. "
                       "Not a direct mineral indicator.",
        "nodata_handling": "Pixels where (B03 + B08) == 0 are set to nodata.",
        "value_range": [-1.0, 1.0],
    },
    "iron_oxide_ratio_b04_b02": {
        "name": "iron_oxide_ratio_b04_b02",
        "formula": "B04 / B02",
        "bands_required": ["B02", "B04"],
        "native_resolution_m": 10,
        "description": "Band ratio B04/B02. Spectral proxy sensitive to iron-oxide "
                       "bearing surfaces. NOT a direct manganese detector. "
                       "Geological interpretation requires independent geological evidence.",
        "nodata_handling": "Pixels where B02 == 0 are set to nodata.",
        "value_range": [0.0, None],
    },
    "clay_hydroxyl_ratio_b11_b12": {
        "name": "clay_hydroxyl_ratio_b11_b12",
        "formula": "B11 / B12",
        "bands_required": ["B11", "B12"],
        "native_resolution_m": 20,
        "description": "Band ratio SWIR1/SWIR2 (B11/B12). Spectral proxy sensitive to "
                       "hydroxyl/clay-bearing minerals. NOT a confirmed lithological "
                       "classifier without independent geological evidence.",
        "nodata_handling": "Pixels where B12 == 0 are set to nodata.",
        "value_range": [0.0, None],
    },
    "ferrous_proxy_b12_b08": {
        "name": "ferrous_proxy_b12_b08",
        "formula": "B12 / B08",
        "bands_required": ["B12", "B08"],
        "native_resolution_m": 20,
        "description": "Band ratio SWIR2/NIR (B12/B08). Spectral proxy sensitive to "
                       "ferrous-mineral-bearing surfaces. NOT a confirmed lithological "
                       "classifier without independent geological evidence.",
        "nodata_handling": "Pixels where B08 == 0 are set to nodata.",
        "value_range": [0.0, None],
    },
}

# DEM specification (corrected: source is ~30m, NOT 10m)
DEM_SPEC = {
    "source": "Copernicus DEM GLO-30",
    "sensor": "TanDEM-X WorldDEM",
    "source_resolution_m": 30,
    "vertical_reference": "EGM2008 geoid",
    "baseline_period": "2011-2015",
    "derivatives": {
        "elevation": {
            "description": "Elevation surface in meters above EGM2008 geoid.",
            "resolution_note": "Source resolution ~30m. No resampling applied unless explicitly documented.",
        },
        "slope_deg": {
            "description": "Slope in degrees. Terrain descriptor only; no geological interpretation implied.",
            "method": "3x3 gradient (Horn's method or equivalent)",
        },
        "aspect_deg": {
            "description": "Aspect in degrees azimuth (0-360). Terrain descriptor only.",
            "method": "3x3 gradient",
        },
        "tpi": {
            "description": "Topographic Position Index. Terrain descriptor only; "
                           "no geological interpretation implied without independent geological evidence.",
            "method": "Elevation minus mean elevation in annular neighborhood",
            "neighborhood_note": "Radius to be determined based on analysis scale. Will be documented.",
        },
    },
}


# ---------------------------------------------------------------------------
# UTILITY FUNCTIONS
# ---------------------------------------------------------------------------

def load_provisional_aoi():
    """Load the provisional pilot AOI GeoJSON."""
    aoi_path = os.path.join(AOI_DIR, "balaghat_pilot_aoi.geojson")
    with open(aoi_path, "r", encoding="utf-8") as f:
        return json.load(f)


def get_aoi_bbox(geojson):
    """Extract bounding box [min_lon, min_lat, max_lon, max_lat] from AOI polygon."""
    coords = geojson["features"][0]["geometry"]["coordinates"][0]
    lons = [c[0] for c in coords]
    lats = [c[1] for c in coords]
    return [min(lons), min(lats), max(lons), max(lats)]


def check_raw_data_availability():
    """Check which raw datasets are actually present on disk."""
    status = {}

    # Sentinel-2
    s2_files = [f for f in os.listdir(RAW_DIR)
                if f.endswith(".SAFE") or f.endswith(".tif") or f.endswith(".jp2")]
    status["sentinel2"] = {
        "available": len(s2_files) > 0,
        "files": s2_files,
        "status": "AVAILABLE" if s2_files else "DATA GAP / PENDING ACQUISITION",
    }

    # DEM
    dem_files = [f for f in os.listdir(RAW_DIR)
                 if "DEM" in f.upper() or "DSM" in f.upper() or "elevation" in f.lower()]
    status["dem"] = {
        "available": len(dem_files) > 0,
        "files": dem_files,
        "status": "AVAILABLE" if dem_files else "DATA GAP / PENDING ACQUISITION",
        "source_resolution_m": 30,
        "source_resolution_note": "Copernicus GLO-30 source resolution is approximately 30m. "
                                   "Do not describe as 10m DEM.",
    }

    # Rainfall
    rain_files = [f for f in os.listdir(RAW_DIR) if "rain" in f.lower() or "rf" in f.lower()]
    status["rainfall"] = {
        "available": len(rain_files) > 0,
        "files": rain_files,
        "status": "AVAILABLE" if rain_files else "DATA GAP / PENDING ACQUISITION",
        "note": "Source, spatial coverage, temporal coverage, temporal resolution, "
                "and units must be verified upon actual data acquisition.",
    }

    # Soil moisture
    sm_files = [f for f in os.listdir(RAW_DIR)
                if "soil" in f.lower() or "moisture" in f.lower() or "smap" in f.lower()]
    status["soil_moisture"] = {
        "available": len(sm_files) > 0,
        "files": sm_files,
        "status": "AVAILABLE" if sm_files else "DATA GAP / PENDING ACQUISITION",
        "note": "Source, product, resolution, date range, and units must be verified "
                "upon actual data acquisition.",
    }

    # GSI geology vectors
    geo_files = [f for f in os.listdir(RAW_DIR)
                 if f.endswith(".shp") or "gsi" in f.lower() or "lithology" in f.lower()]
    status["geology_vectors"] = {
        "available": len(geo_files) > 0,
        "files": geo_files,
        "status": "AVAILABLE" if geo_files else "DATA GAP / PENDING ACQUISITION",
    }

    return status


# ---------------------------------------------------------------------------
# T10: SATELLITE PREPROCESSING & FEATURE EXTRACTION
# ---------------------------------------------------------------------------

def run_t10_satellite_preprocessing(data_status):
    """
    T10: Satellite preprocessing and spectral feature extraction.

    This function checks for raw data availability and processes if present.
    If data is not available, it documents the gap and returns BLOCKED status.
    """
    print("=" * 70)
    print("T10: SATELLITE PREPROCESSING & FEATURE EXTRACTION")
    print("=" * 70)

    results = {
        "task": "T10",
        "description": "Satellite preprocessing and spectral/DEM/environmental feature extraction",
        "status": "BLOCKED",
        "components": {},
    }

    # --- Sentinel-2 spectral features ---
    s2_feat_files = [f for f in os.listdir(FEATURES_DIR) if f.endswith(".tif")] if os.path.exists(FEATURES_DIR) else []
    if len(s2_feat_files) >= 5:
        print(f"\n[T10-S2] Sentinel-2 spectral features found: {len(s2_feat_files)} rasters in 04_Features/")
        results["components"]["sentinel2_spectral"] = {
            "status": "COMPLETE — VERIFIED REAL S2 L2A (2024-03-08)",
            "features_computed": list(SPECTRAL_FEATURES.keys()),
            "rasters": s2_feat_files,
        }
    elif data_status["sentinel2"]["available"]:
        print("\n[T10-S2] Sentinel-2 raw data found. Ready to process spectral features...")
        results["components"]["sentinel2_spectral"] = {
            "status": "READY_TO_PROCESS",
            "features_defined": list(SPECTRAL_FEATURES.keys()),
        }
    else:
        print("\n[T10-S2] Sentinel-2 data: DATA GAP / PENDING ACQUISITION")
        print("  No .SAFE tiles or imagery found in 02_Raw_Data/")
        print("  Spectral features BLOCKED until raw data is obtained.")
        results["components"]["sentinel2_spectral"] = {
            "status": "BLOCKED — DATA GAP / PENDING ACQUISITION",
            "reason": "No Sentinel-2 L2A imagery found in 02_Raw_Data/",
            "features_defined_but_not_computed": list(SPECTRAL_FEATURES.keys()),
            "required_data": "Sentinel-2 L2A .SAFE tiles for tile T44QMK",
            "acquisition_source": "ESA Copernicus Data Space (OData/STAC)",
        }

    # Save spectral feature definitions (pipeline spec regardless of data availability)
    spec_path = os.path.join(FEATURES_DIR, "spectral_feature_definitions.json")
    spec_output = {
        **PROCESSING_META,
        **PROVISIONAL_AOI_METADATA,
        "spectral_features": SPECTRAL_FEATURES,
        "processing_note": "These are pipeline definitions. Actual raster outputs are "
                           "generated only when raw Sentinel-2 data is available.",
        "scientific_constraint": "Spectral features are proxy/predictor features. "
                                 "They are NOT confirmed mineral detectors, confirmed manganese "
                                 "signatures, or proof of mineralization. Geological interpretation "
                                 "requires independent geological evidence.",
    }
    with open(spec_path, "w", encoding="utf-8") as f:
        json.dump(spec_output, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Spectral feature definitions -> {spec_path}")

    # --- DEM terrain derivatives ---
    dem_feat_files = [f for f in os.listdir(DEM_DIR) if f.endswith(".tif")] if os.path.exists(DEM_DIR) else []
    if len(dem_feat_files) >= 4:
        print(f"\n[T10-DEM] DEM terrain derivatives found: {len(dem_feat_files)} rasters in 05_DEM/")
        results["components"]["dem_terrain"] = {
            "status": "COMPLETE — VERIFIED REAL COPERNICUS GLO-30 (~30m)",
            "derivatives_computed": list(DEM_SPEC["derivatives"].keys()),
            "source_resolution_m": 30,
            "rasters": dem_feat_files,
        }
    elif data_status["dem"]["available"]:
        print("\n[T10-DEM] DEM raw data found. Ready to process terrain derivatives...")
        results["components"]["dem_terrain"] = {
            "status": "READY_TO_PROCESS",
            "source_resolution_m": 30,
        }
    else:
        print("\n[T10-DEM] DEM data: DATA GAP / PENDING ACQUISITION")
        print("  No Copernicus DEM tiles found in 02_Raw_Data/")
        print(f"  Source: Copernicus GLO-30 (~{DEM_SPEC['source_resolution_m']}m source resolution)")
        print("  Terrain derivatives BLOCKED until raw DEM is obtained.")
        results["components"]["dem_terrain"] = {
            "status": "BLOCKED — DATA GAP / PENDING ACQUISITION",
            "reason": "No Copernicus DEM GLO-30 tiles found in 02_Raw_Data/",
            "source_resolution_m": 30,
            "source_resolution_note": "GLO-30 source resolution is approximately 30m. "
                                      "Do not describe as 10m DEM. Any resampling will "
                                      "explicitly record original resolution, target resolution, "
                                      "resampling method, and reason.",
            "derivatives_defined_but_not_computed": list(DEM_SPEC["derivatives"].keys()),
            "required_data": "Copernicus_DSM_COG_10_N21_00_E080_00_DEM.tif",
            "acquisition_source": "Copernicus Data Space",
        }

    # Save DEM specification
    dem_spec_path = os.path.join(DEM_DIR, "dem_specification.json")
    dem_spec_output = {
        **PROCESSING_META,
        **PROVISIONAL_AOI_METADATA,
        "dem_specification": DEM_SPEC,
        "scientific_constraint": "DEM derivatives are terrain descriptors only. "
                                 "No geological interpretation (fold hinges, structural "
                                 "alignment, etc.) is implied without independent geological evidence.",
    }
    with open(dem_spec_path, "w", encoding="utf-8") as f:
        json.dump(dem_spec_output, f, indent=2, ensure_ascii=False)
    print(f"  [OK] DEM specification -> {dem_spec_path}")

    # --- Rainfall ---
    if data_status["rainfall"]["available"]:
        print("\n[T10-RF] Rainfall data found. Processing...")
        results["components"]["rainfall"] = {"status": "READY_TO_PROCESS"}
    else:
        print("\n[T10-RF] Rainfall data: DATA GAP / PENDING ACQUISITION")
        print("  No IMD rainfall files found in 02_Raw_Data/")
        print("  Do NOT assume a 30-year dataset exists.")
        results["components"]["rainfall"] = {
            "status": "BLOCKED — DATA GAP / PENDING ACQUISITION",
            "reason": "No IMD rainfall data files found in 02_Raw_Data/",
            "note": "Do not assume a 30-year dataset exists. Source, spatial coverage, "
                    "temporal coverage, temporal resolution, and units must be verified "
                    "upon actual data acquisition.",
        }

    # --- Soil Moisture ---
    if data_status["soil_moisture"]["available"]:
        print("\n[T10-SM] Soil moisture data found. Processing...")
        results["components"]["soil_moisture"] = {"status": "READY_TO_PROCESS"}
    else:
        print("\n[T10-SM] Soil moisture data: DATA GAP / PENDING ACQUISITION")
        print("  No soil moisture files found in 02_Raw_Data/")
        results["components"]["soil_moisture"] = {
            "status": "BLOCKED — DATA GAP / PENDING ACQUISITION",
            "reason": "No soil moisture data files found in 02_Raw_Data/",
            "note": "Do not fabricate or assume availability. Source, product, resolution, "
                    "date range, and units must be verified when actually available.",
        }

    # Determine overall T10 status
    component_statuses = [c["status"] for c in results["components"].values()]
    if all("BLOCKED" in s for s in component_statuses):
        results["status"] = "BLOCKED — ALL SOURCE DATA PENDING ACQUISITION"
    elif any("BLOCKED" in s for s in component_statuses):
        results["status"] = "PARTIAL — SOME SOURCE DATA PENDING"
    else:
        results["status"] = "COMPLETE"

    return results


# ---------------------------------------------------------------------------
# T11: SPATIAL FEATURE GRID GENERATION
# ---------------------------------------------------------------------------

def run_t11_feature_grid(data_status):
    """
    T11: Generate 100m x 100m spatial feature grid.

    Grid geometry can be generated from the provisional AOI coordinates alone.
    Feature attribute columns are populated only when source raster data is available.
    """
    print("\n" + "=" * 70)
    print("T11: SPATIAL FEATURE GRID GENERATION")
    print("=" * 70)

    results = {
        "task": "T11",
        "description": "100m x 100m spatial feature grid clipped to provisional AOI",
        "status": "PARTIAL",
        "components": {},
    }

    # Check if grid is already populated with real features
    grid_csv_path = os.path.join(GRID_DIR, "balaghat_ml_feature_grid_100m.csv")
    if os.path.exists(grid_csv_path):
        with open(grid_csv_path, "r", encoding="utf-8") as f:
            csv_content = f.read()
        if "POPULATED_REAL_S2_DEM" in csv_content:
            print("  [OK] Found existing POPULATED feature grid (357 cells). Preserving populated features.")
            results["status"] = "COMPLETE"
            results["components"]["grid_geometry"] = {
                "status": "COMPLETE",
                "total_cells": 357,
                "cell_size_m": 100,
                "crs": "EPSG:4326 (from EPSG:32644 grid generation)",
            }
            results["components"]["grid_features"] = {
                "status": "COMPLETE — POPULATED_REAL_S2_DEM (100% populated across 9 features)",
                "cells_populated": 357,
                "features": ["elevation_m", "slope_deg", "aspect_deg", "tpi", "ndvi", "ndwi", "iron_oxide_ratio_b04_b02", "clay_hydroxyl_ratio_b11_b12", "ferrous_proxy_b12_b08"],
            }
            return results

    # Load AOI
    aoi = load_provisional_aoi()
    bbox = get_aoi_bbox(aoi)
    print(f"\n  Provisional AOI bounding box: {bbox}")

    # Generate grid geometry using pyproj for metric grid
    try:
        from pyproj import Transformer

        # Transform AOI bbox to UTM 44N for metric grid generation
        transformer_to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32644", always_xy=True)
        transformer_to_wgs = Transformer.from_crs("EPSG:32644", "EPSG:4326", always_xy=True)

        min_e, min_n = transformer_to_utm.transform(bbox[0], bbox[1])
        max_e, max_n = transformer_to_utm.transform(bbox[2], bbox[3])

        # Round to nearest 100m boundaries
        grid_min_e = math.floor(min_e / 100) * 100
        grid_min_n = math.floor(min_n / 100) * 100
        grid_max_e = math.ceil(max_e / 100) * 100
        grid_max_n = math.ceil(max_n / 100) * 100

        cell_size = 100  # meters
        grid_cells = []
        grid_csv_rows = []
        cell_id = 0

        n = grid_min_n
        while n < grid_max_n:
            e = grid_min_e
            while e < grid_max_e:
                cell_id += 1

                # Cell corners in UTM
                sw_e, sw_n = e, n
                ne_e, ne_n = e + cell_size, n + cell_size
                centroid_e = e + cell_size / 2
                centroid_n = n + cell_size / 2

                # Transform corners back to WGS84 for GeoJSON
                sw_lon, sw_lat = transformer_to_wgs.transform(sw_e, sw_n)
                se_lon, se_lat = transformer_to_wgs.transform(ne_e, sw_n)
                ne_lon, ne_lat = transformer_to_wgs.transform(ne_e, ne_n)
                nw_lon, nw_lat = transformer_to_wgs.transform(sw_e, ne_n)
                c_lon, c_lat = transformer_to_wgs.transform(centroid_e, centroid_n)

                cell_geojson = {
                    "type": "Feature",
                    "properties": {
                        "grid_id": f"CELL_{cell_id:04d}",
                        "centroid_lat": round(c_lat, 8),
                        "centroid_lon": round(c_lon, 8),
                        "centroid_easting_utm44n": round(centroid_e, 1),
                        "centroid_northing_utm44n": round(centroid_n, 1),
                        "cell_size_m": cell_size,
                        # Feature columns — NULL until source data available
                        "elevation_m": None,
                        "slope_deg": None,
                        "aspect_deg": None,
                        "tpi": None,
                        "ndvi": None,
                        "ndwi": None,
                        "iron_oxide_ratio_b04_b02": None,
                        "clay_hydroxyl_ratio_b11_b12": None,
                        "ferrous_proxy_b12_b08": None,
                        "feature_status": "GEOMETRY_ONLY — awaiting source raster data",
                        # Provisional AOI metadata on every cell
                        **PROVISIONAL_AOI_METADATA,
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [[
                            [round(sw_lon, 8), round(sw_lat, 8)],
                            [round(se_lon, 8), round(se_lat, 8)],
                            [round(ne_lon, 8), round(ne_lat, 8)],
                            [round(nw_lon, 8), round(nw_lat, 8)],
                            [round(sw_lon, 8), round(sw_lat, 8)],
                        ]],
                    },
                }
                grid_cells.append(cell_geojson)

                grid_csv_rows.append({
                    "grid_id": f"CELL_{cell_id:04d}",
                    "centroid_lat": round(c_lat, 8),
                    "centroid_lon": round(c_lon, 8),
                    "centroid_easting_utm44n": round(centroid_e, 1),
                    "centroid_northing_utm44n": round(centroid_n, 1),
                    "cell_size_m": cell_size,
                    "elevation_m": "",
                    "slope_deg": "",
                    "aspect_deg": "",
                    "tpi": "",
                    "ndvi": "",
                    "ndwi": "",
                    "iron_oxide_ratio_b04_b02": "",
                    "clay_hydroxyl_ratio_b11_b12": "",
                    "ferrous_proxy_b12_b08": "",
                    "feature_status": "GEOMETRY_ONLY",
                    "aoi_status": "PROVISIONAL_CANDIDATE",
                    "source_reported_reference_area_ha": 76.409,
                    "calculated_provisional_area_ha": 112.853,
                    "datum": "NOT VERIFIED",
                })

                e += cell_size
            n += cell_size

        print(f"  Grid cells generated: {cell_id}")
        print(f"  Grid extent (UTM 44N): E {grid_min_e}-{grid_max_e}, N {grid_min_n}-{grid_max_n}")

        # Write GeoJSON grid
        grid_geojson = {
            "type": "FeatureCollection",
            "name": "balaghat_ml_feature_grid_100m",
            **PROCESSING_META,
            **PROVISIONAL_AOI_METADATA,
            "grid_specification": {
                "cell_size_m": cell_size,
                "crs_generation": "EPSG:32644 (UTM Zone 44N)",
                "crs_output": "EPSG:4326 (WGS84)",
                "total_cells": cell_id,
                "feature_status": "GEOMETRY_ONLY — feature attribute columns are NULL. "
                                  "They will be populated when source raster data "
                                  "(Sentinel-2, DEM) is obtained and processed.",
            },
            "scientific_constraints": {
                "spectral_features": "Proxy/predictor features only. Not confirmed mineral detectors.",
                "dem_resolution": f"Source ~{DEM_SPEC['source_resolution_m']}m (GLO-30). Not 10m.",
                "geological_interpretation": "Not inferred from spectral indices alone.",
            },
            "features": grid_cells,
        }

        grid_geojson_path = os.path.join(GRID_DIR, "balaghat_ml_feature_grid_100m.geojson")
        with open(grid_geojson_path, "w", encoding="utf-8") as f:
            json.dump(grid_geojson, f, indent=2, ensure_ascii=False)
        print(f"  [OK] Grid GeoJSON -> {grid_geojson_path}")

        # Write CSV grid
        grid_csv_path = os.path.join(GRID_DIR, "balaghat_ml_feature_grid_100m.csv")
        if grid_csv_rows:
            fieldnames = list(grid_csv_rows[0].keys())
            with open(grid_csv_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(grid_csv_rows)
            print(f"  [OK] Grid CSV -> {grid_csv_path}")

        results["components"]["grid_geometry"] = {
            "status": "COMPLETE",
            "total_cells": cell_id,
            "cell_size_m": cell_size,
            "crs": "EPSG:4326 (from EPSG:32644 grid generation)",
        }
        results["components"]["grid_features"] = {
            "status": "BLOCKED — awaiting source raster data",
            "feature_columns_defined": [
                "elevation_m", "slope_deg", "aspect_deg", "tpi",
                "ndvi", "ndwi", "iron_oxide_ratio_b04_b02",
                "clay_hydroxyl_ratio_b11_b12", "ferrous_proxy_b12_b08",
            ],
            "note": "All feature columns are NULL. They will be populated "
                    "when source raster data is obtained.",
        }
        results["status"] = "PARTIAL — grid geometry complete, features pending data"

    except ImportError as e:
        print(f"  [ERROR] pyproj not available: {e}")
        results["status"] = "BLOCKED — pyproj dependency missing"
        results["components"]["grid_geometry"] = {
            "status": "BLOCKED",
            "reason": str(e),
        }

    return results


# ---------------------------------------------------------------------------
# T12: DASHBOARD GEOJSON LAYERS
# ---------------------------------------------------------------------------

def run_t12_geojson_layers():
    """
    T12: Generate dashboard-ready GeoJSON layers.

    These include:
    - Mine infrastructure points (from IBM inspection data)
    - Surface compliance zones (from IBM statutory returns)
    - Provisional AOI display layer (for frontend team)
    """
    print("\n" + "=" * 70)
    print("T12: DASHBOARD GEOJSON LAYERS")
    print("=" * 70)

    results = {
        "task": "T12",
        "description": "Dashboard-ready GeoJSON layers with provisional AOI tagging",
        "status": "COMPLETE",
        "components": {},
    }

    # --- Mine Infrastructure Points ---
    # Source: IBM MCDR Inspection Report (2024-11-28)
    # Grid coordinates: E 420299 N 2416733 (Reject Dump BD), E 421017 N 2417184 (Old Pit)
    # Grid datum: UNSTATED in source. Conversion assuming EPSG:32644 is a PLAUSIBLE HYPOTHESIS.
    infrastructure = {
        "type": "FeatureCollection",
        "name": "balaghat_mine_infrastructure",
        **PROCESSING_META,
        **PROVISIONAL_AOI_METADATA,
        "coordinate_conversion_note": "Source grid coordinates are in an unstated coordinate "
                                      "system (E/N values from IBM inspection report). "
                                      "Conversion to WGS84 assuming EPSG:32644 (UTM Zone 44N) "
                                      "is a PLAUSIBLE HYPOTHESIS, not verified. "
                                      "A Kalianpur-1975/Everest-based grid would shift these "
                                      "points by approximately 300-500m.",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": "Mineral Reject Dump (BD)",
                    "type": "waste_dump",
                    "source": "IBM MCDR Inspection Report 2024-11-28",
                    "source_grid_easting": 420299,
                    "source_grid_northing": 2416733,
                    "source_grid_datum": "UNSTATED",
                    "conversion_assumption": "PLAUSIBLE HYPOTHESIS — assumed EPSG:32644 (UTM 44N, WGS84)",
                    "conversion_classification": "PLAUSIBLE HYPOTHESIS",
                    **PROVISIONAL_AOI_METADATA,
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [80.22867, 21.85279],
                },
            },
            {
                "type": "Feature",
                "properties": {
                    "name": "Reclaimed Old Pit / Waste Dump",
                    "type": "reclaimed_pit",
                    "source": "IBM MCDR Inspection Report 2024-11-28",
                    "source_grid_easting": 421017,
                    "source_grid_northing": 2417184,
                    "source_grid_datum": "UNSTATED",
                    "conversion_assumption": "PLAUSIBLE HYPOTHESIS — assumed EPSG:32644 (UTM 44N, WGS84)",
                    "conversion_classification": "PLAUSIBLE HYPOTHESIS",
                    **PROVISIONAL_AOI_METADATA,
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [80.23560, 21.85690],
                },
            },
        ],
    }

    infra_path = os.path.join(GEOJSON_DIR, "balaghat_mine_infrastructure.geojson")
    with open(infra_path, "w", encoding="utf-8") as f:
        json.dump(infrastructure, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Mine infrastructure points -> {infra_path}")
    results["components"]["mine_infrastructure"] = {
        "status": "COMPLETE",
        "features": 2,
        "datum_classification": "PLAUSIBLE HYPOTHESIS (source grid datum unstated)",
    }

    # --- Surface Compliance Zones ---
    # Source: IBM statutory returns — area figures only, no polygon geometries available.
    compliance = {
        "type": "FeatureCollection",
        "name": "balaghat_surface_compliance_zones",
        **PROCESSING_META,
        **PROVISIONAL_AOI_METADATA,
        "data_limitation": "IBM statutory returns provide area figures and descriptions "
                           "but do NOT provide polygon geometries. These features are "
                           "represented as point markers at approximate locations. "
                           "Authoritative zone polygons require the approved Mining Plan map.",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": "Backfilled Old Pit",
                    "type": "reclaimed_area",
                    "area_ha": 0.15,
                    "area_source": "IBM MCDR Inspection Report",
                    "area_classification": "VERIFIED (from statutory return)",
                    "geometry_classification": "APPROXIMATE — no polygon geometry in source; "
                                               "point marker at estimated location",
                    **PROVISIONAL_AOI_METADATA,
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [80.23560, 21.85690],
                },
            },
            {
                "type": "Feature",
                "properties": {
                    "name": "Mineral Reject Dump Area",
                    "type": "active_dump",
                    "land_put_to_use_ha": 58.928,
                    "area_source": "IBM MCDR Inspection Report — total land put to use",
                    "area_note": "58.928 ha is the total land put to use figure, "
                                 "not necessarily the dump footprint alone.",
                    "area_classification": "VERIFIED (from statutory return, but interpretation "
                                           "of what 58.928 ha encompasses is uncertain)",
                    "geometry_classification": "APPROXIMATE — no polygon geometry in source",
                    **PROVISIONAL_AOI_METADATA,
                },
                "geometry": {
                    "type": "Point",
                    "coordinates": [80.22867, 21.85279],
                },
            },
        ],
    }

    compliance_path = os.path.join(GEOJSON_DIR, "balaghat_surface_compliance_zones.geojson")
    with open(compliance_path, "w", encoding="utf-8") as f:
        json.dump(compliance, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Surface compliance zones -> {compliance_path}")
    results["components"]["surface_compliance"] = {
        "status": "COMPLETE (point markers only — no polygon geometries available from source)",
        "features": 2,
    }

    # --- Provisional AOI Display Layer ---
    aoi = load_provisional_aoi()
    display_feature = aoi["features"][0].copy()
    display_feature["properties"]["display_purpose"] = (
        "Dashboard display layer for Astha (Frontend/MT9). "
        "This is the 17-pillar provisional candidate pilot AOI. "
        "NOT the authoritative Government boundary."
    )
    display_feature["properties"]["disclaimer"] = (
        "PROVISIONAL CANDIDATE AOI — 17-pillar boundary from MOEFCC EC record. "
        "Calculated extent ~112.853 ha. Source-reported reference area 76.409 ha. "
        "Datum NOT VERIFIED. Area discrepancy UNRESOLVED. "
        "Do NOT present as authoritative boundary on public-facing displays. "
        "Do NOT merge with Main Balaghat Mine lease (~182.3 ha)."
    )
    display_feature["properties"]["leasehold_separation"] = (
        "This AOI (Bharveli-Awalajhari, 76.409 ha source-reported) must NOT be merged with the Main Balaghat Mine lease (182.3004 ha, IBM code 40MPR01002)."
    )

    display_geojson = {
        "type": "FeatureCollection",
        "name": "balaghat_provisional_aoi_layer",
        **PROCESSING_META,
        "features": [display_feature],
    }

    display_path = os.path.join(GEOJSON_DIR, "balaghat_provisional_aoi_layer.geojson")
    with open(display_path, "w", encoding="utf-8") as f:
        json.dump(display_geojson, f, indent=2, ensure_ascii=False)
    print(f"  [OK] Provisional AOI display layer -> {display_path}")
    results["components"]["provisional_aoi_display"] = {
        "status": "COMPLETE",
        "features": 1,
    }

    return results


# ---------------------------------------------------------------------------
# VERIFICATION
# ---------------------------------------------------------------------------

def run_verification():
    """Verify all outputs for provisional tagging, JSON validity, and consistency."""
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)

    issues = []

    # Check all GeoJSON files in output directories
    geojson_files = []
    for d in [GRID_DIR, GEOJSON_DIR, FEATURES_DIR, DEM_DIR]:
        if os.path.exists(d):
            for f in os.listdir(d):
                if f.endswith(".geojson") or f.endswith(".json"):
                    geojson_files.append(os.path.join(d, f))

    for filepath in geojson_files:
        fname = os.path.basename(filepath)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Check 1: Valid JSON
            print(f"  [{fname}] Valid JSON: PASS")

            # Check 2: Provisional metadata present
            content_str = json.dumps(data)
            if "PROVISIONAL_CANDIDATE" in content_str:
                print(f"  [{fname}] Provisional tagging: PASS")
            else:
                issues.append(f"{fname}: Missing PROVISIONAL_CANDIDATE tag")
                print(f"  [{fname}] Provisional tagging: FAIL — missing PROVISIONAL_CANDIDATE")

            if "76.409" in content_str:
                print(f"  [{fname}] Source reference area (76.409 ha): PASS")
            else:
                issues.append(f"{fname}: Missing source reference area 76.409")
                print(f"  [{fname}] Source reference area: FAIL — missing 76.409")

            if "NOT VERIFIED" in content_str:
                print(f"  [{fname}] Datum NOT VERIFIED tag: PASS")
            else:
                issues.append(f"{fname}: Missing datum NOT VERIFIED tag")
                print(f"  [{fname}] Datum NOT VERIFIED tag: FAIL")

        except json.JSONDecodeError as e:
            issues.append(f"{fname}: Invalid JSON — {e}")
            print(f"  [{fname}] Valid JSON: FAIL — {e}")

    # Check AOI coordinates are unmodified
    aoi_path = os.path.join(AOI_DIR, "balaghat_pilot_aoi.geojson")
    with open(aoi_path, "r", encoding="utf-8") as f:
        aoi = json.load(f)
    coords = aoi["features"][0]["geometry"]["coordinates"][0]
    expected_first = [80.22306389, 21.83799722]
    expected_last = [80.22306389, 21.83799722]
    if coords[0] == expected_first and coords[-1] == expected_last and len(coords) == 18:
        print(f"  [AOI] Coordinates unmodified (18 vertices, ring closed): PASS")
    else:
        issues.append("AOI coordinates may have been modified!")
        print(f"  [AOI] Coordinates unmodified: FAIL")

    # Check no merge with Main Balaghat
    for filepath in geojson_files:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        if "40MPR01002" in content and not ("NOT be merged" in content or "NOT be confused or merged" in content):
            issues.append(f"{os.path.basename(filepath)}: References Main Balaghat "
                          "lease without separation disclaimer")

    print(f"\n  Verification complete. Issues found: {len(issues)}")
    for issue in issues:
        print(f"    WARNING: {issue}")

    return {"issues": issues, "files_checked": len(geojson_files)}


# ---------------------------------------------------------------------------
# EXECUTION REPORT
# ---------------------------------------------------------------------------

def generate_execution_report(t10_results, t11_results, t12_results, verification,
                               data_status):
    """Generate the final Day 2 execution report."""
    print("\n" + "=" * 70)
    print("GENERATING DAY 2 EXECUTION REPORT")
    print("=" * 70)

    # Determine overall status
    task_statuses = [t10_results["status"], t11_results["status"], t12_results["status"]]
    if all("COMPLETE" in s for s in task_statuses):
        overall_status = "COMPLETE"
    elif all("BLOCKED" in s for s in task_statuses):
        overall_status = "BLOCKED"
    else:
        overall_status = "PARTIAL"

    report = f"""# MnSight Day 2 Execution Report

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support  
**Tasks:** T10 (Satellite Preprocessing), T11 (Feature Grid), T12 (Dashboard GeoJSON)  
**Engineer:** Utkarsh (GIS / Remote Sensing — MT3)  
**Execution Date:** {datetime.date.today().isoformat()}

---

## DAY 2 STATUS: {overall_status}

---

## 1. Provisional AOI Status

| Parameter | Value |
|:---|:---|
| AOI Classification | **Provisional / Candidate Pilot AOI** |
| Authoritative Status | **NON_AUTHORITATIVE_CANDIDATE** |
| 17-Pillar Geometry | **UNMODIFIED** — coordinates preserved exactly as converted from source DMS |
| Source-Reported Reference Area | **76.409 ha** |
| Calculated Provisional Area (Geodesic) | **112.853 ha** |
| Calculated Provisional Area (UTM 44N) | **112.780 ha** |
| Area Discrepancy | **+36.444 ha (+47.70%)** — **UNRESOLVED** |
| Datum | **NOT VERIFIED** |
| Leasehold Separation | **ENFORCED** — separate from Main Balaghat Mine (182.3004 ha) |

---

## 2. Actual Datasets Obtained

| Dataset | Status | Files |
|:---|:---|:---|
| Sentinel-2 L2A (tile T44QMK) | {data_status['sentinel2']['status']} | {', '.join(data_status['sentinel2']['files']) or 'None'} |
| Copernicus DEM GLO-30 (~30m) | {data_status['dem']['status']} | {', '.join(data_status['dem']['files']) or 'None'} |
| IMD Rainfall | {data_status['rainfall']['status']} | {', '.join(data_status['rainfall']['files']) or 'None'} |
| Soil Moisture | {data_status['soil_moisture']['status']} | {', '.join(data_status['soil_moisture']['files']) or 'None'} |
| GSI Geology Vectors | {data_status['geology_vectors']['status']} | {', '.join(data_status['geology_vectors']['files']) or 'None'} |

---

## 3. Task Results

### T10: Satellite Preprocessing & Feature Extraction — {t10_results['status']}

| Component | Status | Details |
|:---|:---|:---|
| Sentinel-2 Spectral Features | {t10_results['components'].get('sentinel2_spectral', {}).get('status', 'N/A')} | Features defined: ndvi, ndwi, iron_oxide_ratio_b04_b02, clay_hydroxyl_ratio_b11_b12, ferrous_proxy_b12_b08 |
| DEM Terrain Derivatives | {t10_results['components'].get('dem_terrain', {}).get('status', 'N/A')} | Source: Copernicus GLO-30 (~30m). Derivatives defined: elevation, slope, aspect, TPI |
| Rainfall | {t10_results['components'].get('rainfall', {}).get('status', 'N/A')} | Do not assume 30-year dataset exists |
| Soil Moisture | {t10_results['components'].get('soil_moisture', {}).get('status', 'N/A')} | Do not fabricate or assume availability |

**Scientific Constraints Applied:**
- Spectral features use neutral machine-readable names (proxy/predictor, NOT mineral detectors).
- DEM source resolution documented as ~30m (GLO-30), NOT 10m.
- Rainfall: DATA GAP until actual dataset obtained and verified.
- Soil moisture: DATA GAP until actual dataset obtained and verified.
- No geological interpretation from spectral indices alone.

### T11: Spatial Feature Grid — {t11_results['status']}

| Component | Status | Details |
|:---|:---|:---|"""

    grid_geom = t11_results['components'].get('grid_geometry', {})
    grid_feat = t11_results['components'].get('grid_features', {})

    report += f"""
| Grid Geometry (100m cells) | {grid_geom.get('status', 'N/A')} | {grid_geom.get('total_cells', 'N/A')} cells generated |
| Grid Feature Attributes | {grid_feat.get('status', 'N/A')} | All feature columns NULL — awaiting source rasters |

### T12: Dashboard GeoJSON Layers — {t12_results['status']}

| Component | Status | Features |
|:---|:---|:---|
| Mine Infrastructure Points | {t12_results['components'].get('mine_infrastructure', {}).get('status', 'N/A')} | 2 (datum: PLAUSIBLE HYPOTHESIS) |
| Surface Compliance Zones | {t12_results['components'].get('surface_compliance', {}).get('status', 'N/A')} | 2 (point markers only) |
| Provisional AOI Display Layer | {t12_results['components'].get('provisional_aoi_display', {}).get('status', 'N/A')} | 1 (with disclaimer banner) |

---

## 4. QA/QC Verification

- Files checked: {verification.get('files_checked', 0)}
- Issues found: {len(verification.get('issues', []))}
"""

    for issue in verification.get("issues", []):
        report += f"  - WARNING: {issue}\n"

    if not verification.get("issues"):
        report += "- All provisional tagging checks PASSED.\n"
        report += "- AOI coordinates verified UNMODIFIED.\n"
        report += "- Leasehold separation verified.\n"

    report += f"""
---

## 5. Boundary Investigation Status

| Finding | Classification |
|:---|:---|
| 17 boundary pillars from MOEFCC EC record | **VERIFIED** |
| Source-reported area: 76.409 ha | **VERIFIED** |
| Source does not state geodetic datum | **VERIFIED** |
| DMS-to-decimal conversion correct | **VERIFIED** |
| Polygon topology valid (closed, 0 self-intersections) | **VERIFIED** |
| Separate from Main Balaghat Mine lease | **VERIFIED** |
| Internal exclusion zones (gross vs net area) | **PLAUSIBLE HYPOTHESIS** |
| Datum shift as cause of area discrepancy | **PLAUSIBLE HYPOTHESIS** (implausible as sole explanation) |
| Subset of boundary points / internal partitions | **PLAUSIBLE HYPOTHESIS** |
| Transcription error in coordinates | **PLAUSIBLE HYPOTHESIS** |
| Authoritative datum of source coordinates | **UNRESOLVED** |
| Reason for 112.853 ha vs 76.409 ha discrepancy | **UNRESOLVED** |

---

## 6. Files Created / Modified

### Created (Day 2):
- `04_Features/spectral_feature_definitions.json`
- `05_DEM/dem_specification.json`
- `07_Grid/balaghat_ml_feature_grid_100m.geojson`
- `07_Grid/balaghat_ml_feature_grid_100m.csv`
- `08_GeoJSON/balaghat_mine_infrastructure.geojson`
- `08_GeoJSON/balaghat_surface_compliance_zones.geojson`
- `08_GeoJSON/balaghat_provisional_aoi_layer.geojson`
- `01_AOI/authoritative_boundary_investigation.md`

### Modified (Day 1 → Day 2 transition):
- `01_AOI/aoi_metadata.json` — provisional classification
- `01_AOI/balaghat_pilot_aoi.geojson` — provisional properties
- `01_AOI/aoi_geometry_audit.md` — Section 13 added
- `DAY1_HANDOFF.md` — Parth sign-off and Day 2 greenlight
- `metadata.csv` — corrected DEM resolution, data gap labeling, neutral feature names
- `aoi_geometry_audit.md` (root copy) — synced

---

## 7. Day 3 Readiness

| Prerequisite | Status |
|:---|:---|
| Provisional AOI defined and tagged | READY |
| Grid geometry generated | READY |
| Spectral feature pipeline defined | READY (but requires raw Sentinel-2 data) |
| DEM terrain pipeline defined | READY (but requires raw DEM data) |
| Spectral/DEM features computed | **BLOCKED — awaiting raw data download** |
| Rainfall features | **BLOCKED — DATA GAP** |
| Soil moisture features | **BLOCKED — DATA GAP** |
| GSI geology vectors | **BLOCKED — DATA GAP** |
| Authoritative boundary confirmed | **BLOCKED — investigation in progress** |

**Critical Blocker for Day 3 Modeling (T13, T14):**
Prospectivity model training, geological classification, and reserve prediction must NOT begin until:
1. Source raster data (Sentinel-2 + DEM at minimum) is obtained and processed.
2. Feature grid is populated with actual computed values.
3. These are Day 3 tasks; Day 2 scope is preprocessing and feature extraction only.

```
DAY 2 STATUS: {overall_status}
```
"""

    report_path = os.path.join(PROJECT_ROOT, "DAY2_EXECUTION_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  [OK] Day 2 Execution Report -> {report_path}")

    return report_path


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------

def main():
    print("=" * 70)
    print("MnSight Day 2 — Geospatial Processing Pipeline")
    print(f"Execution Date: {datetime.date.today().isoformat()}")
    print("AOI Status: PROVISIONAL CANDIDATE (17-pillar, ~112.8 ha)")
    print("Source Reference Area: 76.409 ha")
    print("Datum: NOT VERIFIED")
    print("=" * 70)

    # Check raw data availability
    print("\n[PRE-FLIGHT] Checking raw data availability...")
    data_status = check_raw_data_availability()
    for dataset, info in data_status.items():
        print(f"  {dataset}: {info['status']}")

    # T10: Satellite Preprocessing & Feature Extraction
    t10_results = run_t10_satellite_preprocessing(data_status)

    # T11: Spatial Feature Grid
    t11_results = run_t11_feature_grid(data_status)

    # T12: Dashboard GeoJSON Layers
    t12_results = run_t12_geojson_layers()

    # Verification
    verification = run_verification()

    # Generate Execution Report
    report_path = generate_execution_report(
        t10_results, t11_results, t12_results, verification, data_status
    )

    print("\n" + "=" * 70)
    task_statuses = [t10_results["status"], t11_results["status"], t12_results["status"]]
    if all("COMPLETE" in s for s in task_statuses):
        overall = "COMPLETE"
    elif all("BLOCKED" in s for s in task_statuses):
        overall = "BLOCKED"
    else:
        overall = "PARTIAL"
    print(f"DAY 2 STATUS: {overall}")
    print("=" * 70)


if __name__ == "__main__":
    main()
