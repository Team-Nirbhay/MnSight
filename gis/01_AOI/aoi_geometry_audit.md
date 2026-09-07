# AOI Geometry Audit

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support for Manganese Exploration and Production  
**Task:** T09 — Select Pilot Geographic Region (Day 1)  
**Engineer:** Utkarsh (Satellite & Geospatial Processing — MT3)  
**Date:** 2026-09-06  

---

## 1. Source

### Primary Source
- **Document:** *"Balaghat / MnSight — Satellite & Geospatial Data Reference"*
- **Issuing Body / Authority:** Government of India / Ministry of Environment, Forest and Climate Change (MOEFCC) environmental-clearance records.
- **Project Named in Source:** Bharveli–Awalajhari Manganese Mine.
- **Location:** Awalajhari & Bharveli villages, Balaghat Tehsil and District, Madhya Pradesh.
- **Topographic Sheet:** Survey of India Toposheet 64 C/1.
- **Official Concession Area:** 76.409 hectares.

### Supporting Sources Examined
1. *"Balaghat Mine MnSight Confidential Research Dossier"*
   - Confirms the separate underground operation operated by MOIL Limited under IBM mine code `40MPR01002`, covering a separate 182.3004 ha main leasehold (183.0895 ha total leasehold).
2. *"MnSight Manganese Exploration & Production Intelligence Platform — Operational Data Supplement"*
   - Confirms the operational surface boundary distinction and emphasizes that statutory production reports are tied to the 182.3004 ha lease.

> **CRITICAL BOUNDARY DISTINCTION:** The 76.409-ha Bharveli–Awalajhari mine boundary must NOT be merged, combined, or confused with the separately documented 182.3004-ha / 183.0895-ha Main Balaghat Mine leasehold.

---

## 2. Boundary

The primary source document provides exactly 17 official Government boundary-pillar coordinates:

| Point ID | Latitude (DMS) | Longitude (DMS) |
|:---:|:---|:---|
| 1 | 21°50'49.40"N | 80°13'40.50"E |
| 2 | 21°50'4.00"N | 80°13'40.50"E |
| 3 | 21°50'46.305"N | 80°13'43.452"E |
| 4 | 21°50'44.48"N | 80°14'4.242"E |
| 5 | 21°50'16.79"N | 80°13'23.03"E |
| 6 | 21°50'14.16"N | 80°13'24.16"E |
| 7 | 21°50'2.439"N | 80°13'12.60"E |
| 8 | 21°49'53.60"N | 80°13'7.408"E |
| 9 | 21°49'41.33"N | 80°13'9.74"E |
| 10 | 21°49'46.11"N | 80°13'17.506"E |
| 11 | 21°49'53.50"N | 80°13'26.31"E |
| 12 | 21°49'56.60"N | 80°13'28.60"E |
| 13 | 21°49'56.30"N | 80°13'31.56"E |
| 14 | 21°50'5.11"N | 80°13'33.38"E |
| 15 | 21°50'5.30"N | 80°13'37.12"E |
| 16 | 21°50'33.327"N | 80°13'51.445"E |
| 17 | 21°50'39.354"N | 80°14'1.535"E |

---

## 3. Coordinate Conversion

Every DMS coordinate string was converted to decimal degrees using exact arithmetic:
$$\text{Decimal Degrees} = \text{Degrees} + \frac{\text{Minutes}}{60.0} + \frac{\text{Seconds}}{3600.0}$$

Results (rounded to 8 decimal places):

| Point ID | Latitude (DMS) | Longitude (DMS) | Latitude (Decimal) | Longitude (Decimal) |
|:---:|:---|:---|:---:|:---:|
| 1 | 21°50'49.40"N | 80°13'40.50"E | 21.84705556 | 80.22791667 |
| 2 | 21°50'4.00"N | 80°13'40.50"E | 21.83444444 | 80.22791667 |
| 3 | 21°50'46.305"N | 80°13'43.452"E | 21.84619583 | 80.22873667 |
| 4 | 21°50'44.48"N | 80°14'4.242"E | 21.84568889 | 80.23451167 |
| 5 | 21°50'16.79"N | 80°13'23.03"E | 21.83799722 | 80.22306389 |
| 6 | 21°50'14.16"N | 80°13'24.16"E | 21.83726667 | 80.22337778 |
| 7 | 21°50'2.439"N | 80°13'12.60"E | 21.83401083 | 80.22016667 |
| 8 | 21°49'53.60"N | 80°13'7.408"E | 21.83155556 | 80.21872444 |
| 9 | 21°49'41.33"N | 80°13'9.74"E | 21.82814722 | 80.21937222 |
| 10 | 21°49'46.11"N | 80°13'17.506"E | 21.82947500 | 80.22152944 |
| 11 | 21°49'53.50"N | 80°13'26.31"E | 21.83152778 | 80.22397500 |
| 12 | 21°49'56.60"N | 80°13'28.60"E | 21.83238889 | 80.22461111 |
| 13 | 21°49'56.30"N | 80°13'31.56"E | 21.83230556 | 80.22543333 |
| 14 | 21°50'5.11"N | 80°13'33.38"E | 21.83475278 | 80.22593889 |
| 15 | 21°50'5.30"N | 80°13'37.12"E | 21.83480556 | 80.22697778 |
| 16 | 21°50'33.327"N | 80°13'51.445"E | 21.84259083 | 80.23095694 |
| 17 | 21°50'39.354"N | 80°14'1.535"E | 21.84426500 | 80.23375972 |

**Spatial Range Check:**
- Latitude span: 21.82814722°N to 21.84705556°N (span ~2.10 km)
- Longitude span: 80.21872444°E to 80.23451167°E (span ~1.63 km)
- All coordinates fall strictly within Balaghat Tehsil, Balaghat District, MP.

---

## 4. Point Order

An exhaustive topological audit was performed to determine whether the source list order represents sequential polygon boundary traversal:

1. **Evaluation of Raw Table Sequence (1 → 2 → 3 → ... → 17):**
   - Point 1 (`21.84705556°N, 80.22791667°E`) and Point 2 (`21.83444444°N, 80.22791667°E`) share the exact same longitude (`80°13'40.50"E`), forming a North–South baseline spanning 1,396.4 m.
   - Connecting directly from Point 2 to Point 3 jumps 1,304.0 m back North.
   - Connecting Point 4 to Point 5 jumps 1,458.0 m diagonally Southwest across the mine area.
   - **Result:** Directly connecting in raw numerical sequence produces **6 self-intersections** (criss-crossing edges 1-2 vs 4-5, 1-2 vs 15-16, 2-3 vs 4-5, 2-3 vs 15-16, 3-4 vs 17-1, 4-5 vs 17-1). The raw numerical sequence is an indexing order, not a single non-intersecting boundary traversal.

2. **Continuous Perimeter Traversal Order:**
   - Traversing the physical boundary pillars continuously along the perimeter:
     - Clockwise circuit: `1 → 3 → 4 → 17 → 16 → 2 → 15 → 14 → 13 → 12 → 11 → 10 → 9 → 8 → 7 → 6 → 5 → 1`
     - Counter-Clockwise circuit (RFC 7946 GeoJSON standard): `5 → 6 → 7 → 8 → 9 → 10 → 11 → 12 → 13 → 14 → 15 → 2 → 16 → 17 → 4 → 3 → 1`
   - In this order, consecutive edge lengths range consistently between 85.5 m and 1,121.5 m with **0 self-intersections**.

---

## 5. Polygon Construction

- **Coordinate Format:** GeoJSON RFC 7946 standard `[longitude, latitude]`.
- **Winding Order:** Counter-Clockwise (CCW) right-hand rule for outer polygon ring (signed area = $+9.8587 \times 10^{-5}$).
- **Ring Closure:** Explicitly closed by repeating the first vertex at the end (total 18 vertices for 17 unique boundary pillars).
- **No artificial vertex modification:** No points were deleted, added, smoothed, or altered.

---

## 6. Geometry Validation

| Metric | Requirement | Result | Status |
|:---|:---|:---|:---:|
| **Polygon Closure** | First vertex == Last vertex | Verified (`[80.22306389, 21.83799722]` == `[80.22306389, 21.83799722]`) | **PASS** |
| **Unique Vertex Count** | Exactly 17 source pillars | 17 unique pillars present | **PASS** |
| **Self-Intersections** | 0 self-intersections | 0 detected | **PASS** |
| **Axis Convention** | `[longitude, latitude]` | Verified RFC 7946 compliance | **PASS** |
| **Coordinate Validity** | Valid range [-180, 180], [-90, 90] | All values within valid geographical bounds | **PASS** |

---

## 7. Area Validation

The polygon area was independently recalculated using two separate, rigorous geodetic methods:

| Method | Coordinate System / Ellipsoid | Calculated Area (ha) | Perimeter (km) |
|:---|:---|:---:|:---:|
| **Method 1: Projected Metric CRS** | UTM Zone 44N (EPSG:32644) | **112.780 ha** | 5.891 km |
| **Method 2: Geodesic Polygon Area** | WGS84 Ellipsoid (`pyproj.Geod`) | **112.853 ha** | 5.891 km |

Both methods yield consistent results (~112.8 ha), differing by only 0.073 ha (0.06%) due to map projection scale factor away from the central meridian.

---

## 8. Official Area & Area Difference

- **Official Source Reported Area:** **76.409 ha**
- **Calculated Polygon Area (Geodesic):** **112.853 ha**
- **Calculated Polygon Area (Projected UTM 44N):** **112.780 ha**
- **Absolute Difference:** **+36.444 ha** (Geodesic) / **+36.371 ha** (Projected)
- **Percentage Difference:** **+47.70%** (Geodesic) / **+47.60%** (Projected)

> ### **AREA MISMATCH — SOURCE/GEOMETRY REQUIRES HUMAN REVIEW.**
> The calculated area of the 17-pillar boundary (~112.8 ha) exceeds the official reported area (76.409 ha) by +47.70%.  
> As strictly required by engineering guidelines, coordinates have **NOT** been modified or distorted to artificially force an area match.

---

## 9. Datum

- **Datum Status:** `NOT VERIFIED`
- The source Government coordinate table does not explicitly specify its geodetic datum.
- Coordinates are stored as converted decimal degrees. **They MUST NOT be falsely claimed as WGS84.**
- An external reference point from Mindat for Balaghat Mine (`21.84995°N, 80.22672°E`, WGS84) is retained solely as a regional contextual check and does not prove the datum of the 17 Government boundary points.

---

## 10. Unsupported Assumptions Removed

In accordance with user instructions, the following speculative claims from the previous iteration have been **strictly removed**:
1. **Removed:** Claim that 112.853 ha represents an "outer concession".
2. **Removed:** Claim that 112.853 ha is a "statutory safety perimeter".
3. **Removed:** Claim that 76.409 ha is a "net cadastral/khasra area".
4. **Removed:** Claim that the datum is definitely Everest 1956 or Kalianpur 1975.
5. **Removed:** Claim that there is definitely a 300–400 m datum shift.

These are unproven by the supplied source documents and have been eliminated from the Day-1 conclusions.

---

## 11. Final Status

```
DAY 1 STATUS: REVIEW REQUIRED
```

**Reason:** Geometry and topological structure are 100% sound (closed, 0 self-intersections, valid conversion), but the area discrepancy (+47.70% over official 76.409 ha) represents an unresolved source/geometry mismatch that requires team lead confirmation.

---

## 12. Next Action

1. ~~Submit this audit document along with DAY1_HANDOFF.md and balaghat_aoi_validation.png to Parth.~~ **DONE** (2026-09-07).
2. ~~Parth must review and confirm whether the 17-pillar boundary (112.853 ha) is accepted as the operational working AOI for satellite clipping.~~ **DONE** — Parth provisionally approved (see Section 13).
3. ~~DO NOT start Day 2 processing until Parth confirms the pilot AOI.~~ **GREENLIT** — Day 2 processing may proceed under provisional labeling rules.

---

## 13. Team Lead Formal Decision & Day 2 Greenlight

**Reviewer:** Parth (Team Lead / System Architect)  
**Review Date:** 2026-09-07  
**Previous Status:** `REVIEW REQUIRED`  
**Updated Status:** `PROVISIONALLY APPROVED FOR DAY 2 PROCESSING`

### Decision Summary

Parth reviewed the Day 1 audit, including the +47.70% area mismatch (112.853 ha calculated vs 76.409 ha source-reported). The 17-pillar polygon is adopted as a **provisional/candidate pilot AOI** for Day 2 satellite processing, subject to the following binding constraints:

### Governing Constraints

| # | Constraint |
|:---:|:---|
| 1 | Use the 17-pillar ~112.8 ha polygon as the **provisional/candidate pilot AOI**, NOT as the authoritative government boundary. |
| 2 | Do **NOT** modify coordinates to force the 76.409 ha figure. Do **NOT** assume a datum. |
| 3 | For Day 2 processing, proceed only with tasks that **explicitly label the AOI as provisional**. Keep 76.409 ha as the source-reported reference. |
| 4 | In parallel, **verify the authoritative boundary/datum** and determine why the area differs before calling the AOI final. |
| 5 | Do **NOT** merge this with the ~182.3 ha Main Balaghat lease. Keep the two geometries separate. |

### Day 2 Tasks Greenlit

- **T10** — Satellite preprocessing & feature extraction (provisional AOI clipping envelope)
- **T11** — Generate spatial feature grid (100m × 100m, provisional AOI)
- **T12** — Generate GeoJSON layers (dashboard-ready, provisional tagging)

### Parallel Track

Authoritative boundary/datum investigation is underway — see [authoritative_boundary_investigation.md](file:///c:/Users/utkarsh/Desktop/goverment/MnSight_GIS/01_AOI/authoritative_boundary_investigation.md).

```
CURRENT STATUS: PROVISIONALLY APPROVED FOR DAY 2 PROCESSING
```
