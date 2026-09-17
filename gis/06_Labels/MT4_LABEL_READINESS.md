# MT4 Label Readiness

## Current Status

**MODEL TRAINING NOT YET DEFENSIBLE**

---

## Verified Positive Occurrences

2 external verified positive occurrence/locality reference points provided by Pratik:

| Record ID | Latitude (°N) | Longitude (°E) | Status | Datum / CRS | Source Reference |
|:---|:---:|:---:|:---|:---:|:---|
| `BAL_MN_001` | 21.84995 | 80.22672 | POSITIVE_VERIFIED | EPSG:4326 (WGS84) | Pratik verified mine/locality reference (Mindat Balaghat Mine reference point) |
| `BAL_MN_002` | 21.85000 | 80.23333 | POSITIVE_VERIFIED | EPSG:4326 (WGS84) | Pratik verified mine/locality reference (Balaghat mine locality reference point) |

- Total verified positive points: **2**
- Verified negative / background points: **0**
- Verified Mn% assay values: **None** (pure occurrence reference coordinates; no grade / thickness attributes)

---

## Spatial Audit

An independent geospatial audit evaluated both coordinates against the provisional candidate pilot AOI boundary (`gis/01_AOI/balaghat_pilot_aoi.geojson`) and the 357-cell feature grid (`gis/07_Grid/balaghat_ml_feature_grid_100m.csv` / `.geojson`):

| Check | `BAL_MN_001` | `BAL_MN_002` |
|:---|:---|:---|
| **Inside Provisional AOI Polygon** | `False` (~322 m north of northernmost boundary vertex) | `False` (~328 m north of northernmost boundary vertex) |
| **Inside 357-Cell Feature Grid** | `False` (~368 m north of northernmost cell row) | `False` (~373 m north of northernmost cell row) |
| **Nearest Grid Cell** | `CELL_0349` (centroid 21.846618° N, 80.227311° E) | `CELL_0356` (centroid 21.846647° N, 80.234131° E) |
| **Distance to Nearest Centroid** | 374.3 meters | 374.7 meters |
| **In-Grid Classification** | `OUTSIDE_GRID` (`grid_cell_id = null`) | `OUTSIDE_GRID` (`grid_cell_id = null`) |

### Summary of Grid Status
- **In-grid verified positives:** **0**
- **In-grid verified negatives:** **0**
- **Unlabeled grid cells:** **357**

Neither coordinate has been shifted, snapped, or altered to force an in-grid intersection.

---

## Negative / Background Labels

No verified negative or barren background dataset is currently available.

The 357 unlabeled cells **MUST NOT** be converted automatically into `label = 0`. In mineral exploration and geological prospectivity mapping, an absence of documented mineralization records does not indicate barren ground; it frequently reflects an absence of historic exploration drilling, dense overburden, or lack of surface outcrop exposure.

---

## Boundary Pillars

The 17 AOI boundary coordinates (`gis/01_AOI/boundary_source.csv`) represent spatial perimeter vertices extracted from a Government of India / MOEFCC environmental-clearance record for the Bharveli–Awalajhari concession.

These boundary pillars are **strictly administrative and cadastral perimeter markers**, **NOT** mineralization labels or geological assay observations. They must not be assigned positive or negative target labels.

---

## Provenance

- **Data Contributor:** Pratik (Team Member / Domain Contributor)
- **Supplied Information:** Two point coordinates (`BAL_MN_001` at 21.84995° N, 80.22672° E; `BAL_MN_002` at 21.85000° N, 80.23333° E) confirmed as known mineralized mine / locality reference points.
- **External Cross-Check:** `BAL_MN_001` exactly matches the publicly documented Mindat reference coordinate for the Balaghat Manganese Mine (`21.84995° N, 80.22672° E`, WGS84), independently referenced in `aoi_metadata.json`.
- **Integrity Rule:** Missing provenance has not been invented; no artificial drill logs, borehole depths, or assay percentages have been synthesized.

---

## Evaluation of Machine Learning Formulations

Before determining training status, three potential ML formulations were evaluated for technical defensibility:

### A. Conventional Supervised Binary Classification (e.g. Random Forest, XGBoost)
- **Required Data:** Balanced or stratified sets of verified positive ($y=1$) and verified negative ($y=0$) samples within the feature domain.
- **Suitability with Available Data:** **Completely Unsuitable**. There are 0 in-grid positives and 0 verified negatives.
- **Risk:** Creating heuristic negatives from unlabeled cells causes label noise and severe classification bias.

### B. Positive-Unlabeled (PU) Learning (e.g. Elkan-Noto, Bagging PU)
- **Required Data:** A statistically representative sample of positive occurrences ($P$) and an unlabeled background sample ($U$). Assumes Selected Completely At Random (SCAR) or known propensity.
- **Suitability with Available Data:** **Completely Unsuitable**. With only 2 positive points (both outside the grid), estimating the positive class prior $\pi = P(Y=1)$ or training an empirical propensity function is mathematically impossible ($N=2$ cannot support distribution estimation or cross-validation).
- **Risk:** Extreme instability; single-point leverage; unvalidatable propensity scores.

### C. One-Class / Background Classification (e.g. One-Class SVM, Isolation Forest)
- **Required Data:** A sufficiently dense sample of positive observations to estimate the target support boundary or probability density in the 9-dimensional remote sensing / DEM feature space.
- **Suitability with Available Data:** **Completely Unsuitable**. A 9-dimensional feature space cannot be bounded by 2 points (mathematically requires $N \gg d$).
- **Risk:** Degenerate boundary solutions and arbitrary prospectivity ratings.

---

## Why Training Is Blocked

1. **Zero In-Grid Positives:** No verified positive point intersects the 357-cell feature grid footprint.
2. **Zero Verified Negatives:** No barren ground or negative borehole assays exist to constrain non-mineralized domains.
3. **Severe Small-Sample Constraint:** Even if external points were considered, $N=2$ provides zero statistical power for generalization or validation.
4. **Prohibition of Synthetic Negatives:** Arbitrarily labeling unlabeled cells as negative would corrupt the ground-truth baseline.
5. **Misleading Metrics:** Reporting accuracy, ROC-AUC, F1-score, or prospectivity confidence on $N=2$ (or 0) would constitute false precision and unscientific modeling.

---

## Data Limitations

- **Sparse Point References:** Only two external mine/locality reference coordinates exist.
- **Zero In-Grid Occurrences:** 0 positive points fall within the current candidate grid.
- **Zero Verified Negatives:** No verified barren/background points exist.
- **No Assay / Grade Data:** The label dataset contains no Mn% grade, vein thickness, or geochemical assay values.
- **Spatial Granularity:** Mine/locality centroid coordinates do not define geological orebody boundaries, strike lines, or structural envelopes.
- **Provisional AOI:** The candidate AOI remains provisional (`76.409 ha` reported vs `112.853 ha` calculated); expanding or adjusting the AOI boundary requires administrative sign-off.
- **Unlabeled $\neq$ Barren:** Unlabeled cells may host blind mineralization or depth continuity.
- **Spectral Proxies are Not Direct Detectors:** Sentinel-2 band ratios and DEM derivatives are contextual environmental predictors, not direct chemical sensors for manganese ore.

---

## Required Next Action

> "Obtain a source-backed mineral occurrence/ground-truth dataset intersecting the pilot AOI/grid, or obtain an approved and documented methodology for redefining the pilot AOI so that valid occurrence data can be spatially joined. Background sampling must be explicitly approved/documented before any binary labels are created."
