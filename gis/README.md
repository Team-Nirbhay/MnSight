# MnSight — Satellite & Geospatial Data Repository

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support for Manganese Exploration and Production  
**Hackathon:** Smart India Hackathon (SIH 2025/2026, Problem Statement 26009)  
**Role:** Utkarsh — Satellite & Geospatial Processing (MT3)  

---

## 1. Repository Structure

```
MnSight_GIS/
├── 01_AOI/                            # Pilot Area of Interest & Boundary Validation
│   ├── balaghat_pilot_aoi.geojson     # Validated 17-pillar pilot AOI polygon
│   ├── boundary_source.csv            # Original DMS & converted decimal coordinates
│   ├── aoi_metadata.json              # Source, datum, and geometric metadata
│   ├── aoi_validation_report.md       # Validation report
│   ├── aoi_geometry_audit.md          # In-depth geometry & coordinate audit
│   ├── balaghat_aoi_validation.png    # Validation map plot with boundary pillars
│   └── day1_aoi_build.py              # Reproducible pipeline script
├── 02_Raw_Data/                       # Sentinel-2 SAFE tiles, Copernicus DEM GLO-30, IMD rainfall
├── 03_Preprocessed/                   # Clipped & reprojected multi-temporal rasters (UTM 44N)
├── 04_Features/                       # Remote sensing indices (NDVI, NDWI, Iron Oxide, Clay, Ferrous)
├── 05_DEM/                            # Hydrologically conditioned DEM, slope, aspect, TPI
├── 06_Weather/                        # IMD rainfall anomaly and soil moisture series
├── 07_Grid/                           # Harmonized 100m x 100m ML feature matrix and vector grid
├── 08_GeoJSON/                        # Statutory infrastructure points, compliance zones, prospectivity
├── aoi_geometry_audit.md              # Root copy of AOI geometry audit
├── metadata.csv                       # Central data catalogue tracking all project layers
└── DAY1_HANDOFF.md                    # Official Day 1 GIS handoff document
```

---

## 2. Day 1 Task Summary: Pilot Geographic Region Setup

- **Target Location:** Bharveli–Awalajhari Manganese Mine, Balaghat Tehsil & District, Madhya Pradesh (Survey of India Toposheet 64 C/1).
- **Source:** Government of India / MOEFCC environmental-clearance record (17 DMS boundary pillars).
- **Official Concession Area:** 76.409 ha.
- **Calculated Polygon Area:**
  - **Geodesic (WGS84 ellipsoid via `pyproj.Geod`):** 112.853 ha (+36.444 ha, +47.70%)
  - **Projected (UTM Zone 44N / EPSG:32644):** 112.780 ha (+36.371 ha, +47.60%)
  - **Perimeter:** 5.891 km
- **Geometric Topology:** 100% sound. Closed polygon ring, 0 self-intersections, RFC 7946 counter-clockwise winding.
- **Datum Status:** `NOT VERIFIED` (The Government environmental-clearance source does not explicitly state its geodetic datum; coordinates are stored as-converted from DMS to decimal degrees without assuming WGS84).
- **Validation Verdict:** `REVIEW REQUIRED` (**AREA MISMATCH — SOURCE/GEOMETRY REQUIRES HUMAN REVIEW**).
- **Critical Limitation:** The 76.409-ha Bharveli–Awalajhari boundary must **NOT** be confused or merged with the separately documented 182.3004-ha (183.0895-ha total leasehold) Main Balaghat Mine.
