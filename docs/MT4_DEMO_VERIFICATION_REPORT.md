# READ-ONLY MT4 DEMO VERIFICATION REPORT

**Project:** MnSight — SIH PS 26009  
**Branch:** `feature/utkarsh-gis`  
**Reviewer:** Parth (PR Review Verification)  
**Verification Date:** 2026-09-19  
**Execution Mode:** **STRICT READ-ONLY** (0 files modified, 0 files created, 0 commits, 0 pushes)

---

## Executive Summary

This report provides empirical, code-grounded evidence verifying the state of the MT4 Manganese Prospectivity pipeline on branch `feature/utkarsh-gis`. All findings are classified using one of the four mandated tags:
- `[VERIFIED FROM CODE]`
- `[VERIFIED BY EXECUTION]`
- `[NOT IMPLEMENTED]`
- `[NOT AVAILABLE]`

### Reviewer Disclosure Summary (Parth PR Review)
1. **Software-Demo Heuristics Only:** Synthetic labels are deterministic software-demo heuristics only, created to exercise the software pipeline end-to-end.
2. **NOT Geological Ground Truth:** Synthetic labels are NOT geological ground truth.
3. **Features Used in Heuristic:** The label-generation rule uses: `iron_oxide_ratio_b04_b02`, `elevation_m`, and `slope_deg`.
4. **Overlap with Model Inputs:** These same 3 variables are Random Forest input features.
5. **Intentionally Circular:** Therefore, the synthetic demo is intentionally circular / feature-derived.
6. **No Geological Validation:** Demo Random Forest predictions and any resulting metrics are NOT geological validation (they represent software/pipeline execution success only).
7. **Real Training Gate:** Real MT4 training remains strictly blocked until defensible, verified in-grid ground truth exists ($P > 0, N > 0$).

---

## Final 22-Point Verification Table

| # | Item | Exact Value / Finding | Verification Tag |
|---|---|---|:---:|
| **1** | **Synthetic label formula** | `(iron_oxide_ratio_b04_b02 > 1.45) & (elevation_m > 305.0) & (slope_deg > 1.5)` *(Circular rule: directly uses 3 RF input features)* | `[VERIFIED FROM CODE]` |
| **2** | **Synthetic positive count** | **63** | `[VERIFIED FROM CODE]` |
| **3** | **Synthetic negative count** | **294** | `[VERIFIED FROM CODE]` |
| **4** | **RF input features** | `['elevation_m', 'slope_deg', 'aspect_deg', 'tpi', 'ndvi', 'ndwi', 'iron_oxide_ratio_b04_b02', 'clay_hydroxyl_ratio_b11_b12', 'ferrous_proxy_b12_b08', 'soil_moisture_m3m3']` (10 features) | `[VERIFIED FROM CODE]` |
| **5** | **Soil moisture min** | **0.3612** | `[VERIFIED BY EXECUTION]` |
| **6** | **Soil moisture max** | **0.3612** | `[VERIFIED BY EXECUTION]` |
| **7** | **Soil moisture unique count** | **1** (all 357 cells equal 0.3612; 0 nulls) | `[VERIFIED BY EXECUTION]` |
| **8** | **Train/test split** | **NO HELD-OUT TRAIN/TEST SPLIT EXISTS IN THE CURRENT DEMO PIPELINE.** | `[NOT IMPLEMENTED]` |
| **9** | **Train positive count** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent split verification: 50)* | `[NOT IMPLEMENTED]` |
| **10** | **Train negative count** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent split verification: 235)* | `[NOT IMPLEMENTED]` |
| **11** | **Test positive count** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent split verification: 13)* | `[NOT IMPLEMENTED]` |
| **12** | **Test negative count** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent split verification: 59)* | `[NOT IMPLEMENTED]` |
| **13** | **Accuracy** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent verification: 1.0 / 100%)* | `[NOT IMPLEMENTED]` |
| **14** | **Precision** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent verification: 1.0 / 100%)* | `[NOT IMPLEMENTED]` |
| **15** | **Recall** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent verification: 1.0 / 100%)* | `[NOT IMPLEMENTED]` |
| **16** | **F1** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent verification: 1.0 / 100%)* | `[NOT IMPLEMENTED]` |
| **17** | **Confusion matrix** | **NOT IMPLEMENTED IN CURRENT PIPELINE.** *(Independent resubstitution: `[[294, 0], [0, 63]]`)* | `[NOT IMPLEMENTED]` |
| **18** | **Exact demo model_version** | `"mt4-demo-rf-v1"` | `[VERIFIED FROM CODE]` |
| **19** | **Demo artifact path** | `models/prospectivity/mt4_rf_demo.joblib` | `[VERIFIED FROM CODE]` |
| **20** | **Real-mode gate result** | **BLOCKED** (`Verified in-grid positives: 0`, `Verified negatives: 0`, Message: `"MT4 training blocked: both verified positive and negative in-grid labels are required."`) | `[VERIFIED BY EXECUTION]` |
| **21** | **Isolation Forest status** | **UNCHANGED / UNEXECUTED** (Assessed as mathematically unsuitable with $N=2$ in `MT4_LABEL_READINESS.md`; 0 code changes) | `[VERIFIED FROM CODE]` |
| **22** | **Git status** | **CLEAN / UNMODIFIED** (Working directory state is 100% identical to pre-verification; 0 files modified or created) | `[VERIFIED BY EXECUTION]` |

---

## Detailed Technical Findings

### 1. Synthetic Label Generation Methodology
* **Source Code:** `gis/06_Labels/demo/generate_demo_labels.py` (lines 30–34)
* **Exact Decision Formula:**
  ```python
  is_positive = (
      (grid["iron_oxide_ratio_b04_b02"] > 1.45)
      & (grid["elevation_m"] > 305.0)
      & (grid["slope_deg"] > 1.5)
  )
  ```
* **Every Feature Used:**
  1. `iron_oxide_ratio_b04_b02` (Sentinel-2 band ratio B04/B02)
  2. `elevation_m` (SRTM DEM elevation in meters)
  3. `slope_deg` (SRTM DEM derived slope in degrees)
* **Exact Thresholds & Constants:**
  * `iron_oxide_ratio_b04_b02 > 1.45`
  * `elevation_m > 305.0`
  * `slope_deg > 1.5`
* **Randomization & Seed:** **None**. No stochastic functions or seeds are used.
* **Assignment Logic:**
  * If `is_positive == True` $\rightarrow$ `label = 1`, `label_status = "SYNTHETIC_DEMO"`
  * If `is_positive == False` $\rightarrow$ `label = 0`, `label_status = "SYNTHETIC_DEMO"`
* **Resulting Label Counts:**
  * **Positives ($y=1$):** **63**
  * **Negatives ($y=0$):** **294**
  * **Total Records:** 357 (1 record per grid cell)
* **Circularity & Target Leakage Finding:**
  * **YES, CIRCULAR.** The 3 features defining the positive class (`iron_oxide_ratio_b04_b02`, `elevation_m`, `slope_deg`) are direct members of the 10-feature vector fed into the Random Forest.
  * In real machine learning, this represents **direct target leakage / circular derivation**. For this demo fixture, it was deliberately constructed as a deterministic proxy heuristic solely to test code execution and frontend visualization without fabricating real geological observations.

---

### 2. Soil Moisture Semantics & Verification
* **Source File:** `gis/07_Grid/balaghat_ml_feature_grid_100m.csv`
* **Row Count:** **357**
* **Min Value:** **0.3612**
* **Max Value:** **0.3612**
* **Unique Values:** **1**
* **Null Count:** **0**
* **Finding:**
  * `soil_moisture_m3m3 = 0.3612` for all 357 cells.
  * Represents a **regional environmental baseline** derived from the 2015–2020 ESA CCI Soil Moisture (Combined v08.1) 6-year climatological mean at native $0.25^\circ$ ($\approx 27\,\text{km}$) resolution. A single native pixel covers the entire candidate AOI ($112.8\,\text{ha}$).

---

### 3. Exact Random Forest Input Features
Traced through `data_loader.py` (lines 12–23), `train.py` (line 5), `model.py` (lines 45–48), `run_pipeline.py` (line 42), and verified inside `models/prospectivity/mt4_rf_demo.joblib`:

The **exact 10 features** passed into the Random Forest are:
1. `elevation_m`
2. `slope_deg`
3. `aspect_deg`
4. `tpi`
5. `ndvi`
6. `ndwi`
7. `iron_oxide_ratio_b04_b02`
8. `clay_hydroxyl_ratio_b11_b12`
9. `ferrous_proxy_b12_b08`
10. `soil_moisture_m3m3`

*Note on `soil_moisture_m3m3`:* It is passed into `model.fit(X, y)` and `predict_prospectivity()`. However, because its variance across the grid is zero ($\sigma^2=0$), its mathematical tree split importance is 0.

---

### 4. Train / Test Split Finding
* In `gis/06_Prospectivity/run_pipeline.py` (lines 87–93), the demo pipeline joins the labels directly to the feature grid (`X, y = build_training_data(grid, training_labels)`) and calls `train_random_forest(X, y)` on all 357 rows.
* **Exact Statement:**
  > **"NO HELD-OUT TRAIN/TEST SPLIT EXISTS IN THE CURRENT DEMO PIPELINE."**

---

### 5. Classification Metrics
* The current pipeline does not compute or expose accuracy, precision, recall, F1, or confusion matrix.
* **Pipeline Status:**
  > **"NOT IMPLEMENTED IN CURRENT PIPELINE."**
* **INDEPENDENT VERIFICATION — NOT PART OF EXISTING PIPELINE:**
  *(Note: The numbers below represent offline mathematical verification of the circular heuristic only. They MUST NOT be cited or presented as model performance or geological validation).*
  * *Resubstitution (Fit on 357, evaluated on 357):*
    * Accuracy: **1.0 (100.0%)** *(Mathematical artifact of circular rule)*
    * Precision: **1.0 (100.0%)** *(Mathematical artifact of circular rule)*
    * Recall: **1.0 (100.0%)** *(Mathematical artifact of circular rule)*
    * F1 Score: **1.0 (100.0%)** *(Mathematical artifact of circular rule)*
    * Confusion Matrix: `[[294, 0], [0, 63]]`
  * *Stratified 80/20 Split ($N_{\text{train}}=285, N_{\text{test}}=72$, random_state=42):*
    * Train: 50 Positives, 235 Negatives
    * Test: 13 Positives, 59 Negatives
    * Test Accuracy: **1.0 (100.0%)**, Precision: **1.0**, Recall: **1.0**, F1: **1.0**
    * Test Confusion Matrix: `[[59, 0], [0, 13]]`
  * *Analysis:* The 100% metric is an expected mathematical consequence of learning a circular step-function threshold over its own input features. It indicates software test execution success of the decision tree fitting, NOT geological validation or predictive accuracy. Exposing this metric as model performance would be scientifically misleading, which is why metrics are deliberately NOT implemented in the demo pipeline.

---

### 6. Model Version & Artifact Path
* **Exact Demo Model Version:** `"mt4-demo-rf-v1"`
* **Demo Artifact Path:** `models/prospectivity/mt4_rf_demo.joblib`

---

### 7. Real Mode Gate Execution
* **Execution Command:**
  ```powershell
  .\.venv\Scripts\python.exe gis/06_Prospectivity/run_pipeline.py --mode real
  ```
* **Exit Code:** `0`
* **Exact Console Output Captured:**
  ```text
  MNSIGHT MT4 PROSPECTIVITY PIPELINE
  ----------------------------------
  Execution mode: REAL
  Feature grid cells: 357
  MT4 TRAINING GATE
  -----------------
  Verified in-grid positives: 0
  Verified negatives: 0
  Training status: BLOCKED
  Reason: insufficient ground truth
  Pipeline status: BLOCKED
  Reason: MT4 training blocked: both verified positive and negative in-grid labels are required.
  ```
* **Result:** Verified positives = 0, Verified negatives = 0, Training = **BLOCKED**.

---

### 8. Demo Mode Artifact Inspection (Non-destructive)
* **Artifact Path:** `models/prospectivity/mt4_rf_demo.joblib` (Valid serialized `ProspectivityModel`)
* **Model Version:** `"mt4-demo-rf-v1"`
* **Predictions File:** `gis/06_Prospectivity/prospectivity_predictions.csv`
* **Prediction Count:** **357**
* **Score Range:** **`[0.0, 100.0]`**
* **Class Values:** **`['LOW', 'HIGH']`** ($294$ LOW, $63$ HIGH)

---

### 9. Isolation Forest Status
* **Status:** **UNCHANGED & UNEXECUTED**.
* Documented in `gis/06_Labels/MT4_LABEL_READINESS.md` (lines 84–88) under Section C (*One-Class / Background Classification*).
* Assessed as "Completely Unsuitable" with $N=2$ points in a 9/10-dimensional space ($N \gg d$ required).
* Zero code changes made to Isolation Forest components.

---

### 10. Git Safety Verification
* **Command Executed:**
  ```powershell
  git status --short
  ```
* **Result:** Working directory is 100% identical to the pre-verification baseline. Zero files were created, modified, or deleted during this verification process.
