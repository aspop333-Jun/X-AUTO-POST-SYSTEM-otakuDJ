# 2026-01-07 Progress Report (Code Review & Phase Management)

## 1. Project Status
- **Current Phase:** Phase 3 (UI Integration & API Unification)
- **Status:** ⚠️ Mixed / Ongoing
- **Date:** 2026-01-07

## 2. Code Review Findings

### Backend (`kotaro_api.py`)
- **Version Mismatch:** Docstrings state "V3.0", but logic implements "V4.2" using `KotaroScorerV4`.
- **Vision Engine:** Currently relies *exclusively* on `LMDeploy` (Qwen2-VL). The dedicated `vision_core.py` (MiniCPM-V) is **not integrated**.
- **Data Flow:** Returns `base_scores` (Raw from Qwen) and `element_scores` (Adjusted by Scorer).

### Frontend (`TextEditor.tsx`)
- **Prop Mismatch:** `ScoringVisualization` component expects a `subScores` prop.
- **Issue:** The API response provides `base_scores`, but the frontend code passes `analysisResult.sub_scores` (which is likely undefined).
- **Impact:** Raw scores comparison (Before vs After) may not be visualizing correctly, limiting the user's ability to see how logic adjusted the final scores.

### Scoring Logic (`kotaro_scoring_v4.py`)
- **P06 Dominance Root Cause:**
    - `apply_secondary_scoring`: `f_costume` adds **+0.7** to Score C.
    - `decide_pattern`: "Close Game" logic (diff <= 0.3) forces Pattern C (P06) if `f_costume` is true.
    - **Result:** Even if another pattern is slightly higher, strong costume features force P06, explaining the 30% dominance observed in V4.7 benchmarks.

### Infrastructure (`vision_core.py`)
- **Ready State:** Implements `MiniCPM-V` with INT4 quantization and VRAM management (`unload()` method).
- **Potential:** Can be used for "Second Opinion" or replacing Qwen if VRAM allows switching, but currently dormant.

## 3. Risks & Challenges
1.  **VRAM Bottleneck (RTX 4060 8GB):**
    - Running `LMDeploy` (Server) and `vision_core` (On-demand) simultaneously is likely impossible.
    - **Mitigation:** Must implement "Serial Execution" (Unload Qwen -> Load MiniCPM -> Unload -> Load Qwen) OR optimize one model to do everything.
2.  **Scoring Imbalance:**
    - Emotional patterns (P01, P05, P07-P09) are being cannibalized by P06/P11/P12 due to the aggressive "safety logic" and costume boosting.

## 4. Next Steps (Prioritized)
1.  **Frontend Repair:**
    - Fix `TextEditor.tsx` to correctly map `base_scores` (from API) to `subScores` (in component).
2.  **Scoring Adjustment:**
    - Reduce `f_costume` boost (e.g., +0.7 -> +0.4).
    - Relax "Close Game" logic to allow emotional patterns to win if they are within striking distance.
3.  **Vision Decision:**
    - Determine if Qwen2-VL (Current) is sufficient for "Emotion Detection". If not, prototype the "Model Switching" pipeline using `vision_core.py`.
