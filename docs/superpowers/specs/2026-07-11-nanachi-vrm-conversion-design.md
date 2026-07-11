# Nanachi VRM 1.0 Conversion Design

## Goal

Convert the local `DimitriyArts / Nanachi | Made in abyss` Blender source into a reproducible, local-only VRM 1.0 avatar with a valid T-Pose, humanoid mapping, one source-backed expression, and spring bones. Compare the result with the existing Nanachi VRM 0.0 on VRoid Hub without redistributing either binary.

## Source And Rights Boundary

- Source page: <https://sketchfab.com/3d-models/nanachi-made-in-abyss-081b710e909f4172af5b47ff7cba33e3>
- Model author: `DimitriyArts`
- Asset license: Creative Commons Attribution 4.0 (`CC BY 4.0`)
- Required attribution: `Nanachi | Made in abyss by DimitriyArts, licensed under CC BY 4.0.`
- The asset license permits modification, commercial use, and redistribution with attribution.
- The model depicts a copyrighted `Made in Abyss` character. This phase is local-only and does not approve public or commercial release of the character derivative.
- Blender, GLB, VRM, screenshots, and comparison binaries remain under ignored `local_assets/characters/` and never enter Git or a release package.

## Existing Inputs

```text
local_assets/characters/nanachi-source/
  source/nanachi export2.blend
  textures/
  nanachi_relinked.blend
  nanachi_poc.glb
```

`nanachi_relinked.blend` is the conversion input. The original source and relinked source are immutable inputs.

Observed source characteristics:

- Blender 4.5.5 LTS can open the file.
- One armature contains 72 bones, including IK controls, fingers, eyes, ears, side hair, back hair, and tail chains.
- The body has `smile` and undocumented `Key 2` shape keys.
- The current rest pose has arms down and is not a valid VRM T-Pose.
- The model faces Blender `+X`, is offset from the origin, and has a world-space height of about `12.30 m` despite using metric scene units.
- The VRM Add-on for Blender is not currently installed.

## Chosen Approach

Use Blender 4.5 with the official VRM Add-on for Blender and a repository script executed in Blender background mode. The script configures the existing add-on data model and invokes its exporter; it does not implement or inject VRM/glTF extensions itself.

The add-on is installed through the official Blender Extensions flow. Its installed version is recorded in the conversion report so a later run can reproduce the environment.

Rejected alternatives:

- Unity Humanoid plus UniVRM: valid but adds a currently absent Unity toolchain.
- Manual GLB extension injection: too brittle for humanoid validation, expressions, and spring bones.
- Replacing the source with an existing Nanachi VRM: does not test conversion of the selected CC BY model.

## Files And Outputs

Repository files:

```text
scripts/build_nanachi_vrm.py       Blender-side conversion entry point
scripts/inspect_vrm.py             stdlib GLB/VRM metadata inspector
scratch/test_nanachi_vrm.py        focused output validation
```

Ignored generated files:

```text
local_assets/characters/nanachi-source/nanachi_vrm_source.blend
local_assets/characters/nanachi-source/nanachi_dimitriyarts.vrm
local_assets/characters/nanachi-source/conversion_report.json
local_assets/characters/nanachi-source/comparison_report.json
local_assets/characters/nanachi-vroid-reference/model.vrm
local_assets/characters/nanachi_dimitriyarts/model.vrm
local_assets/characters/nanachi_dimitriyarts/character.json
```

The exporter writes a temporary VRM first. The validated file atomically replaces `nanachi_dimitriyarts.vrm`; a failed run leaves the previous valid output untouched.

## Geometry Normalization And T-Pose

The conversion operates on a copy of the relinked scene:

1. Remove cameras, lights, animation actions, and non-model scene objects from the export copy.
2. Bake the current evaluated deform state before removing IK constraints.
3. Remove only zero-weight IK controls after checking all mesh vertex groups. Weighted helper bones remain.
4. Rotate the model `-90 degrees` around Blender Z so its current `+X` front becomes Blender `-Y`, which the VRM Add-on exports as VRM 1.0 `+Z` front.
5. Pose both arm chains horizontally from the shoulders, with straight elbows and neutral wrists.
6. Straighten both leg chains while retaining the source foot/toe direction.
7. Bake every mesh and relative shape-key state through the posed Armature modifier, then apply the evaluated pose as the new rest pose so meshes and bones overlap in the exported initial state. Topology-changing modifiers before Armature are applied first; later modifiers are disabled only during coordinate capture.
8. Scale uniformly until the final visible mesh height is `1.20 m`.
9. Move the model so the lowest visible mesh point is `Z = 0` and the horizontal center is within `0.02 m` of the origin.
10. Keep the uniform orientation/scale/grounding transform on the parent armature when applying it to data would shift parented meshes. Validate the exported VRM for normalized, positive transforms instead of forcing a destructive Blender object transform.

T-Pose validation uses world-space bone vectors after conversion:

- Upper and lower arms are within `5 degrees` of horizontal.
- Left and right arm vectors point away from the torso.
- Elbow bend is at most `5 degrees`.
- Upper and lower legs are within `8 degrees` of vertical.
- The head and torso face the same forward direction.

## Humanoid Mapping

The source names describe joints inconsistently, so mapping follows topology and observed head/tail positions rather than labels alone.

| VRM 1.0 bone | Source bone |
| --- | --- |
| `hips` | `spine` |
| `spine` | `spine.001` |
| `chest` | `spine.002` |
| `upperChest` | `spine.003` |
| `neck` | `neck` |
| `head` | `head` |
| `leftEye` / `rightEye` | `eye.L` / `eye.R` |
| `leftShoulder` / `rightShoulder` | `shoulder.L` / `shoulder.R` |
| `leftUpperArm` / `rightUpperArm` | `elbow.L` / `elbow.R` |
| `leftLowerArm` / `rightLowerArm` | `arm.L` / `arm.R` |
| `leftHand` / `rightHand` | `hand.L` / `hand.R` |
| `leftUpperLeg` / `rightUpperLeg` | `thigh.L` / `thigh.R` |
| `leftLowerLeg` / `rightLowerLeg` | `foot.L` / `foot.R` |
| `leftFoot` / `rightFoot` | `top.L` / `top.R` |
| `leftToes` / `rightToes` | `top2.L` / `top2.R` |

Each non-thumb finger has only two source segments. To preserve the VRM parent requirements, they map to proximal and intermediate; no distal bone is declared.

| VRM 1.0 fingers per side | Source bones per side |
| --- | --- |
| thumb metacarpal, thumb proximal | `thumb1`, `thumb2` |
| index proximal, index intermediate | `finger11`, `finger12` |
| middle proximal, middle intermediate | `finger21`, `finger22` |
| ring proximal, ring intermediate | `finger31`, `finger32` |
| little proximal, little intermediate | `finger41`, `finger42` |

The exporter validator must report every required VRM 1.0 humanoid bone and no duplicate assignments.

## Expressions And Look At

- Bind `body` mesh shape key `smile` at weight `1.0` to the VRM 1.0 preset expression `happy`.
- Do not bind the undocumented `Key 2` shape key.
- Do not synthesize blink or lip-sync morphs in this PoC; the source has no verified targets for them.
- Map both eye bones and configure VRM bone-based Look At.
- Expression validation sets `happy` to `1.0`, confirms the morph target changes, then restores it to `0.0`.

## Spring Bones And Colliders

Create these independent VRM 1.0 spring groups:

| Spring | Joint chain | Behavior |
| --- | --- | --- |
| `Ear.L` | `ear1.L` through `ear4.L` | firm with light gravity |
| `Ear.R` | `ear1.R` through `ear4.R` | firm with light gravity |
| `SideHair.L` | `twis.L`, `twis.L.001` | medium drag and gravity |
| `SideHair.R` | `twis.R`, `twis.R.001` | medium drag and gravity |
| `BackHair` | `back2`, `back3`, `back4` | soft, gravity-biased |
| `Tail` | `tail1` through `tail5` | softest group with the largest joint radius |

Create sphere colliders attached to `head`, `spine.003`, and `spine`. All spring groups use only the collider groups needed to keep their chain out of the nearby head, torso, or hips. Collider dimensions are expressed in normalized model meters and are included in the conversion report.

The single `back` bone is not included because it does not provide a usable multi-joint chain. Spring parameters remain explicit constants in the conversion script so they can be calibrated without changing exporter logic.

## Metadata

Write VRM 1.0 metadata with:

- Name: `Nanachi - DimitriyArts conversion PoC`
- Version: `1.0-local-poc`
- Authors: `DimitriyArts`; conversion attribution to `FeatherMountain / 3wa.tw`
- Source URL: the Sketchfab source page
- License URL: <https://creativecommons.org/licenses/by/4.0/>
- Avatar permission: `everyone`, matching CC BY 4.0; local-only handling is enforced by this project's storage and release policy rather than misrepresenting the upstream license
- Commercial, modification, and redistribution flags reflect CC BY 4.0, while the free-text note states that character-IP clearance is outside this conversion and public release remains blocked by project policy.

## VRoid Hub Reference Comparison

Reference model:

<https://hub.vroid.com/characters/7039632196356685943/models/8115980022315001300>

The reference is VRM 0.0, permits avatar use and modification, and prohibits redistribution. It is a different Nanachi model and is used only as a behavior baseline.

Acquire it only through the normal user-visible VRoid Hub download flow. If login or confirmation is required, the user completes that step. No API bypass, page scraping, or disabled-download workaround is permitted.

`scripts/inspect_vrm.py` produces a local JSON comparison covering:

- VRM version and file size
- visible bounds and avatar height
- humanoid bone coverage
- expression presets and morph binding counts
- spring count, joint count, collider count, and chain names
- material, mesh, primitive, texture, and morph-target counts
- load result in the project's current Three.js/three-vrm runtime

Visual comparison reuses `character_pool.html`; no new comparison UI is added. Playwright loads each model sequentially with the same viewport, camera, neutral pose, and one shared approved motion, then saves local-only screenshots.

The comparison is descriptive, not a requirement to duplicate the reference model's topology or parameter counts.

## Character Pool Integration

After all conversion checks pass, copy the output to `local_assets/characters/nanachi_dimitriyarts/model.vrm` and create its local metadata record:

- ID: `nanachi_dimitriyarts`
- Status: `testing` during visual comparison, then `approved` after runtime, expression, motion, and spring checks pass
- Source and author: Sketchfab URL and `DimitriyArts`
- License: CC BY 4.0 attribution plus the character-IP warning
- Motion profile: `vrm_humanoid_v1`

The model remains local-only even when compatibility status is `approved`.

## Failure Handling

- Missing VRM Add-on: fail before changing the copied scene and print the official installation requirement.
- Missing source bone, mesh, texture, or `smile` shape key: fail with the exact missing name.
- Invalid required humanoid mapping or T-Pose: do not export the final file.
- VRM exporter validation errors: preserve the temporary file and report for diagnosis, but do not replace the last valid VRM.
- Runtime load failure: keep the Character Pool record at `testing` and retain Alicia as the active fallback.
- Reference download unavailable through the normal flow: finish the local conversion, record reference comparison as blocked, and wait for a user-supplied legitimate download.

## Verification And Acceptance

The PoC is complete when all conditions hold:

1. One documented Blender command regenerates the VRM from `nanachi_relinked.blend`.
2. Source `.blend` files and existing GLB remain byte-for-byte unchanged.
3. Output visible height is between `1.15 m` and `1.25 m`, feet are within `0.01 m` of ground, and horizontal centering is within `0.02 m`.
4. T-Pose angle checks pass.
5. `VRMC_vrm` has `specVersion: 1.0` and all required humanoid mappings.
6. `happy` binds to `body:smile`; no undocumented expression is exported.
7. `VRMC_springBone` contains the six named spring groups and three collider nodes.
8. The current Three.js/three-vrm runtime loads the model without application errors.
9. The shared test motion visibly drives both arms and legs without inverted joints.
10. Character Pool fallback still returns to Alicia if the Nanachi VRM is moved or rejected.
11. The VRoid Hub comparison report and matched-camera screenshots exist when the legitimate reference file is available.
12. No `.blend`, `.glb`, `.vrm`, reference binary, or generated screenshot is staged by Git.

## Out Of Scope

- Creating new blink, phoneme, emotion, or corrective shape keys
- Repainting textures or converting materials to a custom MToon look
- Public distribution or commercial rights clearance for the character IP
- Unity or UniVRM setup
- A general-purpose arbitrary Blender-to-VRM converter
- A new browser comparison page
