# VRM Character Pipeline Skill Design

## Goal

Record the verified path from GVHMR motion capture through pose JSON and VRMA to reusable VRM characters, so future character imports do not repeat the VRM0/VRM1 basis investigation.

## Deliverables

1. Add a concise end-to-end character pipeline section to `README.md`.
2. Record the verified Nanachi retargeting result in `history.md`.
3. Create the global Codex skill `vrm-character-pipeline` under `C:\Users\stw_s\.codex\skills\`.

## Documentation Boundaries

- `README.md` is the human entry point: source license, T-Pose/humanoid requirements, runtime activation, pose/VRMA comparison, and verification commands.
- `history.md` records the completed behavior and root cause: VRM0 Alicia pose JSON and VRM1 character quaternion bases differ by a 180-degree Y-axis conjugation; humanoid left/right names remain semantic and must not be swapped by screen position.
- `SKILL.md` is the operational checklist for future Codex work. It references existing project scripts and tests instead of duplicating implementation.

## Skill Triggers

Use the skill when importing or converting VRM characters, retargeting GVHMR or pose JSON motion, comparing VRMA against pose JSON, or diagnosing mirrored limbs, crossed shoulders, reversed facing, sinking, or broken humanoid animation.

## Workflow

1. Confirm source URL, author, license, redistribution, modification, attribution, and character-IP limits.
2. Keep third-party binaries under ignored `local_assets/characters/`.
3. Inspect VRM version, humanoid mapping, T-Pose, expressions, Look At, and Spring Bone.
4. Establish a neutral-pose baseline before testing motion.
5. Validate GVHMR pose JSON on Alicia, then retarget the same timestamps to the target character.
6. Preserve humanoid left/right semantics. When moving Alicia VRM0-derived quaternions to a VRM1 basis, use Y-axis conjugation `[-x, y, -z, w]`; do not swap bone names from projected X position.
7. Compare at least one asymmetric arm frame, one raised-arm frame, one leg-crossing frame, and neutral/rest.
8. Compare generated VRMA with pose JSON in the existing comparison page before approving an animation asset.
9. Run the focused JavaScript and Python regression checks and inspect browser console warnings/errors.

## Failure Handling

- If neutral pose is already wrong, fix T-Pose or humanoid mapping before motion code.
- If timing is correct but limbs are mirrored or collapsed, trace coordinate basis and bone semantics separately.
- If only VRMA fails, inspect rest hips and track mapping; do not add per-character pose offsets first.
- Keep invalid or license-restricted assets local and out of release artifacts.

## Verification

- `node scratch/test_vrma_retarget_math.mjs`
- `node scratch/test_active_character_pages.mjs`
- `node scratch/test_vrma_preview_guard.mjs`
- `python scratch/test_nanachi_vrm.py`
- Browser QA on `demo.html?poseId=1`, `demo.html?poseId=2`, `character_pool.html`, and `demo_vrma_vs_pose_json.html`.

## Scope

No new converter, runtime abstraction, model binary, or duplicated helper is added. Unity/UniVRM export baking remains a separate deferred phase.
