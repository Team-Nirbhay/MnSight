# ESA CCI Soil Moisture Processing & Integration Report

**Project:** Team-Nirbhay / MnSight — AI/ML + Remote Sensing + Geospatial Decision Support for Manganese Exploration and Production  
**Pilot:** M01 — Bharveli–Awalajhari Manganese Mine, Balaghat District, Madhya Pradesh  
**Module:** GIS & Remote Sensing Pipeline (MT3)  
**Execution Date:** 2026-09-12 (Updated 2026-09-17)  
**Script:** `gis/03_Preprocessed/process_esa_cci_soil_moisture.py`  
**Metadata:** `gis/03_Preprocessed/soil_moisture_processing_metadata.json`  
**Regression Tests:** `gis/tests/test_soil_moisture_integration.py`  

---

## 1. Executive Summary

This report documents the official audit, verification, scientific rationale, and integration of European Space Agency Climate Change Initiative (ESA CCI) Soil Moisture data into the MnSight 100m spatial feature grid for Pilot M01 (Bharveli–Awalajhari). 

Prior to this integration, the `soil_moisture_m3m3` column in the 357-cell prediction grid (`gis/07_Grid/balaghat_ml_feature_grid_100m.csv` and `gis/07_Grid/balaghat_ml_feature_grid_100m.geojson`) was an unpopulated **DATA GAP** (all values null). Using six official ESA CCI data workbooks covering 2019–2024, this data gap has been resolved deterministically and reproducibly without data fabrication or artificial downscaling.

---

## 2. Source Data Audit & Provenance (2019–2024)

### 2.1 Source Workbooks & Provenance Checksums
The official source workbooks are preserved in the project source documents repository (`Sih docs/`). These source workbooks remain outside Git tracking to maintain repository confidentiality and prevent storing large binary assets:

| Source Filename | Year | Worksheet Name | SHA-256 Checksum |
|:---|:---:|:---:|:---|
| `Balaghat_ESA_CCI_SoilMoisture_2019.xlsx` | 2019 | `Soil_Moisture` | `c86174ec8b3e032d6fb6fec61c85fc9a7f62731b15c2320ae1bba80aa442a419` |
| `Balaghat_ESA_CCI_SoilMoisture_2020.xlsx` | 2020 | `Soil_Moisture` | `5f2841b56aaac00a76b25b7ec2f67a5e0b5cd3289efbdd3541e34d7dfe096352` |
| `Balaghat_ESA_CCI_SoilMoisture_2021.xlsx` | 2021 | `Soil_Moisture` | `13f4b18adb8bd6451b13a36b6b4647a0e8ceeedc63d08b13cc109505ed29f4c9` |
| `Balaghat_ESA_CCI_SoilMoisture_2022.xlsx` | 2022 | `Soil_Moisture` | `da7cf8901149c9389472b124e0de41fc296d0848a4620bb57739417ea02a2781` |
| `Balaghat_ESA_CCI_SoilMoisture_2023.xlsx` | 2023 | `Soil_Moisture` | `8a32514f187745dba8722833f3b19e75e18650d70032ddd1638d0d6d9f0ddc19` |
| `Balaghat_ESA_CCI_SoilMoisture_2024.xlsx` | 2024 | `Soil_Moisture` | `4466baba5d6922536a323056db1608dc4761a5275d4b407a9920c5cc739c68fd` |

All six workbooks share an identical two-sheet structure:
1. `Soil_Moisture`: Contains daily time-series records (`Date`, `Soil_Moisture_m3m3`, `Target_Latitude`, `Target_Longitude`, `Source_Resolution`, `Extraction_Method`).
2. `Metadata`: Contains source NetCDF extraction provenance (`ESACCI-SOILMOISTURE-L3S-SSMV-COMBINED_MODELFREE-*.nc`), grid centers, and retrieval flags.

### 2.2 Dataset Attributes
- **Product Name:** ESA CCI Soil Moisture v09.2 COMBINED_MODELFREE L3S
- **Product Version:** v09.2 (NetCDF source version fv09.2)
- **Worksheet Name:** `Soil_Moisture`
- **Variable Extracted:** `sm` (Volumetric surface soil moisture)
- **Source Unit:** $m^3 m^{-3}$ ($m^3/m^3$, volumetric ratio)
- **Target Extraction Coordinate:** Latitude 21.85°N, Longitude 80.23°E
- **Native ESA CCI Grid Cell Center:** Latitude 21.875°N, Longitude 80.125°E
- **Extraction Method:** Nearest native grid cell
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

## 4. Spatial Representation & Scientific Precision

### 4.1 Native vs Grid Scale
- **Prediction Grid Footprint:** 357 cells of 100m × 100m covering the 17-pillar Bharveli–Awalajhari candidate mine boundary:
  - Latitude: 21.8285°N to 21.8466°N
  - Longitude: 80.2186°E to 80.2341°E
  - Spatial extent: approximately 1.8 km (N–S) × 1.5 km (E–W)
- **Native ESA CCI Footprint:** 0.25° × 0.25° grid cell centered at 21.875°N, 80.125°E, spanning approximately 25 km × 25 km (~625 $km^2$).

### 4.2 Epistemic Classification: COARSE_ENVIRONMENTAL_BASELINE
Because the entire 1.8 km × 1.5 km mine footprint falls well within a single native 0.25° ESA CCI cell:
1. All 357 100m grid cells inherit the macro-environmental soil moisture baseline value from the enclosing native cell.
2. **Explicit Scientific Classification:** This feature is classified as:
   ```
   COARSE_ENVIRONMENTAL_BASELINE
   ```
3. **Mandatory Scientific Statement:**
   > "The value is a regional ESA CCI soil-moisture baseline assigned to the AOI grid and must not be interpreted as a 100 m soil-moisture observation."
4. **Scale Hierarchy Explanation:**
   ```
   ESA CCI native 0.25° cell (~25 km × 25 km)
           ↓
   regional environmental baseline (0.3612 m³/m³)
           ↓
   uniformly associated with 357 AOI grid cells
           ↓
   NOT 357 independent soil-moisture observations
   ```
5. **No Synthetic Spatial Downscaling:** No synthetic spatial downscaling or artificial spatial resampling (e.g. cubic spline, kriging, or bilinear downscaling) was performed across the 357 cells because inventing sub-pixel spatial gradients without empirical high-resolution soil moisture sensors would constitute unscientific data fabrication.

---

## 5. Temporal Semantics & Aggregation Rationale

### 5.1 Multi-Year Baseline Rationale
The MnSight spatial feature matrix represents baseline, static/multi-year environmental and prospectivity features for the pilot mine. To represent this baseline, the **6-year Climatological Mean (2019–2024)** was selected:

$$\overline{SM}_{\text{baseline}} = \frac{1}{N} \sum_{i=1}^{N} sm_i = 0.3612 \text{ m}^3/\text{m}^3 \quad (N = 2,185)$$

> **Explicit Temporal Statement:**  
> "This is a multi-year environmental baseline feature for the spatial model, not a contemporaneous soil-moisture observation for a specific prediction date."

### 5.2 Selected Feature vs Alternative Statistics
- **SELECTED MT4 FEATURE:** `soil_moisture_m3m3 = 0.3612 m³/m³`
- **SELECTED MODE:** `climatological_mean_6yr`
- **ALTERNATIVE STATISTICS (Documented for scientific context, NOT consumed by current MT4 grid):**
  - **2024 Annual Mean (Sentinel-2 acquisition year):** `0.3684 m3/m3`
  - **S2 Acquisition Date (2024-03-08):** `0.3396 m3/m3`
  - **Spectral Feature Date (2024-04-17):** `0.3901 m3/m3`
  - **2024 Pre-Monsoon Dry Season Mean (March–May 2024):** `0.3146 m3/m3`
  - **6-Year Pre-Monsoon Mean (March–May 2019–2024):** `0.2886 m3/m3`
  - **6-Year Climatological Median:** `0.3393 m3/m3`
  - **6-Year Climatological Std Dev:** `0.1040 m3/m3`

---

## 6. Deterministic Processing & Reproducible Validation

### 6.1 Deterministic Script Execution
The processing script `gis/03_Preprocessed/process_esa_cci_soil_moisture.py` executes deterministically. Given the identical source workbooks and mode, it produces bit-identical numerical outputs without random noise, stochastic sampling, or synthetic variation.

### 6.2 Reproducible Before vs. After Validation
Validation is executed via exact parsed property, attribute, and geometry comparison against the pre-integration baseline (`de157d1` / `origin/main`):

| Property / Field Category | Pre-Integration Baseline (`de157d1`) | Post-Integration Grid (`f5b8d60`) | Verification Result |
|:---|:---:|:---:|:---:|
| **Total Grid Rows (CSV)** | 357 | 357 | **Verified Preserved** (Exact row count) |
| **Total Features (GeoJSON)** | 357 | 357 | **Verified Preserved** (Exact feature count) |
| **CELL IDs (`grid_id`)** | `CELL_0001` to `CELL_0357` | `CELL_0001` to `CELL_0357` | **Verified Preserved** (Identical sequence & match) |
| **Centroid Coordinates (Lat/Lon/UTM)** | Populated in UTM Zone 44N | Populated in UTM Zone 44N | **Verified Preserved** (0.000000° drift) |
| **Vector Geometry (Polygon Vertices)** | 357 regular 100m polygons | 357 regular 100m polygons | **Verified Preserved** (Identical vertex coordinates) |
| **Output Coordinate System (CRS)** | `EPSG:4326 (WGS84)` | `EPSG:4326 (WGS84)` | **Verified Preserved** (Unchanged) |
| **Terrain Features (Elev, Slope, Aspect, TPI)** | 100% complete | 100% complete | **Verified Preserved** (Exact parsed float match) |
| **Spectral Indices (NDVI, NDWI, Ratios)** | 100% complete | 100% complete | **Verified Preserved** (Exact parsed float match) |
| **Rainfall Feature (`rainfall_annual_mm`)** | Unpopulated (null) | Unpopulated (null) | **Verified Preserved** (Remains pending gap) |
| **Non-target Metadata Columns** | `aoi_status`, `datum`, areas | `aoi_status`, `datum`, areas | **Verified Preserved** (Exact string match) |
| **Target Field: `soil_moisture_m3m3`** | null (DATA GAP) | **0.3612** $m^3/m^3$ | **Target Resolved** (100% populated) |

**Validation Summary:** Exactly 1 target field (`soil_moisture_m3m3`) was modified. Zero non-target fields, coordinates, or geometries were altered.

### 6.3 Automated Regression Test Suite
A formal automated test suite is implemented in `gis/tests/test_soil_moisture_integration.py` containing 15 automated test cases verifying all schema, data, and provenance invariants:
1. CSV row count equals 357
2. GeoJSON feature count equals 357
3. CSV contains 357 unique CELL IDs
4. GeoJSON contains 357 unique CELL IDs
5. CSV and GeoJSON CELL IDs match in sequence
6. `soil_moisture_m3m3` column exists in CSV and GeoJSON
7. 357 non-null values present in both formats
8. All values are valid numeric floats
9. All values equal the selected mode value (0.3612)
10. CSV coordinates preserved vs baseline
11. GeoJSON geometries preserved vs baseline
12. GeoJSON CRS preserved as EPSG:4326
13. Non-target CSV columns remain unchanged
14. Non-target GeoJSON properties remain unchanged
15. No unexpected columns or properties introduced

**Test Suite Status:** 15 passed, 0 failed.

---

## 7. Data Limitations & Handling

1. **Spatial Scale Limitation:** Native resolution is 0.25° (~25 km). This captures regional hydro-climatic regime and broad soil moisture status, but does not capture localized mine-pit ponding, dewatering variations, or tailings dam seepage at 100m scale.
2. **Missing Observations:** 7 days out of 2,192 were missing in the source satellite pass. These missing days were excluded from the arithmetic mean denominator ($N=2,185$).
3. **Depth Penetration:** Satellite microwave sensors measure topsoil moisture (upper ~0–5 cm depth), reflecting surface moisture interaction rather than deep subterranean groundwater tables.

---

## 8. Downstream MT4 Handoff Specification

For downstream integration with the MT4 Prospectivity Engine (`shared/mnsight_io/`):

- **Feature Name:** `soil_moisture_m3m3`
- **Unit:** `m3/m3` ($m^3 m^{-3}$)
- **Source:** European Space Agency Climate Change Initiative (ESA CCI) Soil Moisture v09.2 COMBINED_MODELFREE L3S
- **Native Spatial Resolution:** 0.25° (~25 km × 25 km)
- **Temporal Aggregation:** `climatological_mean_6yr` (2019-01-01 to 2024-12-31)
- **Selected Value:** `0.3612`
- **Spatial Behavior:** Uniform across all 357 candidate grid cells
- **Interpretation:** `COARSE_ENVIRONMENTAL_BASELINE`
- **Downstream Modeling Warning:**
  > "This feature represents a regional ESA CCI soil-moisture baseline assigned uniformly to the 357 AOI grid cells. It is not a 100 m soil-moisture observation and the 357 rows must not be interpreted as 357 independent soil-moisture measurements."
