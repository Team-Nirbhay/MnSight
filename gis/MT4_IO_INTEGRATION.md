# MT4 Prospectivity Engine — Shared I/O Contract Integration Mapping

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support (SIH PS 26009)  
**Document:** MT4 I/O Integration Architecture  
**Author:** Utkarsh (GIS / Remote Sensing — MT3)  
**Status:** **BLOCKED ON SHARED CONTRACT & GROUND TRUTH LABELS**  
**Governing Authority:** Parth (Team Lead / System Architect)  

---

## 1. Architectural Mandate & Non-Competition Rule

Per project architectural governance:
> **RULE:** MT3 (GIS Engine) and MT4 (Prospectivity Engine) must interface exclusively via the central `shared/mnsight_io/` package. **Do NOT create a competing custom schema.** Do NOT train MT4 models until the shared I/O contract is mapped and real ground-truth mineralization labels are verified.

---

## 2. Shared Contract Discovery & Status

A comprehensive filesystem scan across the local environment confirmed that the directory `shared/mnsight_io/` has **not yet been placed in the repository root**. 

| Dependency | Expected Path | Current Status | Action Required |
|:---|:---|:---:|:---|
| Shared Contract | `shared/mnsight_io/` | **PENDING ARRIVAL FROM PARTH** | Parth (System Architect) to provide the shared contract module. |
| Ground Truth Labels | `02_Raw_Data/boreholes/` | **DATA GAP / PENDING ACQUISITION** | Verified borehole assays / drill-hole records required. |
| Feature Matrix | `07_Grid/balaghat_ml_feature_grid_100m.csv` | **READY (POPULATED)** | 357 cells with 9 real Earth-observation features. |

---

## 3. MT3 → MT4 Input Feature Interface

The 357-cell spatial feature grid generated in Day 2 (`balaghat_ml_feature_grid_100m.csv` and `.geojson`) forms the input feature matrix for MT4.

### 3.1 Spatial & Geometric Specifications
- **Grid Footprint**: 357 cells of 100m × 100m spacing.
- **Coordinate Conventions**:
  - `centroid_lat`, `centroid_lon`: Decimal Degrees (WGS84, EPSG:4326) — for spatial visualization and GeoJSON serialization.
  - `centroid_easting_utm44n`, `centroid_northing_utm44n`: Metric coordinates in meters (UTM Zone 44N, EPSG:32644) — for metric distance calculations and spatial modeling.
- **AOI Governance**:
  - `aoi_status`: `PROVISIONAL_CANDIDATE`
  - `source_reported_reference_area_ha`: `76.409`
  - `calculated_provisional_area_ha`: `112.853`
  - `datum`: `NOT VERIFIED`
  - `leasehold_separation`: Separate from 182.3004-ha Main Balaghat Mine (`IBM code 40MPR01002`).

### 3.2 Input Feature Fields (Populated by MT3)

| Field Name | Type | Units | Source / Method | Range (Observed) | Required / Optional |
|:---|:---|:---|:---|:---:|:---:|
| `grid_id` | String | Unique ID | Hex / Sequential ID (`CELL_0001` - `CELL_0357`) | N/A | **Required** |
| `elevation_m` | Float | Meters | Copernicus GLO-30 (~30m source) | [298.92, 349.21] | **Required** |
| `slope_deg` | Float | Degrees | Horn's algorithm from 30m DEM | [0.24, 20.46] | **Required** |
| `aspect_deg` | Float | Degrees | Compass bearing (0–360°) | [92.76, 299.13] | **Required** |
| `tpi` | Float | Index | Topographic Position Index (3×3) | [-1.43, +1.96] | **Required** |
| `ndvi` | Float | Ratio | Sentinel-2 $(B08 - B04) / (B08 + B04)$ | [0.173, 0.727] | **Required** |
| `ndwi` | Float | Ratio | Sentinel-2 $(B03 - B08) / (B03 + B08)$ | [-0.628, -0.111] | **Required** |
| `iron_oxide_ratio_b04_b02` | Float | Ratio | Sentinel-2 $B04 / B02$ proxy | [0.975, 1.859] | **Required** |
| `clay_hydroxyl_ratio_b11_b12` | Float | Ratio | Sentinel-2 $B11 / B12$ proxy | [1.119, 1.863] | **Required** |
| `ferrous_proxy_b12_b08` | Float | Ratio | Sentinel-2 $B12 / B08$ proxy | [0.274, 1.210] | **Required** |
| `rainfall_annual_mm` | Float | mm | IMD 30-year gridded series | `null` (DATA GAP) | *Optional / Pending* |
| `soil_moisture_m3m3` | Float | $\text{m}^3/\text{m}^3$ | Statutory surface moisture | `null` (DATA GAP) | *Optional / Pending* |

---

## 4. MT4 Output Schema Expectations

When `shared/mnsight_io/` lands, MT4 prospectivity inference must conform to its output contracts:

### 4.1 Required Output Fields (Standard Prospectivity Contract)
- `grid_id`: Matches input `CELL_xxxx`.
- `prospectivity_score`: Normalized probability or continuous score `[0.0, 1.0]`.
- `prospectivity_class`: Categorical rating (`VERY_LOW`, `LOW`, `MODERATE`, `HIGH`, `VERY_HIGH`).
- `uncertainty_estimate` / `confidence`: Epistemic model variance or confidence interval.
- `top_contributing_features`: Array of top feature importances (e.g., Shapley values) explaining the cell rating.
- `model_metadata`:
  - `model_algorithm`: Name and version (e.g. Random Forest, XGBoost).
  - `training_sample_size`: Number of validated ground-truth points used.
  - `cross_validation_auc`: Evaluated spatial CV metric.
  - `provisional_aoi_disclaimer`: Mandatory disclaimer that scores apply to the provisional candidate AOI.

---

## 5. Strict Gatekeeping: Conditions for MT4 Model Execution

Under no circumstances will prospectivity model training commence until the following two gates are formally cleared:

```mermaid
graph TD
    A[Day 2 Feature Matrix Populated] -->|Complete| B{Gate 1: shared/mnsight_io Contract}
    B -->|Pending Arrival| W1[WAIT - Do NOT create custom schema]
    B -->|Supplied by Parth| C{Gate 2: Real Ground Truth Labels}
    C -->|Missing Boreholes/Assays| W2[WAIT - Do NOT synthesize labels]
    C -->|Verified Ground Truth Provided| D[Execute Schema Validation]
    D --> E[Train MT4 Prospectivity Model]
```

1. **Gate 1: Shared Contract Inspection**:
   - `shared/mnsight_io/` must be imported and inspected without modifications.
   - Pydantic models or validation utilities from `shared/mnsight_io` must validate the input DataFrame.
2. **Gate 2: Verified Positive Ground Truth Mineralization Labels**:
   - Training requires verified borehole drill-hole collar coordinates and manganese assay grades ($> 20\%\text{ Mn}$) or verified open-pit mineralization exposures from statutory IBM/MOIL records.
   - **PROHIBITION**: No labels may be generated from assumptions, spectral proxies, or random synthesis.
