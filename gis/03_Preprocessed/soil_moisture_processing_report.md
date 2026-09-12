# ESA CCI Soil Moisture Processing & Integration Report

**Project:** Team-Nirbhay / MnSight — AI/ML + Remote Sensing + Geospatial Decision Support for Manganese Exploration and Production  
**Pilot:** M01 — Bharveli–Awalajhari Manganese Mine, Balaghat District, Madhya Pradesh  
**Module:** GIS & Remote Sensing Pipeline (MT3)  
**Execution Date:** 2026-09-12  
**Script:** `gis/03_Preprocessed/process_esa_cci_soil_moisture.py`  
**Metadata:** `gis/03_Preprocessed/soil_moisture_processing_metadata.json`  

---

## 1. Executive Summary

This report documents the official audit, verification, scientific rationale, and integration of European Space Agency Climate Change Initiative (ESA CCI) Soil Moisture data into the MnSight 100m spatial feature grid for Pilot M01 (Bharveli–Awalajhari). 

Prior to this integration, the `soil_moisture_m3m3` column in the 357-cell prediction grid (`gis/07_Grid/balaghat_ml_feature_grid_100m.csv` and `gis/07_Grid/balaghat_ml_feature_grid_100m.geojson`) was an unpopulated **DATA GAP** (all values null). Using six official ESA CCI data files covering 2019–2024, this data gap has been resolved deterministically and reproducibly without data fabrication or artificial downscaling.

---

## 2. Source Data Audit (2019–2024)

### 2.1 Source Files
The official source files are located in `Sih docs/`:
- `Balaghat_ESA_CCI_SoilMoisture_2019.xlsx`
- `Balaghat_ESA_CCI_SoilMoisture_2020.xlsx`
- `Balaghat_ESA_CCI_SoilMoisture_2021.xlsx`
- `Balaghat_ESA_CCI_SoilMoisture_2022.xlsx`
- `Balaghat_ESA_CCI_SoilMoisture_2023.xlsx`
- `Balaghat_ESA_CCI_SoilMoisture_2024.xlsx`

All source files remain preserved in their original state with zero modifications.

### 2.2 Dataset Attributes
- **Product Name:** ESA CCI Soil Moisture v09.2 COMBINED_MODELFREE
- **Sheet Name:** `Balaghat_ESA_CCI_SoilMoisture_<YEAR>`
- **Variable Extracted:** `sm` (Volumetric surface soil moisture)
- **Source Unit:** $m^3 m^{-3}$ ($m^3/m^3$, volumetric ratio)
- **Target Coordinate / Cell:** Latitude 21.85°N, Longitude 80.23°E (Grid center: 21.875°N, 80.125°E)
- **Native Spatial Resolution:** 0.25° (~25 km × 25 km grid cell)
- **Temporal Resolution:** Daily observations (2019-01-01 to 2024-12-31)
- **Total Calendar Days:** 2,192 days
- **Total Valid Observations:** 2,185 observations
- **Missing Observations:** 7 observations (missing rate: 0.3193%)
- **Valid Value Range:** `0.0903` to `0.4851` $m^3/m^3$
- **Ancillary Uncertainty Variable:** `sm_uncertainty` (mean uncertainty ~0.038 $m^3/m^3$)

### 2.3 Year-by-Year Statistics

| Year | Total Days | Valid Days | Missing Days | Mean ($m^3/m^3$) | Std ($m^3/m^3$) | Min ($m^3/m^3$) | Max ($m^3/m^3$) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **2019** | 365 | 363 | 2 | 0.3384 | 0.1068 | 0.1138 | 0.4704 |
| **2020** | 366 | 364 | 2 | 0.3792 | 0.1009 | 0.1017 | 0.4851 |
| **2021** | 365 | 364 | 1 | 0.3649 | 0.1005 | 0.1025 | 0.4793 |
| **2022** | 365 | 364 | 1 | 0.3628 | 0.1070 | 0.0963 | 0.4795 |
| **2023** | 365 | 364 | 1 | 0.3532 | 0.1086 | 0.0903 | 0.4754 |
| **2024** | 366 | 366 | 0 | 0.3684 | 0.0991 | 0.1205 | 0.4735 |
| **Overall** | **2,192** | **2,185** | **7** | **0.3612** | **0.1044** | **0.0903** | **0.4851** |

---

## 3. Scientific Verification of Feature & Units

The target schema column defined in the MnSight feature grid is:
`soil_moisture_m3m3`

- **Source Unit:** The ESA CCI COMBINED product provides volumetric soil moisture in units of cubic meters of water per cubic meter of soil ($m^3 m^{-3}$).
- **Target Schema Unit:** $m^3/m^3$.
- **Conversion Factor:** Exactly `1.0`. No empirical, linear, or synthetic conversion was invented or required.

---

## 4. Spatial Representation & Scientific Transparency

### 4.1 Native vs Grid Scale
- **Prediction Grid Footprint:** 357 cells of 100m × 100m covering the 17-pillar Bharveli–Awalajhari mine boundary:
  - Latitude: 21.8285°N to 21.8466°N
  - Longitude: 80.2186°E to 80.2341°E
  - Spatial extent: approximately 1.8 km (N–S) × 1.5 km (E–W)
- **Native ESA CCI Footprint:** 0.25° × 0.25° grid cell centered at 21.875°N, 80.125°E, spanning approximately 25 km × 25 km (~625 $km^2$).

### 4.2 Spatial Assignment Rationale
Because the entire 1.8 km × 1.5 km mine footprint falls well within a single native 0.25° ESA CCI cell:
1. All 357 100m grid cells inherit the macro-environmental soil moisture value from the enclosing ESA CCI grid cell.
2. **Explicit Non-Claim:** This value is an **ESA CCI coarse-resolution regional environmental baseline** associated with each 100m cell. It is **NOT** a 100m micro-topographic soil moisture observation.
3. No artificial spatial resampling (e.g. cubic spline or bilinear downscaling) was performed across the 357 cells because inventing sub-pixel spatial gradients without empirical high-resolution soil moisture sensors would constitute unscientific data fabrication.

---

## 5. Temporal Aggregation Rationale

The MnSight spatial feature matrix represents baseline, static/multi-year environmental and prospectivity features for the pilot mine. To represent this baseline, the **6-year Climatological Mean (2019–2024)** was selected:

$$\overline{SM}_{\text{baseline}} = \frac{1}{N} \sum_{i=1}^{N} sm_i = 0.3612 \text{ m}^3/\text{m}^3 \quad (N = 2,185)$$

### Comparative Temporal Metrics
For full scientific context, alternative temporal aggregations were computed and recorded in `gis/03_Preprocessed/soil_moisture_processing_metadata.json`:
- **6-Year Climatological Baseline Mean (2019–2024):** `0.3612 m3/m3` (Selected for ML feature grid)
- **2024 Annual Mean (Sentinel-2 acquisition year):** `0.3684 m3/m3`
- **S2 Acquisition Date (2024-03-08):** `0.3396 m3/m3`
- **2024 Pre-Monsoon Dry Season Mean (March–May 2024):** `0.3146 m3/m3`
- **6-Year Pre-Monsoon Mean (March–May 2019–2024):** `0.2882 m3/m3`
- **6-Year Monsoon Mean (June–September 2019–2024):** `0.4350 m3/m3`
- **6-Year Post-Monsoon / Winter Mean (October–February 2019–2024):** `0.3475 m3/m3`

---

## 6. Deterministic Processing & Validation

### 6.1 Script Execution
The processing script [`gis/03_Preprocessed/process_esa_cci_soil_moisture.py`](file:///c:/Users/utkarsh/Desktop/goverment/gis/03_Preprocessed/process_esa_cci_soil_moisture.py) was executed to populate the grid files deterministically.

### 6.2 Pre- vs Post-Integration Grid Comparison

| Metric | Before Integration | After Integration | Status |
|:---|:---:|:---:|:---:|
| **Total Grid Rows (CSV)** | 357 | 357 | Preserved (100%) |
| **Total Vector Features (GeoJSON)** | 357 | 357 | Preserved (100%) |
| **Unique CELL IDs** | 357 (`CELL_0001` to `CELL_0357`) | 357 (`CELL_0001` to `CELL_0357`) | Preserved (100%) |
| **Coordinate Bounds & CRS** | EPSG:32644 (UTM Zone 44N) / EPSG:4326 | EPSG:32644 (UTM Zone 44N) / EPSG:4326 | Unchanged |
| **Other 21 Feature Columns** | Populated / Identical | Populated / Identical | 100% Byte-Identical |
| **`soil_moisture_m3m3` Populated Count** | 0 / 357 (100% null) | 357 / 357 (100% populated) | Resolved |
| **`soil_moisture_m3m3` Value** | null / NaN | 0.3612 $m^3/m^3$ | Verified |

---

## 7. Data Limitations & Missing Data Handling

1. **Spatial Scale Limitation:** Native resolution is 0.25° (~25 km). This captures regional hydro-climatic regime and broad soil moisture status, but does not capture localized mine-pit ponding, dewatering variations, or tailings dam seepage at 100m scale.
2. **Missing Observations:** 7 days out of 2,192 were missing (satellite pass / retrieval flag failures). These missing days were excluded from the arithmetic mean denominator ($N=2,185$).
3. **Depth Penetration:** Satellite microwave sensors (C-band / L-band radiometer/scatterometer) measure topsoil moisture (upper ~0–5 cm depth), reflecting surface moisture interaction rather than deep subterranean groundwater tables.
