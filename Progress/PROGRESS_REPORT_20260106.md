# Progress Report: 2026-01-06

**Status**: Phase 3 (UI Integration & API Unification)
**Author**: Jules (System Engineer)
**Date**: 2026-01-06

---

## 1. Executive Summary
Phase 3 is active, focusing on unifying the backend scoring logic (V4 series) with the frontend UI. The current codebase shows a mix of legacy V3 definitions and active V4 implementations. The VLM inference pipeline relies on `LMDeploy` (Qwen2-VL) running on `localhost:23334`, bypassed `vision_core.py` for direct API calls.

## 2. Code Review Findings

### 2.1 Backend (`kotaro_api.py`)
- **Version Mismatch**: The docstring claims "V3.0" and uses function names like `call_kotaro_generation_v3`, but the implementation imports `KotaroScorerV4` and logic is clearly V4.2+.
- **VLM Pipeline**: The API calls `LMDeploy` directly (`call_vlm_analysis_v4`), bypassing the `vision_core.py` module. This simplifies the dependency but means `vision_core` optimization (e.g., MiniCPM-V specific logic) is currently unused.
- **Scoring Flow**: `generate_comment` → `call_vlm_analysis_v4` (get base scores/flags) → `scorer.apply_secondary_scoring` (adjust scores) → `scorer.decide_pattern` (determine pattern).

### 2.2 Scoring Logic (`kotaro_scoring_v4.py`)
- **Logic Version**: Implements V4.6.1 logic (Anti-P04 Lock, B-gate for P03 scatter).
- **P06 Bias Source**: The "Close Game" logic in `decide_pattern` contains a hard lock:
  ```python
  if (top1_score - top2_score) <= 0.3:
      if f_costume:
          main_key = "C" # Forces C Branch
  ```
  Combined with `apply_secondary_scoring` adding `+0.7` to C when `f_costume` is true, this creates a feedback loop that forces P06 (Character/Costume) excessively.

### 2.3 Frontend (`TextEditor.tsx`)
- **API Integration**: Correctly handling the V4 response format (`element_scores`, `flags`, `pattern`).
- **Potential Bug**: The `ScoringVisualization` component expects a `subScores` prop (likely mapped from `analysisResult.sub_scores`). However, `kotaro_api.py` returns `base_scores` and `element_scores`, but does *not* explicitly return a `sub_scores` key in the JSON response. This may cause the "Sub Scores" section of the visualization to be empty or undefined.

## 3. Risks & Issues

| Priority | Issue | Description |
|:---|:---|:---|
| **High** | **P06 Scoring Imbalance** | Benchmarks show P06 dominance (30%). Caused by the `f_costume` +0.7 boost combined with "Close Game" overrides. |
| **Medium** | **VRAM Constraints** | Running `LMDeploy` (resident) leaves little room for other models. `vision_core.py` (MiniCPM-V) cannot run simultaneously on 8GB VRAM. |
| **Low** | **Version Confusion** | API docstrings and function names (V3 vs V4) confuse the maintenance of the codebase. |
| **Low** | **UI Visualization** | Missing `sub_scores` data in API response may degrade the scoring visualization in the editor. |

## 4. Next Steps

1.  **Tune P06 Logic**:
    - Reduce `f_costume` secondary scoring boost (e.g., 0.7 → 0.4).
    - Or, relax the "Close Game" hard lock for `f_costume`.
2.  **API Cleanup**:
    - Rename internal functions to reflect V4 status (`call_kotaro_generation_v4`).
    - Update docstrings.
    - Add `sub_scores` to the API response to support frontend visualization (using `base_scores` or `adj_scores` as appropriate).
3.  **Frontend Verification**:
    - Verify if `ScoringVisualization` renders correctly with current data.

---
**Signed**: Jules
