# Authoritative Boundary & Datum Investigation
# Bharveli–Awalajhari 17-Pillar Provisional Candidate Pilot AOI

**Project:** MnSight — AI/ML + Remote Sensing + Geospatial Decision Support  
**Task:** Parallel Track — Authoritative Boundary Verification  
**Engineer:** Utkarsh (GIS / Remote Sensing — MT3)  
**Initiated:** 2026-09-07  
**Status:** INVESTIGATION IN PROGRESS

---

## 1. Problem Statement

The 17-pillar polygon constructed from Government of India / MOEFCC environmental-clearance coordinates yields a calculated area of ~112.853 ha (geodesic) / ~112.780 ha (projected UTM 44N). The official source-reported area for the Bharveli–Awalajhari mine is **76.409 ha**. This represents a discrepancy of **+36.444 ha (+47.70%)**.

This investigation seeks to determine **why** the area differs, and whether the 17-pillar polygon can be declared the authoritative government boundary or whether a different/refined boundary is required.

---

## 2. Epistemic Classification Framework

Every finding in this investigation is classified as one of:

| Classification | Definition |
|:---|:---|
| **VERIFIED** | Supported by documentary evidence from the source record or an independent authoritative source. |
| **PLAUSIBLE HYPOTHESIS** | Consistent with known information but NOT independently confirmed. Must not be treated as established fact. |
| **UNRESOLVED** | Insufficient information to determine. Requires additional evidence. |

---

## 3. What Is VERIFIED

| # | Finding | Evidence | Classification |
|:---:|:---|:---|:---:|
| V1 | The source document provides exactly 17 boundary-pillar coordinates in DMS format. | MOEFCC environmental-clearance record, as reproduced in the Satellite & Geospatial Data Reference PDF. | **VERIFIED** |
| V2 | The source document states an official project area of 76.409 hectares. | Same source document. | **VERIFIED** |
| V3 | The source document does NOT explicitly state the geodetic datum of the 17 coordinates. | Direct inspection of the source coordinate table — no datum field present. | **VERIFIED** |
| V4 | The DMS-to-decimal conversion is arithmetically correct (degrees + minutes/60 + seconds/3600). | Independently audited in Day 1 audit script; all 17 points verified. | **VERIFIED** |
| V5 | The 17-pillar polygon, when ordered as a non-self-intersecting perimeter ring, yields ~112.8 ha by two independent methods (geodesic on WGS84 ellipsoid and projected UTM 44N). | `pyproj.Geod` and EPSG:32644 metric area, both audited in `day1_aoi_build.py`. | **VERIFIED** |
| V6 | The polygon is topologically valid: closed ring, 0 self-intersections, RFC 7946 counter-clockwise winding. | Geometry audit Section 6. | **VERIFIED** |
| V7 | The raw numerical order (1→2→3→...→17) does NOT form a valid boundary traversal; it produces 6 self-intersections. | Geometry audit Section 4. | **VERIFIED** |
| V8 | The Bharveli–Awalajhari mine (76.409 ha source-reported) and the Main Balaghat Mine (182.3004 ha main lease / 183.0895 ha total leasehold, IBM code 40MPR01002) are separately documented entities in Government records. | MCDR inspection reports, IBM violation notices, and the Confidential Research Dossier all reference separate lease extents. | **VERIFIED** |
| V9 | The IBM inspection reports reference two surveyed ground points within the lease — Mineral Reject Dump BD (E 420299, N 2416733) and Reclaimed Old Pit (E 421017, N 2417184) — in an unstated grid coordinate system. | IBM MCDR inspection report dated 2024-11-28. | **VERIFIED** |

---

## 4. Plausible Hypotheses (NOT Confirmed)

### H1: Internal Exclusion Zones

**Hypothesis:** The 76.409 ha figure may represent the **net approved forest diversion / mining area** within a larger gross bounded perimeter (~112.8 ha). MOEFCC environmental clearances in India commonly delineate a gross boundary that encompasses both the approved mining/project footprint and areas excluded from clearance (reserved forest, buffer zones, water bodies, village land not covered by the clearance).

**Supporting indicators (not proof):**
- The +47.7% discrepancy is large but falls within the range of typical gross-vs-net differences observed in Indian EC records.
- The IBM inspection records reference land-use categories within the lease: active reject dump (58.928 ha of land put to use), backfilled pit (0.15 ha), afforestation area — suggesting not all enclosed land is approved mining area.

**What would confirm it:** The approved Mining Plan or Scheme of Mining document, which typically includes a lease map showing internal land-use zones and the net area approved for operations.

**Classification:** **PLAUSIBLE HYPOTHESIS**

---

### H2: Datum Shift

**Hypothesis:** The source coordinates may be referenced to an Indian geodetic datum (e.g., Everest 1830, Kalianpur 1875, or Indian 1975) rather than WGS84. A datum transformation could shift coordinates and alter the computed area.

**Analysis of plausibility:**
- For the Balaghat region (~21.8°N, 80.2°E), the typical shift between Everest-based Indian datums and WGS84 is approximately 300–500 m in position.
- However, a uniform datum shift translates the entire polygon without significantly changing its shape or area. The area difference due to computing on an Everest ellipsoid vs WGS84 ellipsoid is typically <0.1% for a polygon of this size — far less than the observed +47.7%.
- Therefore, datum alone almost certainly does NOT explain the 36.4 ha area discrepancy.
- Datum shift IS relevant for absolute positioning accuracy (where features appear on a map) but NOT for explaining the area mismatch.

**What would confirm it:** The original survey metadata, KML/shapefile, or the Mining Plan from the Survey of India Toposheet 64 C/1 workflow, which would state the datum explicitly.

**Classification:** **PLAUSIBLE HYPOTHESIS** (for positional accuracy); **IMPLAUSIBLE as sole explanation** for the area discrepancy.

---

### H3: Subset of Boundary Points

**Hypothesis:** The 17 points listed in the EC record may define the gross perimeter, while a subset of points (or additional unlisted internal points) defines the net 76.409 ha area.

**Supporting indicators (not proof):**
- Government EC records sometimes tabulate all demarcation pillars, including those that form internal partition lines (e.g., separating forest land from non-forest land within the same bounded area).
- Without the approved mining plan map, it is impossible to determine whether any of the 17 points serve as internal partition pillars rather than perimeter pillars.

**What would confirm it:** The approved Mining Plan lease map, or a surveyed KML/shapefile from MOIL/IBM.

**Classification:** **PLAUSIBLE HYPOTHESIS**

---

### H4: Transcription Error in Coordinates

**Hypothesis:** One or more DMS coordinate values in the source document may contain a transcription error, causing the polygon to enclose more area than intended.

**Analysis of plausibility:**
- The polygon is topologically clean and forms a geographically reasonable shape over the known mine area.
- The Mindat WGS84 reference point (21.84995°N, 80.22672°E) falls within the polygon, consistent with the mine being located there.
- No individual vertex appears obviously misplaced or isolated.
- A single-digit error in seconds (e.g., 49.40" vs 39.40") could shift a vertex by ~300 m and substantially affect area.

**What would confirm it:** Cross-referencing the EC record coordinates against the original survey/demarcation register or the approved Mining Plan.

**Classification:** **PLAUSIBLE HYPOTHESIS** (cannot be ruled out without source verification)

---

### H5: The 76.409 ha Figure Refers to a Different Metric

**Hypothesis:** The 76.409 ha may refer to a metric other than the geodesic area enclosed by the 17-pillar perimeter — for example, the area of specific cadastral plots (khasra), the forest area under diversion, or the operational footprint area.

**Classification:** **PLAUSIBLE HYPOTHESIS**

---

## 5. Unresolved Questions

| # | Question | Required Evidence | Status |
|:---:|:---|:---|:---:|
| U1 | What is the geodetic datum of the 17 source coordinates? | Original survey metadata, KML, or Mining Plan | **UNRESOLVED** |
| U2 | Does the 76.409 ha figure represent net approved area within a larger gross boundary? | Approved Mining Plan / Scheme of Mining lease map | **UNRESOLVED** |
| U3 | Are any of the 17 boundary points internal partition pillars rather than perimeter pillars? | Mining Plan map with pillar classification | **UNRESOLVED** |
| U4 | What is the datum of the IBM inspection grid coordinates (E 420299, N 2416733 etc.)? | IBM Jabalpur Regional Office confirmation, or MOIL Survey Office (Mr. Pawan Rana, Sr. Manager Survey, Balaghat Mine) | **UNRESOLVED** |
| U5 | Can the 17-pillar polygon be declared the authoritative government boundary? | Requires resolution of U1–U4 | **UNRESOLVED** |

---

## 6. Verification Roadmap

### Priority Actions

| Priority | Action | Contact / Source | Expected Outcome |
|:---:|:---|:---|:---|
| 1 | Request the approved Mining Plan / Scheme of Mining for Bharveli–Awalajhari | IBM Nagpur or Jabalpur Regional Office; MOIL; PARIVESH annexures | Lease boundary map with internal zones, datum, and net area breakdown |
| 2 | Request the KML/shapefile boundary or original survey register | MOIL Balaghat — Sr. Manager (Survey), Mr. Pawan Rana | Authoritative digital boundary with stated datum |
| 3 | Confirm datum of IBM inspection grid coordinates | IBM Jabalpur Regional Office — Senior Mining Geologist (signed 2023-24 report) | Collapse the ~320 m positional ambiguity for surface infrastructure points |
| 4 | Obtain PARIVESH EC letter / EIA annexures for Bharveli–Awalajhari | PARIVESH portal (proponent: MOIL, district: Balaghat) | May contain the lease map and area breakdown |

### Resolution Criteria

The provisional AOI can be promoted to **authoritative** only when:
1. The geodetic datum of the 17 source coordinates is confirmed by documentary evidence.
2. The reason for the 112.853 ha vs 76.409 ha discrepancy is explained by documentary evidence (not hypothesis).
3. The resulting boundary has been cross-checked against an independent authoritative source (Mining Plan, KML, or survey register).

Until all three criteria are met, the AOI remains **PROVISIONAL_CANDIDATE**.

---

## 7. Current Conclusion

```
INVESTIGATION STATUS: IN PROGRESS
AOI CLASSIFICATION:   PROVISIONAL_CANDIDATE
DATUM:                NOT VERIFIED
AREA DISCREPANCY:     UNRESOLVED (+47.70%, 112.853 ha vs 76.409 ha)
AUTHORITATIVE STATUS: NON_AUTHORITATIVE — pending Mining Plan / survey verification
```
