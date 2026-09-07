# MnSight — AOI Validation Report

**Project:** MnSight (SIH 2025/2026, PS 26009)  
**Task:** T09 — Select Pilot Geographic Region (Day 1)  
**Author:** Utkarsh (Satellite & Geospatial Processing — MT3)  
**Date:** 2026-09-06  

---

## 1. Source Information

- **Mine Name:** Bharveli–Awalajhari Manganese Mine
- **Location:** Awalajhari & Bharveli villages, Balaghat Tehsil and District, Madhya Pradesh
- **Toposheet:** Survey of India 64 C/1
- **Official Reported Area:** 76.409 ha
- **Coordinate Source:** Government of India / MOEFCC environmental-clearance record
- **Source Format:** DMS (Degrees, Minutes, Seconds)
- **Datum Status:** NOT VERIFIED

> **CRITICAL BOUNDARY DISTINCTION:**  
> This boundary is for the 76.409-ha Bharveli–Awalajhari mine. It must NOT be confused or merged with the separately documented 182.3004-ha (183.0895-ha total leasehold) Main Balaghat Mine.

---

## 2. Coordinate Conversion & Verification

- **Number of Source Points:** 17 official Government boundary pillars
- **Conversion Method:** Exact arithmetic DMS-to-decimal degrees (`degrees + minutes/60.0 + seconds/3600.0`, 8 decimal places)

| Point ID | Latitude (DMS) | Longitude (DMS) | Latitude (Decimal) | Longitude (Decimal) |
|:---:|:---|:---|:---:|:---:|
| 1 | `21°50'49.40"N` | `80°13'40.50"E` | 21.84705556 | 80.22791667 |
| 2 | `21°50'4.00"N` | `80°13'40.50"E` | 21.83444444 | 80.22791667 |
| 3 | `21°50'46.305"N` | `80°13'43.452"E` | 21.84619583 | 80.22873667 |
| 4 | `21°50'44.48"N` | `80°14'4.242"E` | 21.84568889 | 80.23451167 |
| 5 | `21°50'16.79"N` | `80°13'23.03"E` | 21.83799722 | 80.22306389 |
| 6 | `21°50'14.16"N` | `80°13'24.16"E` | 21.83726667 | 80.22337778 |
| 7 | `21°50'2.439"N` | `80°13'12.60"E` | 21.83401083 | 80.22016667 |
| 8 | `21°49'53.60"N` | `80°13'7.408"E` | 21.83155556 | 80.21872444 |
| 9 | `21°49'41.33"N` | `80°13'9.74"E` | 21.82814722 | 80.21937222 |
| 10 | `21°49'46.11"N` | `80°13'17.506"E` | 21.82947500 | 80.22152944 |
| 11 | `21°49'53.50"N` | `80°13'26.31"E` | 21.83152778 | 80.22397500 |
| 12 | `21°49'56.60"N` | `80°13'28.60"E` | 21.83238889 | 80.22461111 |
| 13 | `21°49'56.30"N` | `80°13'31.56"E` | 21.83230556 | 80.22543333 |
| 14 | `21°50'5.11"N` | `80°13'33.38"E` | 21.83475278 | 80.22593889 |
| 15 | `21°50'5.30"N` | `80°13'37.12"E` | 21.83480556 | 80.22697778 |
| 16 | `21°50'33.327"N` | `80°13'51.445"E` | 21.84259083 | 80.23095694 |
| 17 | `21°50'39.354"N` | `80°14'1.535"E` | 21.84426500 | 80.23375972 |

**Geographical Range Check:**
- All 17 coordinates fall cleanly within Balaghat Tehsil, Balaghat District (latitude ~21.83°–21.85°N, longitude ~80.22°–80.23°E).
- No coordinate values are malformed or out of bounds. **PASS**

---

## 3. Boundary Traversal & Geometry Validation

### Traversal Order Audit
- Connecting points in numerical order (`1 -> 2 -> 3 -> ... -> 17 -> 1`) results in **6 self-intersections** because points 1 and 2 form a North–South baseline (sharing longitude `80°13'40.50"E`), while points 3, 4, and 5 criss-cross the interior.
- Connecting points along the natural perimeter circuit yields **0 self-intersections**:
  - **Clockwise order:** `1 -> 3 -> 4 -> 17 -> 16 -> 2 -> 15 -> 14 -> 13 -> 12 -> 11 -> 10 -> 9 -> 8 -> 7 -> 6 -> 5 -> 1`
  - **RFC 7946 Counter-Clockwise (CCW) order:** `5 -> 6 -> 7 -> 8 -> 9 -> 10 -> 11 -> 12 -> 13 -> 14 -> 15 -> 2 -> 16 -> 17 -> 4 -> 3 -> 1`

### Topological Metrics
- **Closure:** First vertex matches closing vertex (`polygon_ring[0] == polygon_ring[-1]`) — **PASS**
- **Vertices:** 17 unique source pillars + 1 closing repetition (18 vertices in ring) — **PASS**
- **Self-intersections:** 0 detected in CCW perimeter ring — **PASS**
- **Axis Order:** `[longitude, latitude]` for GeoJSON standard (RFC 7946) — **PASS**

---

## 4. Area Validation (Dual-Method Comparison)

The area was independently calculated using two separate geodetic/projected methods:

| Method | CRS / Ellipsoid | Calculated Area (ha) | Difference vs 76.409 ha | Difference (%) |
|:---|:---|:---:|:---:|:---:|
| **Projected Metric** | UTM Zone 44N (EPSG:32644) | **112.780 ha** | +36.371 ha | +47.60% |
| **Geodesic** | WGS84 Ellipsoid (`pyproj.Geod`) | **112.853 ha** | +36.444 ha | +47.70% |
| **Official Target** | Statutory Source Record | **76.409 ha** | — | — |

Perimeter: **5.891 km**

### Area Finding
> **AREA MISMATCH — SOURCE/GEOMETRY REQUIRES HUMAN REVIEW.**
> 
> The calculated area (~112.8 ha) exceeds the official reported 76.409 ha by +47.70%.  
> As strictly mandated, coordinates have **NOT** been altered, distorted, or reordered merely to force an area match. The discrepancy requires human review and confirmation by Parth before proceeding.

---

## 5. Datum Limitation

The Government coordinate table does **NOT** explicitly state its geodetic datum.

- The coordinates are recorded as converted decimal degrees from original DMS values.
- **Do NOT claim WGS84 for the 17 Government boundary coordinates.**
- An external Mindat point for Balaghat Mine (`21.84995°N, 80.22672°E`, WGS84) is retained purely as contextual reference and does not establish the datum of the Government table.

---

## 6. Final Recommendation

**Final Verdict: `REVIEW REQUIRED`**

**Reason:**  
The polygon is geometrically sound, properly closed, and has 0 self-intersections. However, the calculated area (112.853 ha) exceeds the official source area (76.409 ha) by +47.70%.

**Action Required:**  
Parth must review the AOI package and confirm whether the 17-pillar polygon is accepted as the working pilot AOI for Day 2 satellite processing.

---

## 7. Output Files

| File | Description |
|:---|:---|
| `balaghat_pilot_aoi.geojson` | GeoJSON FeatureCollection with 17-pillar AOI polygon |
| `boundary_source.csv` | Exact DMS strings and converted decimal coordinates |
| `aoi_metadata.json` | Provenance, datum status, and geometry metadata |
| `aoi_geometry_audit.md` | In-depth geometry and coordinate audit |
| `aoi_validation_report.md` | This report |
| `balaghat_aoi_validation.png` | Validation map plot |
