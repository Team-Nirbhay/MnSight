# MnSight Day 2 Geospatial Processing & Feature Extraction Report

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support  
**Module:** GIS & Remote Sensing (MT3)  
**Date:** 2026-09-07  
**Execution Script:** `MnSight_GIS/03_Preprocessed/day2_data_acquisition_pipeline.py`  
**Status:** **PARTIAL** (Sentinel-2 & Copernicus DEM verified & populated; Rainfall & Soil Moisture recorded as DATA GAP)

---

## 1. Executive Summary

Day 2 data acquisition and feature extraction has transitioned the MnSight GIS foundation from a purely geometric framework into an empirically populated geospatial feature matrix. Real, verified Earth observation datasets have been acquired, preprocessed, and extracted across the **357-cell 100m spatial feature grid** covering the 17-pillar Bharveli–Awalajhari provisional candidate pilot AOI.

All operations adhered strictly to the established scientific and governance constraints:
1. **AOI Governance**: Geometry remained unmodified (17 vertices preserved); classified strictly as `PROVISIONAL_CANDIDATE` (calculated extent ~112.853 ha vs `76.409 ha` source-reported reference area). Datum remains `NOT VERIFIED`.
2. **Leasehold Separation**: Separation from the 182.3004-ha Main Balaghat Mine lease (`IBM code 40MPR01002`) maintained across all outputs.
3. **No Synthetic Data**: Absolutely zero fabricated or synthetic raster values. Unavailable datasets are honestly documented as `DATA GAP / PENDING ACQUISITION`.
4. **No Premature Modeling**: No prospectivity model training (Logistic Regression, Random Forest, XGBoost) was initiated.

---

## 2. Sentinel-2 Level-2A Surface Reflectance Acquisition & Preprocessing

### 2.1 Scene Verification & Selection
Rather than accepting pre-assumed identifiers, the STAC catalog (`https://earth-search.aws.element84.com/v1`) was queried using the exact spatial bounding box of the provisional AOI (`[80.2187°E, 21.8281°N, 80.2345°E, 21.8471°N]`) for the 2024 dry season (Jan–May 2024) sorted by cloud cover.

- **Selected Product ID**: `S2A_44QMK_20240308_0_L2A`
- **Acquisition Datetime**: `2024-03-08T05:22:43.850000Z`
- **Processing Level**: Level-2A (Bottom of Atmosphere Surface Reflectance)
- **MGRS Tile ID**: `44QMK`
- **Platform**: Sentinel-2A
- **Cloud Coverage**: `0.0000%` (Completely cloud-free dry-season scene)
- **Spatial Coverage**: Confirmed to strictly contain the entire 17-pillar provisional AOI polygon.
- **Source**: ESA Copernicus / Registry of Open Data on AWS

### 2.2 Preprocessing & Cloud Masking
- **Bands Acquired**: B02 (Blue, 10m), B03 (Green, 10m), B04 (Red, 10m), B08 (NIR, 10m), B11 (SWIR1, 20m), B12 (SWIR2, 20m), and SCL (Scene Classification Layer, 20m).
- **Scale Factor**: Digital Numbers (DN) scaled by `1 / 10000.0` to obtain surface reflectance values `[0.0, 1.0]`.
- **Spatial Alignment & Resampling**:
  - Reference grid: 10m resolution (B04 native grid in UTM Zone 44N, EPSG:32644).
  - 20m SWIR bands (B11, B12) were resampled to the 10m reference grid using **Bilinear interpolation**.
  - Categorical SCL layer was resampled to 10m using **Nearest Neighbor interpolation**.
- **Quality / Cloud Mask**: The SCL layer was audited for invalid pixels (`0=No Data, 1=Saturated/Defective, 3=Cloud Shadow, 8=Cloud Medium Prob, 9=Cloud High Prob, 10=Thin Cirrus, 11=Snow`). The cloud mask yielded **0 flagged pixels (0.00%)**, confirming pristine surface reflectance across the mine leasehold.

### 2.3 Derived Spectral Features (Proxy Formulations)
All spectral indices are designated as surface environmental proxies and predictors. They are explicitly **NOT** described as manganese detectors or direct indicators of mineralization.

| Feature Name | Formula | Rationale / Sensitivity | Grid Mean | Grid Min | Grid Max | Grid Std |
|:---|:---|:---|:---:|:---:|:---:|:---:|
| `ndvi` | $(B08 - B04) / (B08 + B04)$ | Vegetation density / surface cover | 0.419 | 0.173 | 0.727 | 0.134 |
| `ndwi` | $(B03 - B08) / (B03 + B08)$ | Surface moisture / water contrast | -0.412 | -0.628 | -0.111 | 0.118 |
| `iron_oxide_ratio_b04_b02` | $B04 / B02$ | Spectral proxy sensitive to iron oxide surfaces | 1.374 | 0.975 | 1.859 | 0.168 |
| `clay_hydroxyl_ratio_b11_b12` | $B11 / B12$ | Spectral proxy sensitive to hydroxyl/clay minerals | 1.475 | 1.119 | 1.863 | 0.147 |
| `ferrous_proxy_b12_b08` | $B12 / B08$ | Spectral proxy sensitive to ferrous minerals | 0.652 | 0.274 | 1.210 | 0.219 |

---

## 3. Copernicus DEM GLO-30 Acquisition & Terrain Derivatives

### 3.1 DEM Verification & Acquisition
- **Product**: Copernicus DEM GLO-30 (`Copernicus_DSM_COG_10_N21_00_E080_00_DEM`)
- **Native Spatial Resolution**: 1 arc-second (~30 meters). **NOT a 10m DEM.**
- **Vertical Reference**: EGM2008 geoid.
- **Acquisition Source**: Copernicus / Airbus via AWS Open Data.
- **Reprojection**: Reprojected to EPSG:32644 (UTM Zone 44N) at native 30m grid spacing using Bilinear interpolation.

### 3.2 Observed Empirical Elevation Statistics
In accordance with user review instructions, no arbitrary hardcoded elevation thresholds (such as 300m–500m) were enforced. Statistics were calculated directly from the real raster:
- **Minimum Elevation**: `297.53 m`
- **Maximum Elevation**: `379.61 m`
- **Mean Elevation**: `307.82 m`
- **Standard Deviation**: `11.68 m`
- *Observation*: The terrain across the Bharveli–Awalajhari lease exhibits a baseline elevation of ~298m rising to prominent ridge structures of ~380m, perfectly consistent with the local topography of the southern Satpura range in Balaghat.

### 3.3 Derived Terrain Derivatives (~30m Resolution)
1. **Slope (`slope_deg`)**: Derived using Horn's second-order partial derivative method:
   $$\text{Slope} = \arctan\left(\sqrt{\left(\frac{\partial z}{\partial x}\right)^2 + \left(\frac{\partial z}{\partial y}\right)^2}\right) \times \frac{180}{\pi}$$
   - *Grid Observed Range*: `0.24°` to `20.46°` (Mean: `2.81°`).
2. **Aspect (`aspect_deg`)**: Compass orientation of slope in degrees ($0^\circ = \text{North}, 90^\circ = \text{East}, 180^\circ = \text{South}, 270^\circ = \text{West}$):
   $$\text{Aspect} = \text{atan2}\left(-\frac{\partial z}{\partial x}, \frac{\partial z}{\partial y}\right) \times \frac{180}{\pi} \pmod{360}$$
   - *Grid Observed Range*: `92.76°` to `299.13°` (Mean: `182.24°`).
3. **Topographic Position Index (`tpi`)**: Calculated using a 3×3 spatial neighborhood kernel:
   $$\text{TPI} = z_{\text{cell}} - \bar{z}_{3\times3}$$
   - *Grid Observed Range*: `-1.43` (valleys/drainages) to `+1.96` (local ridges/crests) (Mean: `-0.006`).

---

## 4. Environmental Data Gaps (Rainfall & Soil Moisture)

In strict adherence to scientific truth and anti-fabrication guidelines:
1. **IMD 30-Year Gridded Rainfall Anomaly Series**:
   - **Status**: `DATA GAP / PENDING ACQUISITION`
   - **Epistemic Classification**: `UNRESOLVED_ACQUISITION`
   - **Rationale**: India Meteorological Department (IMD) gridded data is hosted behind IMD's National Data Centre (NDC Pune) portal requiring government clearance, user authentication, and manual approval. No open anonymous automated API exists. Downstream shortfall modeling (MT6) remains formally blocked.
2. **Statutory Soil Moisture**:
   - **Status**: `DATA GAP / PENDING ACQUISITION`
   - **Epistemic Classification**: `UNRESOLVED_ACQUISITION`
   - **Rationale**: No public statutory continuous soil moisture dataset exists for the leasehold footprint.
   - Values in the feature grid are explicitly set to `null` (`None`).

---

## 5. 357-Cell Spatial Feature Grid Population

The existing 357-cell spatial feature grid was populated directly:
- **Geometry Files**:
  - GeoJSON: [`07_Grid/balaghat_ml_feature_grid_100m.geojson`](file:///c:/Users/utkarsh/Desktop/goverment/MnSight_GIS/07_Grid/balaghat_ml_feature_grid_100m.geojson)
  - CSV: [`07_Grid/balaghat_ml_feature_grid_100m.csv`](file:///c:/Users/utkarsh/Desktop/goverment/MnSight_GIS/07_Grid/balaghat_ml_feature_grid_100m.csv)
- **Cell Count**: Exactly `357` cells preserved (`CELL_0001` through `CELL_0357`).
- **Extraction Method**: **Zonal Mean** across the 100m × 100m cell footprint in UTM Zone 44N (EPSG:32644).
- **Populated Columns (100% complete, 0 missing)**:
  - `elevation_m`
  - `slope_deg`
  - `aspect_deg`
  - `tpi`
  - `ndvi`
  - `ndwi`
  - `iron_oxide_ratio_b04_b02`
  - `clay_hydroxyl_ratio_b11_b12`
  - `ferrous_proxy_b12_b08`
- **Data Gap Columns (Preserved as null)**:
  - `rainfall_annual_mm` (`null`)
  - `soil_moisture_m3m3` (`null`)
- **Metadata Tags on Every Row**:
  - `feature_status = "POPULATED_REAL_S2_DEM"`
  - `aoi_status = "PROVISIONAL_CANDIDATE"`
  - `source_reported_reference_area_ha = 76.409`
  - `calculated_provisional_area_ha = 112.853`
  - `datum = "NOT VERIFIED"`

---

## 6. QA/QC Audit Results

| Audit Check | Target | Observed | Verdict |
|:---|:---:|:---:|:---:|
| Grid Cell Count | 357 | 357 | **PASS** |
| Unique Grid IDs | 357 | 357 | **PASS** |
| Spectral Features Populated | 100% | 100% (357/357) | **PASS** |
| Terrain Features Populated | 100% | 100% (357/357) | **PASS** |
| Missingness in Populated Columns | 0.0% | 0.0% | **PASS** |
| RFC 7946 GeoJSON Validity | Valid JSON | Valid JSON | **PASS** |
| AOI Boundary Coordinates | Unmodified (18 pts) | Unmodified (18 pts) | **PASS** |
| Cloud Contamination | 0.0% | 0.0% | **PASS** |
