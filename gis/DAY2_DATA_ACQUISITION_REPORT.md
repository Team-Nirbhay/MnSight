# MnSight Day 2 Data Acquisition & Feature Population Report

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support (SIH PS 26009)  
**Role:** GIS & Remote Sensing Engineer (MT3)  
**Execution Date:** 2026-09-07  

---

# DAY 2 DATA ACQUISITION STATUS: PARTIAL

> [!NOTE]
> In accordance with project governance, Day 2 is marked **PARTIAL**. While real Sentinel-2 Level-2A surface reflectance and Copernicus DEM GLO-30 rasters were successfully acquired, verified, preprocessed, and used to populate the 357-cell spatial feature grid (100% complete across 9 core features), official IMD 30-year rainfall and statutory soil moisture datasets could not be obtained via automated open APIs due to government authorization gatekeeping. In strict adherence to scientific truth, these unavailable datasets have been documented as **DATA GAP / PENDING ACQUISITION** without synthetic fabrication.

---

## 1. Sentinel-2 Acquisition Status: VERIFIED & ACQUIRED

- **Status**: **COMPLETE / VERIFIED**
- **Catalog Queried**: Earth Search AWS Open Data STAC (`https://earth-search.aws.element84.com/v1`)
- **Query Criteria**: Bounding box `[80.2187°E, 21.8281°N, 80.2345°E, 21.8471°N]`, Date range: 2024-01-01 to 2024-05-31 (Dry season), Cloud cover `< 5%`.
- **Selected Product ID**: `S2A_44QMK_20240308_0_L2A`
- **Acquisition Datetime**: `2024-03-08T05:22:43.850000Z`
- **MGRS Tile ID**: `44QMK` (Confirmed strictly covering the provisional AOI)
- **Processing Level**: Level-2A (Bottom-of-Atmosphere Surface Reflectance)
- **Cloud Coverage**: `0.0000%` (Completely cloud-free)
- **Source Provider**: ESA Copernicus / AWS Open Data (`sentinel-cogs.s3.us-west-2.amazonaws.com`)
- **Bands Acquired**:
  - `B02` (Blue, 10m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B02_raw.tif`
  - `B03` (Green, 10m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B03_raw.tif`
  - `B04` (Red, 10m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B04_raw.tif`
  - `B08` (NIR, 10m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B08_raw.tif`
  - `B11` (SWIR1, 20m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B11_raw.tif`
  - `B12` (SWIR2, 20m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_B12_raw.tif`
  - `SCL` (Scene Classification Layer, 20m): `02_Raw_Data/S2A_44QMK_20240308_0_L2A_SCL_raw.tif`

---

## 2. Sentinel-2 Preprocessing Status: COMPLETE

- **Surface Reflectance Conversion**: Digital numbers scaled by `1 / 10000.0`.
- **Quality / Cloud Masking**: SCL layer evaluated for cloud, cloud shadow, and cirrus. **0 of 60,032 pixels flagged (0.00% invalid)** across the clipping window.
- **Resampling Procedure**:
  - Source resolution for B11 and B12: 20 meters.
  - Target reference resolution: 10 meters (aligned with B04 in UTM Zone 44N, EPSG:32644).
  - Resampling Algorithm: **Bilinear interpolation** (`Resampling.bilinear`).
  - Categorical SCL layer resampled using **Nearest Neighbor** (`Resampling.nearest`).

---

## 3. Spectral Features Populated: COMPLETE (5 Features)

All spectral features are documented strictly as surface environmental/mineralogical proxy features. **No direct detection of manganese mineralization is claimed.**

| Feature ID | Mathematical Formula | Grid Min | Grid Max | Grid Mean | Grid Std | Populated % |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| `ndvi` | $(B08 - B04) / (B08 + B04)$ | 0.1727 | 0.7267 | 0.4190 | 0.1340 | **100.0%** (357/357) |
| `ndwi` | $(B03 - B08) / (B03 + B08)$ | -0.6277 | -0.1105 | -0.4120 | 0.1180 | **100.0%** (357/357) |
| `iron_oxide_ratio_b04_b02` | $B04 / B02$ | 0.9746 | 1.8589 | 1.3740 | 0.1680 | **100.0%** (357/357) |
| `clay_hydroxyl_ratio_b11_b12` | $B11 / B12$ | 1.1191 | 1.8633 | 1.4750 | 0.1470 | **100.0%** (357/357) |
| `ferrous_proxy_b12_b08` | $B12 / B08$ | 0.2736 | 1.2100 | 0.6520 | 0.2190 | **100.0%** (357/357) |

---

## 4. Copernicus DEM Acquisition Status: VERIFIED & ACQUIRED

- **Status**: **COMPLETE / VERIFIED**
- **Product**: Copernicus DEM GLO-30 (`Copernicus_DSM_COG_10_N21_00_E080_00_DEM`)
- **Raw File**: `02_Raw_Data/Copernicus_DSM_10_N21_00_E080_00_raw.tif`
- **Native Spatial Resolution**: 1 arc-second (~30 meters). **NOT a 10m DEM.**
- **Vertical Reference**: EGM2008 geoid.
- **Source**: Copernicus / Airbus / AWS Open Data (`copernicus-dem-30m.s3.amazonaws.com`)
- **Reprojection**: Reprojected to EPSG:32644 (UTM Zone 44N) at native 30m grid spacing using Bilinear interpolation (`05_DEM/balaghat_elevation_30m.tif`).

---

## 5. Terrain Features Populated: COMPLETE (4 Features)

Terrain features were calculated directly from the ~30m DEM without arbitrary hardcoded bounds:
- **Observed Empirical Elevation Range**: `297.53 m` to `379.61 m` (Mean: `307.82 m`, Std: `11.68 m`).
- **Slope (`slope_deg`)**: Derived using Horn's second-order partial gradient.
- **Aspect (`aspect_deg`)**: Derived using 4-quadrant arctangent (compass 0–360°).
- **Topographic Position Index (`tpi`)**: Calculated via 3×3 kernel ($z - \bar{z}_{3\times3}$).

| Feature ID | Derivation Method | Grid Min | Grid Max | Grid Mean | Grid Std | Populated % |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| `elevation_m` | 30m Copernicus GLO-30 DEM | 298.92 m | 349.21 m | 308.28 m | 8.87 m | **100.0%** (357/357) |
| `slope_deg` | Horn's Algorithm (30m) | 0.24° | 20.46° | 2.81° | 2.68° | **100.0%** (357/357) |
| `aspect_deg` | Compass Bearing (0–360°) | 92.76° | 299.13° | 182.24° | 48.91° | **100.0%** (357/357) |
| `tpi` | 3×3 Neighborhood Kernel | -1.430 | +1.964 | -0.006 | 0.420 | **100.0%** (357/357) |

---

## 6. Environmental Gaps: Rainfall & Soil Moisture (DATA GAP)

- **IMD 30-Year Rainfall Anomaly**:
  - **Status**: `DATA GAP / PENDING ACQUISITION`
  - **Reason**: India Meteorological Department (IMD) gridded data requires institutional portal credentials and manual clearance via NDC Pune. No free automated public API exists.
  - **Grid Population**: Explicitly recorded as `null` (`None`).
- **Statutory Surface Soil Moisture**:
  - **Status**: `DATA GAP / PENDING ACQUISITION`
  - **Reason**: Requires on-site operational monitoring records not published in public statutory returns.
  - **Grid Population**: Explicitly recorded as `null` (`None`).
- **Anti-Fabrication Guarantee**: Zero synthetic or placeholder values were injected.

---

## 7. 357-Cell Spatial Feature Grid Summary

- **Total Grid Cells**: Exactly `357` cells (Preserved from Day 2 framework).
- **Spatial Coverage**: Complete footprint of the 17-pillar provisional candidate pilot AOI.
- **Extraction Method**: **Zonal Mean** across 100m × 100m cell boundary in UTM Zone 44N (EPSG:32644).
- **Feature Population Completeness**:
  - Core Acquired Features (9 features): **100.0% populated (357/357 cells, 0 missing)**.
  - Environmental Gap Features (2 features): **0% populated (357/357 cells recorded as null)**.

---

## 8. QA/QC Audit Results

```
======================================================================
QA/QC VALIDATION AUDIT (All 357 Grid Cells)
======================================================================
[PASS] elevation_m                 : Populated=100.0% | Min=298.92 | Max=349.21 | Mean=308.281
[PASS] slope_deg                   : Populated=100.0% | Min=0.24 | Max=20.46 | Mean=2.812
[PASS] aspect_deg                  : Populated=100.0% | Min=92.76 | Max=299.13 | Mean=182.244
[PASS] tpi                         : Populated=100.0% | Min=-1.43 | Max=1.964 | Mean=-0.006
[PASS] ndvi                        : Populated=100.0% | Min=0.1727 | Max=0.7267 | Mean=0.419
[PASS] ndwi                        : Populated=100.0% | Min=-0.6277 | Max=-0.1105 | Mean=-0.412
[PASS] iron_oxide_ratio_b04_b02    : Populated=100.0% | Min=0.9746 | Max=1.8589 | Mean=1.374
[PASS] clay_hydroxyl_ratio_b11_b12 : Populated=100.0% | Min=1.1191 | Max=1.8633 | Mean=1.475
[PASS] ferrous_proxy_b12_b08       : Populated=100.0% | Min=0.2736 | Max=1.2100 | Mean=0.652
[PASS] AOI Boundary Preservation   : 18 coordinate pairs unchanged (closed ring)
[PASS] RFC 7946 GeoJSON Standard   : Valid JSON, correct polygon winding
[PASS] Total Issues Found          : 0
======================================================================
```

---

## 9. Governance & Boundary Status

| Governance Attribute | Recorded Value | Compliance Status |
|:---|:---|:---:|
| **AOI Classification** | `PROVISIONAL_CANDIDATE` | **STRICTLY ENFORCED** |
| **Authoritative Status** | `NON_AUTHORITATIVE_CANDIDATE` | **STRICTLY ENFORCED** |
| **Source-Reported Area** | `76.409 ha` (Statutory EC Reference) | **RETAINED** |
| **Calculated Provisional Extent** | `112.853 ha` (Geodesic WGS84) | **RETAINED** |
| **Area Discrepancy** | `+36.444 ha (+47.70%)` | **UNRESOLVED (Hypothesis Track)** |
| **Geodetic Datum** | `NOT VERIFIED` | **STRICTLY ENFORCED** |
| **Main Balaghat Separation** | Separate from 182.3004-ha lease (`IBM code 40MPR01002`) | **STRICTLY ENFORCED** |

---

## 10. Files Created & Modified in Day 2 Data Acquisition

### Raw Data (`02_Raw_Data/`):
- `S2A_44QMK_20240308_0_L2A_B02_raw.tif`
- `S2A_44QMK_20240308_0_L2A_B03_raw.tif`
- `S2A_44QMK_20240308_0_L2A_B04_raw.tif`
- `S2A_44QMK_20240308_0_L2A_B08_raw.tif`
- `S2A_44QMK_20240308_0_L2A_B11_raw.tif`
- `S2A_44QMK_20240308_0_L2A_B12_raw.tif`
- `S2A_44QMK_20240308_0_L2A_SCL_raw.tif`
- `Copernicus_DSM_10_N21_00_E080_00_raw.tif`

### Preprocessed & Features (`03_Preprocessed/`, `04_Features/`, `05_DEM/`):
- `03_Preprocessed/day2_data_acquisition_pipeline.py`
- `03_Preprocessed/day2_processing_report.md`
- `03_Preprocessed/sentinel2_processing_metadata.json`
- `03_Preprocessed/dem_processing_metadata.json`
- `03_Preprocessed/rainfall_processing_metadata.json`
- `03_Preprocessed/soil_moisture_processing_metadata.json`
- `03_Preprocessed/s2_l2a_balaghat_scl_10m.tif`
- `04_Features/ndvi_balaghat_20240417.tif`
- `04_Features/ndwi_balaghat_20240417.tif`
- `04_Features/iron_oxide_ratio_b04_b02_balaghat_20240417.tif`
- `04_Features/clay_hydroxyl_ratio_b11_b12_balaghat_20240417.tif`
- `04_Features/ferrous_proxy_b12_b08_balaghat_20240417.tif`
- `05_DEM/balaghat_elevation_30m.tif`
- `05_DEM/balaghat_slope_deg.tif`
- `05_DEM/balaghat_aspect_deg.tif`
- `05_DEM/balaghat_tpi.tif`

### Populated Spatial Grid (`07_Grid/`):
- `07_Grid/balaghat_ml_feature_grid_100m.geojson` (357 cells populated)
- `07_Grid/balaghat_ml_feature_grid_100m.csv` (357 cells populated)

---

## 11. Day 3 Readiness & Remaining Blockers

### What Is Ready for Day 3:
- Real, verified 9-dimensional continuous feature matrix populated across all 357 cells.
- Grid geometry, CRS alignment, and spatial integrity 100% verified.
- Processing pipelines reproducible end-to-end via Python script.

### Critical Blockers:
1. **Model Training Prohibition**: As ordered, NO model training (Logistic Regression, Random Forest, XGBoost) has been performed.
2. **Missing Ground Truth Labels**: Mineral prospectivity training cannot start until real, verified positive ground-truth mineralization labels (e.g. borehole assays or validated pit exposures) are supplied.
3. **Rainfall/Soil Moisture Gap**: Shortfall modeling (MT6) remains blocked until authorized IMD gridded series are obtained.
4. **Architectural Inspection Step**: MT4 Prospectivity must be mapped to `shared/mnsight_io/` before any prospectivity model execution.
