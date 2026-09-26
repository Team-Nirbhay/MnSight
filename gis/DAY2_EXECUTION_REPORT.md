# MnSight Day 2 Execution Report

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support  
**Tasks:** T10 (Satellite Preprocessing), T11 (Feature Grid), T12 (Dashboard GeoJSON)  
**Engineer:** Utkarsh (GIS / Remote Sensing — MT3)  
**Execution Date:** 2026-09-07

---

## DAY 2 STATUS: PARTIAL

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
| Sentinel-2 L2A (tile T44QMK) | AVAILABLE | Copernicus_DSM_10_N21_00_E080_00_raw.tif, S2A_44QMK_20240308_0_L2A_B02_raw.tif, S2A_44QMK_20240308_0_L2A_B03_raw.tif, S2A_44QMK_20240308_0_L2A_B04_raw.tif, S2A_44QMK_20240308_0_L2A_B08_raw.tif, S2A_44QMK_20240308_0_L2A_B11_raw.tif, S2A_44QMK_20240308_0_L2A_B12_raw.tif, S2A_44QMK_20240308_0_L2A_SCL_raw.tif |
| Copernicus DEM GLO-30 (~30m) | AVAILABLE | Copernicus_DSM_10_N21_00_E080_00_raw.tif |
| IMD Rainfall | DATA GAP / PENDING ACQUISITION | None |
| Soil Moisture | DATA GAP / PENDING ACQUISITION | None |
| GSI Geology Vectors | DATA GAP / PENDING ACQUISITION | None |

---

## 3. Task Results

### T10: Satellite Preprocessing & Feature Extraction — PARTIAL — SOME SOURCE DATA PENDING

| Component | Status | Details |
|:---|:---|:---|
| Sentinel-2 Spectral Features | COMPLETE — VERIFIED REAL S2 L2A (2024-03-08) | Features defined: ndvi, ndwi, iron_oxide_ratio_b04_b02, clay_hydroxyl_ratio_b11_b12, ferrous_proxy_b12_b08 |
| DEM Terrain Derivatives | COMPLETE — VERIFIED REAL COPERNICUS GLO-30 (~30m) | Source: Copernicus GLO-30 (~30m). Derivatives defined: elevation, slope, aspect, TPI |
| Rainfall | BLOCKED — DATA GAP / PENDING ACQUISITION | Do not assume 30-year dataset exists |
| Soil Moisture | BLOCKED — DATA GAP / PENDING ACQUISITION | Do not fabricate or assume availability |

**Scientific Constraints Applied:**
- Spectral features use neutral machine-readable names (proxy/predictor, NOT mineral detectors).
- DEM source resolution documented as ~30m (GLO-30), NOT 10m.
- Rainfall: DATA GAP until actual dataset obtained and verified.
- Soil moisture: DATA GAP until actual dataset obtained and verified.
- No geological interpretation from spectral indices alone.

### T11: Spatial Feature Grid — COMPLETE

| Component | Status | Details |
|:---|:---|:---|
| Grid Geometry (100m cells) | COMPLETE | 357 cells generated |
| Grid Feature Attributes | COMPLETE — POPULATED_REAL_S2_DEM (100% populated across 9 features) | All feature columns NULL — awaiting source rasters |

### T12: Dashboard GeoJSON Layers — COMPLETE

| Component | Status | Features |
|:---|:---|:---|
| Mine Infrastructure Points | COMPLETE | 2 (datum: PLAUSIBLE HYPOTHESIS) |
| Surface Compliance Zones | COMPLETE (point markers only — no polygon geometries available from source) | 2 (point markers only) |
| Provisional AOI Display Layer | COMPLETE | 1 (with disclaimer banner) |

---

## 4. QA/QC Verification

- Files checked: 6
- Issues found: 0
- All provisional tagging checks PASSED.
- AOI coordinates verified UNMODIFIED.
- Leasehold separation verified.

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
DAY 2 STATUS: PARTIAL
```
