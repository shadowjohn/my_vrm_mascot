# UniVRM Rotational BVH PoC Design

## Goal

Build a Blender-validated rotational BVH control path before installing Unity or integrating UniVRM. The PoC compares the official UniVRM T-pose BVH with a BVH generated from Pose Library item `#191` while keeping the existing positional BVH exporter unchanged.

## Scope

This phase includes:

- Downloading the official UniVRM viewer BVH as the control asset.
- Importing the control BVH with Blender 4.5.
- Reusing its T-pose hierarchy for item `#191`.
- Applying `#191` local bone quaternions and hips translation.
- Exporting a Blender-sampled rotational BVH.
- Re-importing both BVH files for structural and motion validation.

This phase excludes:

- Unity Editor installation.
- UniVRM VRMA conversion, import, or viewer integration.
- Baking `manualCorrections`, `boneOffsets`, or `handPoseOverride`.
- Finger animation, because the official reference hierarchy has no finger bones.
- Pose Library API, database, server, or browser-runtime changes.
- Changes to `scripts/gvhmr_pt_to_bvh.py`, which remains a positional Blender proof path.

## Inputs And Outputs

The control input is the official UniVRM sample:

```text
https://github.com/vrm-c/UniVRM/blob/master/Packages/VRM10/Samples~/VRM10Viewer/Motions/vrm10viewer_test_motion.txt
```

The experiment input is the corrected Pose JSON currently registered as item `#191`:

```text
local_assets/pose_db/corrected/20260629_015250_be281857_pose_191_corrected_pose.json
```

Generated and downloaded assets stay local-only:

```text
local_assets/univrm_poc/univrm_reference.bvh
local_assets/univrm_poc/pose_191_rotational.bvh
```

No generated BVH or Unity asset is committed.

## Architecture

Add one Blender-side converter responsible for the complete experiment path. It imports the reference BVH, preserves the reference armature rest hierarchy, removes the reference action, maps Pose JSON bones to reference bones, applies sampled pose data, and delegates final BVH serialization to Blender's native exporter.

The converter must not implement its own quaternion-to-Euler writer. Blender owns pose evaluation, Euler channel generation, and BVH serialization so this PoC becomes the reference behavior for a later pure-Python implementation.

The test harness launches Blender in background mode and validates the generated file by re-importing it. A small synthetic Pose JSON fixture exercises the converter without depending on item `#191`; the real item remains an explicit integration check.

## Bone Mapping

The converter uses this explicit mapping:

| Pose JSON | Reference BVH |
| --- | --- |
| `hips` | `Hips` |
| `spine` | `Spine` |
| `chest` | `Spine1` |
| `neck` | `Neck` |
| `leftShoulder` | `LeftShoulder` |
| `leftUpperArm` | `LeftArm` |
| `leftLowerArm` | `LeftForeArm` |
| `leftHand` | `LeftHand` |
| `rightShoulder` | `RightShoulder` |
| `rightUpperArm` | `RightArm` |
| `rightLowerArm` | `RightForeArm` |
| `rightHand` | `RightHand` |
| `leftUpperLeg` | `LeftUpLeg` |
| `leftLowerLeg` | `LeftLeg` |
| `leftFoot` | `LeftFoot` |
| `leftToes` | `LeftToeBase` |
| `rightUpperLeg` | `RightUpLeg` |
| `rightLowerLeg` | `RightLeg` |
| `rightFoot` | `RightFoot` |
| `rightToes` | `RightToeBase` |

Pose JSON quaternion arrays use `[x, y, z, w]`. Blender pose bones receive `(w, x, y, z)` with `rotation_mode = 'QUATERNION'`. The quaternions are treated as local deltas from the T-pose rest hierarchy, matching how the current browser runtime applies Pose JSON rotations to normalized humanoid bones.

## Frame Sampling

- Use `fps` from Pose JSON and reject missing, zero, or negative values.
- Frame numbers start at Blender frame `1`.
- Convert each key time with `round(time_ms * fps / 1000) + 1`.
- Normalize every quaternion before insertion.
- Enforce quaternion sign continuity so adjacent equivalent quaternions do not take the long interpolation path.
- Apply `hips_position` only to the `Hips` pose bone.
- Leave all non-root pose-bone locations at zero.
- Export the full frame range represented by Pose JSON.

The real `#191` integration output must contain `732` sampled frames. Its source duration remains `24367 ms` at the source FPS.

## Error Handling

The converter exits non-zero with a concise error when:

- The reference BVH, Pose JSON, or output path is missing.
- Blender cannot import or export BVH.
- Pose JSON has no usable `bones`, no valid FPS, or no mapped bone tracks.
- `Hips` is absent from the imported reference armature.
- A quaternion is malformed, non-finite, or has zero length.

Missing optional mapped bones are reported and skipped. The conversion fails only when no animation remains or the root cannot be produced.

## Validation

The control BVH must:

- Import successfully in Blender 4.5.
- Expose an armature with the expected humanoid hierarchy.
- Contain `4007` frames and non-zero rotational animation.

The generated `#191` BVH must:

- Import successfully after export.
- Contain `732` frames.
- Map all 20 available Pose JSON bone tracks.
- Emit six root channels and three rotation channels for child joints.
- Contain non-zero rotation outside the first frame.
- Preserve hips translation where the source contains root movement.

The Blender round trip samples the first, middle, and final frames. For mapped bones, the angular difference between the pre-export pose and the re-imported pose must be at most `0.5` degrees. Root translation must match within `0.001` Blender units.

## Deferred Backlog

1. Implement a pure-Python rotational BVH writer using this Blender output as the golden reference. It must preserve hierarchy and frame count, stay within `0.5` degrees for sampled bone rotations, and stay within `0.001` units for root translation.
2. Install Unity 2022.3 LTS and UniVRM after the BVH control path passes.
3. Run UniVRM BVH Converter, Importer, and Viewer against the control and experiment files.
4. Compare UniVRM-produced VRMA with the current `pose_json_to_vrma.py` output in `demo_vrma_vs_pose_json.html`.
5. Add a Unity Editor exporter that bakes `manualCorrections`, `boneOffsets`, and hand gestures into `VrmAnimationExporter` frames.
6. Connect the validated pipeline to Pose Library only after the standalone conversion is repeatable.

## Success Boundary

This phase is complete when the official control and generated `#191` BVH both pass Blender import and round-trip checks. Visual quality, VRMA compatibility, correction-track baking, and production database integration belong to later phases.
