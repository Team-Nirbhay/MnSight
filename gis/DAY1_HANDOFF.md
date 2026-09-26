# MnSight Day 1 GIS Handoff

## Task
T09 — Select Pilot Geographic Region

## Owner
Utkarsh

## Pilot
Bharveli–Awalajhari, Balaghat, Madhya Pradesh

## Official Reported Area
76.409 ha

## Boundary Points
17

## Source
Government of India / MOEFCC record

## Datum
NOT VERIFIED

## Outputs
- `MnSight_GIS/01_AOI/balaghat_pilot_aoi.geojson`
- `MnSight_GIS/01_AOI/boundary_source.csv`
- `MnSight_GIS/01_AOI/aoi_metadata.json`
- `MnSight_GIS/01_AOI/aoi_validation_report.md`
- `MnSight_GIS/01_AOI/aoi_geometry_audit.md`
- `MnSight_GIS/01_AOI/balaghat_aoi_validation.png`
- `MnSight_GIS/01_AOI/authoritative_boundary_investigation.md`

## Validation
- **Calculated Area (Geodesic):** 112.853 ha
- **Calculated Area (Projected UTM 44N):** 112.780 ha
- **Source-Reported Reference Area:** 76.409 ha
- **Difference:** +36.444 ha (+47.70% geodesic) / +36.371 ha (+47.60% projected)
- **Topology:** Closed polygon ring, 0 self-intersections, valid RFC 7946 counter-clockwise winding.

## Unsupported Assumptions Removed
All unverified conjectures regarding "outer concession / safety perimeter", "net cadastral plot", and specific Everest/Kalianpur datum shift figures have been removed. The datum remains strictly documented as NOT VERIFIED.

## Important Limitation
The 76.409-ha Bharveli–Awalajhari extent must not be confused with the separately documented Main Balaghat Mine lease (182.3004 ha main lease / 183.0895 ha total leasehold). The two geometries are strictly separate.

---

## Team Lead Review & Sign-Off

**Reviewer:** Parth (Team Lead / System Architect)  
**Review Date:** 2026-09-07  
**Decision:** PROVISIONALLY APPROVED FOR DAY 2 PROCESSING

### Governing Constraints (Parth's Directive)

1. **Provisional Candidate Only:** The 17-pillar ~112.8 ha polygon is adopted as the provisional/candidate pilot AOI, NOT as the authoritative government boundary.
2. **No Coordinate Modification / No Assumed Datum:** Do not modify coordinates to force the 76.409 ha figure. Do not assume a datum.
3. **Provisional Labeling Required:** For Day 2 processing, proceed only with tasks that explicitly label the AOI as provisional. Keep 76.409 ha as the source-reported reference.
4. **Parallel Verification:** In parallel, verify the authoritative boundary/datum and determine why the area differs before calling the AOI final.
5. **Leasehold Separation:** Do not merge this with the ~182.3 ha Main Balaghat lease. Keep the two geometries separate.

### T09 Status
```
PROVISIONALLY APPROVED FOR DAY 2 PROCESSING
```

### Day 2 Tasks Greenlit (Under Provisional Labeling)
- **T10** — Satellite preprocessing & feature extraction (provisional AOI clipping envelope)
- **T11** — Generate spatial feature grid (100m × 100m, provisional AOI)
- **T12** — Generate GeoJSON layers (dashboard-ready, provisional tagging)

### Parallel Track
- Authoritative boundary/datum investigation underway — see `01_AOI/authoritative_boundary_investigation.md`
