# Nanachi VRM 1.0 Conversion Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reproducibly convert the local DimitriyArts Nanachi Blender source into a local-only VRM 1.0 with a normalized T-Pose, humanoid mapping, `happy` expression, Look At, spring bones, Character Pool integration, and a matched comparison against the permitted VRoid Hub reference.

**Architecture:** A Blender background script edits a fresh copy of `nanachi_relinked.blend` and delegates VRM serialization to the official VRM Add-on. A stdlib inspector reads VRM/GLB JSON chunks for deterministic validation and VRM 0.0 versus 1.0 comparison. Existing Character Pool controls and motions provide runtime QA; no new frontend is added.

**Tech Stack:** Blender 4.5.5 LTS, VRM Add-on for Blender, Python stdlib, existing Flask Character Pool, existing Three.js / `@pixiv/three-vrm`, Playwright CLI.

---

## File Map

- Create `scripts/inspect_vrm.py`: inspect VRM 0.0/1.0 metadata, humanoid, expressions, springs, accessor bounds, and asset counts.
- Create `scripts/build_nanachi_vrm.py`: normalize the source, bake the T-Pose, configure the add-on, export atomically, and write a conversion report.
- Create `scratch/test_nanachi_vrm.py`: synthetic inspector tests plus opt-in local Blender integration checks.
- Modify `README.md` and `history.md` only after the generated avatar passes runtime QA.

Generated `.blend`, `.vrm`, JSON reports, reference files, and screenshots stay under ignored `local_assets/`.

### Task 1: Add The VRM Inspector

**Files:**
- Create: `scripts/inspect_vrm.py`
- Create: `scratch/test_nanachi_vrm.py`

- [ ] **Step 1: Write the failing synthetic test**

Build JSON-only VRM 1.0 and VRM 0.0 GLBs in `TemporaryDirectory` and assert this public result shape:

```python
one = inspect_vrm(vrm1_path)
assert one["vrmVersion"] == "1.0"
assert one["humanoidBones"] == {"hips": "hips"}
assert one["expressionPresets"] == {"happy": 1}
assert one["springBone"] == {
    "springs": 1, "joints": 1, "colliders": 1,
    "colliderGroups": 1, "names": ["Tail"],
}
assert one["bounds"]["height"] == 1.2

zero = inspect_vrm(vrm0_path)
assert zero["vrmVersion"] == "0.0"
assert zero["humanoidBones"] == {"hips": "hips"}
assert zero["expressionPresets"] == {"joy": 0}
assert zero["springBone"]["names"] == ["Tail"]
```

The test helper writes GLB with `struct.pack("<4sII", b"glTF", 2, length)` and one `0x4E4F534A` JSON chunk.

- [ ] **Step 2: Run the test to verify RED**

```powershell
python scratch\test_nanachi_vrm.py
```

Expected: FAIL because `scripts.inspect_vrm` does not exist.

- [ ] **Step 3: Implement the stdlib inspector**

Use this header parser and no new dependency:

```python
def read_glb_json(path):
    raw = Path(path).read_bytes()
    magic, version, length = struct.unpack_from("<4sII", raw, 0)
    if magic != b"glTF" or version != 2 or length != len(raw):
        raise ValueError(f"Invalid GLB header: {path}")
    offset = 12
    while offset + 8 <= len(raw):
        size, chunk_type = struct.unpack_from("<II", raw, offset)
        offset += 8
        chunk = raw[offset:offset + size]
        offset += size
        if chunk_type == 0x4E4F534A:
            return json.loads(chunk.decode("utf-8").rstrip(" \t\r\n\0"))
    raise ValueError(f"GLB JSON chunk not found: {path}")
```

`inspect_vrm(path)` must:

- resolve humanoid node indexes to node names;
- normalize VRM 0.0 preset names to lowercase;
- count VRM 1.0 springs/joints/colliders/groups and VRM 0.0 bone/collider groups;
- derive bounds from POSITION accessor `min`/`max` values;
- report file bytes and node/mesh/material/texture/image counts;
- reject files without `VRMC_vrm` or `VRM`.

CLI behavior:

```powershell
python scripts\inspect_vrm.py model.vrm
python scripts\inspect_vrm.py model-a.vrm model-b.vrm --output comparison_report.json
```

Two inputs write `{ "left": ..., "right": ... }`; no invented score.

Accessor bounds are a structural comparison only. Character Pool's runtime camera fit is authoritative when node transforms make raw accessor bounds misleading.

- [ ] **Step 4: Run GREEN checks**

```powershell
python scratch\test_nanachi_vrm.py
python -m py_compile scripts\inspect_vrm.py scratch\test_nanachi_vrm.py
```

Expected: `PASS test_nanachi_vrm` and exit `0`.

- [ ] **Step 5: Commit**

```powershell
git add -- scripts\inspect_vrm.py scratch\test_nanachi_vrm.py
git commit -m "test: add vrm metadata inspector"
```

### Task 2: Prepare A Normalized T-Pose Blend

**Files:**
- Create: `scripts/build_nanachi_vrm.py`
- Modify: `scratch/test_nanachi_vrm.py`

- [ ] **Step 1: Add a failing `--integration` test**

Run Blender against the real ignored source with `--prepare-only` and assert the report:

```python
result = subprocess.run([
    str(BLENDER), "--background", str(SOURCE), "--python", str(BUILDER), "--",
    "--prepare-only", "--output-blend", str(output_blend), "--report", str(report),
], cwd=ROOT, capture_output=True, text=True, timeout=300)
assert result.returncode == 0, result.stdout + result.stderr
payload = json.loads(report.read_text(encoding="utf-8"))
assert 1.15 <= payload["bounds"]["height"] <= 1.25
assert abs(payload["bounds"]["min"][2]) <= 0.01
assert payload["tPose"]["maxArmHorizontalErrorDegrees"] <= 5
assert payload["tPose"]["maxElbowBendDegrees"] <= 5
assert payload["tPose"]["maxLegVerticalErrorDegrees"] <= 8
assert payload["tPose"]["maxPoseBakeError"] <= 0.0001
assert payload["shapeKeys"]["body"] == ["Basis", "smile", "Key 2"]
assert payload["sourceSha256Before"] == payload["sourceSha256After"]
assert output_blend.is_file()
```

- [ ] **Step 2: Run RED**

```powershell
python scratch\test_nanachi_vrm.py --integration
```

Expected: FAIL because `scripts/build_nanachi_vrm.py` does not exist.

- [ ] **Step 3: Add source contracts and exact humanoid constants**

The builder must fail before mutation if `Armature`, `body`, `body:smile`, any mapped bone, or any packed image is missing.

```python
IK_CONTROLS = {"handIK.L", "handIK.R", "topIK.L", "topIK.R"}
HUMANOID_MAP = {
    "hips": "spine", "spine": "spine.001", "chest": "spine.002",
    "upper_chest": "spine.003", "neck": "neck", "head": "head",
    "left_eye": "eye.L", "right_eye": "eye.R",
    "left_shoulder": "shoulder.L", "right_shoulder": "shoulder.R",
    "left_upper_arm": "elbow.L", "right_upper_arm": "elbow.R",
    "left_lower_arm": "arm.L", "right_lower_arm": "arm.R",
    "left_hand": "hand.L", "right_hand": "hand.R",
    "left_upper_leg": "thigh.L", "right_upper_leg": "thigh.R",
    "left_lower_leg": "foot.L", "right_lower_leg": "foot.R",
    "left_foot": "top.L", "right_foot": "top.R",
    "left_toes": "top2.L", "right_toes": "top2.R",
    "left_thumb_metacarpal": "thumb1.L", "left_thumb_proximal": "thumb2.L",
    "right_thumb_metacarpal": "thumb1.R", "right_thumb_proximal": "thumb2.R",
}
for side, suffix in (("left", "L"), ("right", "R")):
    for finger, number in (("index", 1), ("middle", 2), ("ring", 3), ("little", 4)):
        HUMANOID_MAP[f"{side}_{finger}_proximal"] = f"finger{number}1.{suffix}"
        HUMANOID_MAP[f"{side}_{finger}_intermediate"] = f"finger{number}2.{suffix}"
```

- [ ] **Step 4: Implement T-Pose preparation**

Reuse Blender operators and `mathutils`; do not rewrite skinning:

```python
def align_pose_bone(armature, bone_name, target_world_direction):
    pose_bone = armature.pose.bones[bone_name]
    head = armature.matrix_world @ pose_bone.head
    tail = armature.matrix_world @ pose_bone.tail
    rotation = (tail - head).normalized().rotation_difference(
        Vector(target_world_direction).normalized()
    )
    pivot = Matrix.Translation(head)
    pose_bone.matrix = armature.matrix_world.inverted() @ (
        pivot @ rotation.to_matrix().to_4x4() @ pivot.inverted()
        @ armature.matrix_world @ pose_bone.matrix
    )
    bpy.context.view_layer.update()
```

Processing order is fixed:

1. Clear actions, shape-key animation, cameras, lights, and non-model objects. Zero every shape-key value and every pose bone `matrix_basis` after removing all ten IK/copy-rotation constraints.
2. For each mesh, apply topology-changing modifiers that occur before its Armature modifier, in stack order. `NurbsPath.004` has only an unused Basis key, so remove that key before applying Solidify. Preserve the weighted `arm.L.001` and `arm.R.001` helper bones.
3. Disable remaining non-Armature modifiers during pose-coordinate capture. This keeps evaluated vertex counts equal to writable mesh/key data.
4. Rotate the model root `-90 degrees` around Blender Z.
5. Align left shoulder/upper arm/lower arm/hand to `+X`; right chain to `-X`.
6. Align both upper/lower legs to Blender `-Z`; retain source foot/toe direction.
7. Before writing anything, capture every mesh's armature-only evaluated local coordinates for Basis and for each relative shape-key state. Obtain a fresh dependency-graph evaluation per state and call `to_mesh_clear()` every time.
8. Write the captured Basis/key coordinates, restore key values to zero, then select all pose bones and call `bpy.ops.pose.armature_apply(selected=False)`. Re-enable the remaining non-Armature modifiers.
9. Compare the pre-bake posed evaluated geometry with post-bake rest geometry. Fail if any mesh exceeds `0.0001` Blender units or loses vertices/shape keys.
10. Scan all vertex groups, then remove only the four zero-weight IK controls.
11. Keep global orientation/scale/grounding on the parent armature object: uniform height `1.20 m`, horizontal center at origin, lowest visible point `Z = 0`. Do not blindly `transform_apply()` the armature because it shifts parented meshes with nontrivial transforms; VRM export normalization is checked on the final binary.
12. Save `nanachi_vrm_source.blend` and write bounds, angles, pose-bake errors, shape keys, removed controls, and source hashes to the report.

- [ ] **Step 5: Run GREEN and commit**

```powershell
python scratch\test_nanachi_vrm.py --integration
git add -- scripts\build_nanachi_vrm.py scratch\test_nanachi_vrm.py
git commit -m "feat: prepare Nanachi VRM T-pose"
```

### Task 3: Export VRM 1.0 Through The Official Add-on

**Files:**
- Modify: `scripts/build_nanachi_vrm.py`
- Modify: `scratch/test_nanachi_vrm.py`

- [ ] **Step 1: Install and probe the official extension**

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --command extension install -s -e vrm
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' --background --python-expr "import bpy; assert hasattr(bpy.ops.export_scene, 'vrm'); print('VRM_ADDON_OK')"
```

Expected: `VRM_ADDON_OK`.

- [ ] **Step 2: Extend the integration test and verify RED**

```python
summary = inspect_vrm(output_vrm)
assert summary["vrmVersion"] == "1.0"
required = {
    "hips", "spine", "head", "leftUpperArm", "rightUpperArm",
    "leftLowerArm", "rightLowerArm", "leftHand", "rightHand",
    "leftUpperLeg", "rightUpperLeg", "leftLowerLeg", "rightLowerLeg",
    "leftFoot", "rightFoot",
}
assert required <= summary["humanoidBones"].keys()
assert len(summary["humanoidBones"].values()) == len(set(summary["humanoidBones"].values()))
```

Run `python scratch\test_nanachi_vrm.py --integration`; expect failure because export is not implemented.

- [ ] **Step 3: Configure VRM metadata, mapping, and Look At**

```python
extension = armature.data.vrm_addon_extension
extension.spec_version = "1.0"
meta = extension.vrm1.meta
meta.vrm_name = "Nanachi - DimitriyArts conversion PoC"
meta.version = "1.0-local-poc"
meta.authors.clear()
meta.authors.add().value = "DimitriyArts"
meta.authors.add().value = "FeatherMountain / 3wa.tw"
meta.references.clear()
meta.references.add().value = SOURCE_URL
meta.copyright_information = "Nanachi | Made in abyss by DimitriyArts"
meta.third_party_licenses = "CC BY 4.0 model license; Made in Abyss character rights are not granted."
meta.avatar_permission = "everyone"
meta.commercial_usage = "corporation"
meta.credit_notation = "required"
meta.allow_redistribution = True
meta.modification = "allowModificationRedistribution"
meta.other_license_url = "https://creativecommons.org/licenses/by/4.0/"

human_bones = extension.vrm1.humanoid.human_bones
human_bones.filter_by_human_bone_hierarchy = True
for property_name, source_bone in HUMANOID_MAP.items():
    getattr(human_bones, property_name).node.bone_name = source_bone
errors = list(human_bones.error_messages())
if errors:
    raise ValueError("Invalid humanoid mapping: " + "; ".join(errors))

look_at = extension.vrm1.look_at
look_at.type = "bone"
look_at.offset_from_head_bone = (0.0, -0.08, 0.18)
```

- [ ] **Step 4: Export atomically**

Export with `bpy.ops.export_scene.vrm()` to `nanachi_dimitriyarts.tmp.vrm`, inspect that file, then use `os.replace()` to publish `nanachi_dimitriyarts.vrm`. Preserve the previous valid VRM on any failure and record `extension.addon_version`.

- [ ] **Step 5: Run GREEN and commit**

```powershell
python scratch\test_nanachi_vrm.py --integration
python scripts\inspect_vrm.py local_assets\characters\nanachi-source\nanachi_dimitriyarts.vrm
git add -- scripts\build_nanachi_vrm.py scratch\test_nanachi_vrm.py
git commit -m "feat: export Nanachi as VRM 1.0"
```

### Task 4: Add `happy` And Spring Bones

**Files:**
- Modify: `scripts/build_nanachi_vrm.py`
- Modify: `scratch/test_nanachi_vrm.py`

- [ ] **Step 1: Add failing output assertions**

```python
summary = inspect_vrm(output_vrm)
assert summary["expressionPresets"] == {"happy": 1}
assert summary["springBone"]["names"] == [
    "Ear.L", "Ear.R", "SideHair.L", "SideHair.R", "BackHair", "Tail",
]
assert summary["springBone"]["springs"] == 6
assert summary["springBone"]["joints"] == 20
assert summary["springBone"]["colliders"] == 3
assert summary["springBone"]["colliderGroups"] == 3
```

Run `python scratch\test_nanachi_vrm.py --integration`; expect missing expression/spring failures.

- [ ] **Step 2: Bind the verified source expression**

```python
happy = extension.vrm1.expressions.preset.happy
happy.morph_target_binds.clear()
bind = happy.morph_target_binds.add()
bind.node.mesh_object_name = "body"
bind.index = "smile"
bind.weight = 1.0
```

Do not bind `Key 2`, blink, or phoneme presets.

- [ ] **Step 3: Add explicit collider and spring constants**

```python
COLLIDERS = {
    "Head": ("head", (0.0, -0.03, 0.10), 0.16),
    "Chest": ("spine.003", (0.0, 0.0, 0.0), 0.18),
    "Hips": ("spine", (0.0, 0.0, 0.0), 0.16),
}
SPRINGS = [
    ("Ear.L", ["ear1.L", "ear2.L", "ear3.L", "ear4.L"], 1.20, 0.35, 0.10, 0.020, ["Head"]),
    ("Ear.R", ["ear1.R", "ear2.R", "ear3.R", "ear4.R"], 1.20, 0.35, 0.10, 0.020, ["Head"]),
    ("SideHair.L", ["twis.L", "twis.L.001"], 0.80, 0.45, 0.25, 0.025, ["Head", "Chest"]),
    ("SideHair.R", ["twis.R", "twis.R.001"], 0.80, 0.45, 0.25, 0.025, ["Head", "Chest"]),
    ("BackHair", ["back2", "back3", "back4"], 0.65, 0.50, 0.30, 0.030, ["Chest"]),
    ("Tail", ["tail1", "tail2", "tail3", "tail4", "tail5"], 0.55, 0.35, 0.35, 0.035, ["Hips"]),
]
```

Use the add-on's collection helpers:

```python
spring_bone = extension.spring_bone1
collider = spring_bone.add_collider(bpy.context, armature)
collider.node.bone_name = bone_name
collider.shape_type = "Sphere"
collider.shape.sphere.offset = offset
collider.shape.sphere.radius = radius

group = spring_bone.add_collider_group()
group.vrm_name = group_name
group.add_collider().collider_uuid = collider.uuid

spring = spring_bone.add_spring()
spring.vrm_name = spring_name
joint = spring.add_joint()
joint.node.bone_name = joint_name
joint.stiffness = stiffness
joint.drag_force = drag
joint.gravity_power = gravity
joint.gravity_dir = (0, 0, -1)
joint.hit_radius = hit_radius
spring.add_collider_group().collider_group_uuid = group.uuid
```

Clear existing spring collections before adding fixed groups so reruns are deterministic.

- [ ] **Step 4: Run GREEN and commit**

```powershell
python scratch\test_nanachi_vrm.py --integration
git diff --check
git add -- scripts\build_nanachi_vrm.py scratch\test_nanachi_vrm.py
git commit -m "feat: add Nanachi expression and spring bones"
```

### Task 5: Import The Converted Model Into Character Pool

**Files:**
- Generated only: `local_assets/characters/nanachi_dimitriyarts/**`

- [ ] **Step 1: Start or reuse the server**

```powershell
try {
  Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8765/api/characters -TimeoutSec 3 | Out-Null
} catch {
  Start-Process -FilePath python -ArgumentList 'server.py' -WorkingDirectory 'D:\mytools\my_vrm_mascot' -WindowStyle Hidden
}
```

- [ ] **Step 2: Import through the existing API**

```powershell
$form = @{
  id = 'nanachi_dimitriyarts'
  name = 'Nanachi / DimitriyArts'
  author = 'DimitriyArts'
  sourceUrl = 'https://sketchfab.com/3d-models/nanachi-made-in-abyss-081b710e909f4172af5b47ff7cba33e3'
  license = 'CC BY 4.0; attribution required. Made in Abyss character rights are not granted; local-only project use.'
  allowCommercialUse = 'true'
  allowRedistribution = 'true'
  allowModification = 'true'
  motionProfile = 'vrm_humanoid_v1'
  status = 'testing'
  model = (Get-Item -LiteralPath 'local_assets\characters\nanachi-source\nanachi_dimitriyarts.vrm')
}
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8765/api/characters/import' -Form $form
```

Expected: ID `nanachi_dimitriyarts`, status `testing`.

- [ ] **Step 3: Verify the pool and Git boundary**

```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/characters | ConvertTo-Json -Depth 6
git status --short
git ls-files -- '*.vrm' '*.blend' '*.glb'
```

Expected: the API lists Nanachi and Git lists no generated model binary.

### Task 6: Acquire And Inspect The VRoid Hub Reference

**Files:**
- Generated only: `local_assets/characters/nanachi-vroid-reference/model.vrm`
- Generated only: `local_assets/characters/nanachi-source/comparison_report.json`

- [ ] **Step 1: Use the normal VRoid Hub flow**

Open <https://hub.vroid.com/characters/7039632196356685943/models/8115980022315001300>. Reconfirm avatar use/download and modification are allowed and redistribution is prohibited. Complete login or confirmation in the visible browser, then place the download at:

```text
local_assets/characters/nanachi-vroid-reference/model.vrm
```

If the current site no longer permits download, record the page state and stop this task only; never bypass it.

- [ ] **Step 2: Generate the local comparison report**

```powershell
python scripts\inspect_vrm.py `
  local_assets\characters\nanachi-source\nanachi_dimitriyarts.vrm `
  local_assets\characters\nanachi-vroid-reference\model.vrm `
  --output local_assets\characters\nanachi-source\comparison_report.json
```

Expected: left is VRM 1.0 and right is VRM 0.0; both summaries include humanoid, expressions, springs, bounds, and asset counts.

- [ ] **Step 3: Add the reference as a local testing record**

Use the existing import API with ID `nanachi_vroid_reference`, `status=testing`, `allowRedistribution=false`, and the exact current VRoid Hub metadata. Do not activate it by default.

### Task 7: Runtime And Matched Visual QA

**Files:**
- Generated only: local screenshots and local character metadata

- [ ] **Step 1: Test both models in the existing Character Pool**

Open `http://127.0.0.1:8765/character_pool.html`. For each model, load neutral pose and run existing `walk` (`davinci2_walking.vrma`) plus `attack` (`punch_right.vrma`). Check feet, knees, shoulders, elbows, wrists, tail, ears, and side hair.

- [ ] **Step 2: Capture matched screenshots with Playwright**

Use one desktop viewport and the unchanged Character Pool camera. Save:

```text
local_assets/characters/nanachi-source/compare_dimitriyarts_neutral.png
local_assets/characters/nanachi-source/compare_dimitriyarts_walk.png
local_assets/characters/nanachi-source/compare_vroid_neutral.png
local_assets/characters/nanachi-source/compare_vroid_walk.png
```

Expected: nonblank canvas, model fits the camera, no inverted limbs, and no application console errors.

- [ ] **Step 3: Exercise expression and spring runtime data**

From the browser context, set converted Nanachi's `happy` expression to `1`, render, then restore it to `0`. Let `walk` run for at least three seconds and confirm the loaded VRM exposes a spring-bone manager with the six configured springs.

Temporarily rename the local converted VRM, reload a primary active-character page, and confirm it falls back to Alicia once. Restore the file immediately after the check.

- [ ] **Step 4: Approve only after all checks pass**

```powershell
$body = @{
  status = 'approved'
  testResults = @{
    nanachi_vrm_v1 = @{
      tPose = 'ok'; humanoid = 'ok'; happy = 'ok'; lookAt = 'ok'
      springBone = 'ok'; walk = 'ok'; attack = 'ok'
    }
  }
} | ConvertTo-Json -Depth 6
Invoke-RestMethod -Method Patch `
  -Uri 'http://127.0.0.1:8765/api/characters/nanachi_dimitriyarts' `
  -ContentType 'application/json' -Body $body
```

Keep `testing` and record the exact failed feature if any check fails.

### Task 8: Document And Verify

**Files:**
- Modify: `README.md`
- Modify: `history.md`

- [ ] **Step 1: Add the reproducible command to README**

```powershell
& 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe' `
  --python-exit-code 1 `
  --background local_assets\characters\nanachi-source\nanachi_relinked.blend `
  --python scripts\build_nanachi_vrm.py -- `
  --output-blend local_assets\characters\nanachi-source\nanachi_vrm_source.blend `
  --output-vrm local_assets\characters\nanachi-source\nanachi_dimitriyarts.vrm `
  --report local_assets\characters\nanachi-source\conversion_report.json
```

Keep the CC BY attribution and character-IP warning beside the command.

- [ ] **Step 2: Record actual results in history**

Record measured VRM versions, sizes, humanoid coverage, expression and spring counts, runtime status, and visible comparison findings. If Task 6 was blocked, state that directly instead of implying comparison succeeded.

- [ ] **Step 3: Run final verification**

```powershell
python scratch\test_nanachi_vrm.py
python scratch\test_nanachi_vrm.py --integration
python scratch\test_character_pool_api.py
node scratch\test_character_pool_client.mjs
node scratch\test_active_character_pages.mjs
python -m py_compile scripts\build_nanachi_vrm.py scripts\inspect_vrm.py scratch\test_nanachi_vrm.py
git diff --check
git status --short
git ls-files -- '*.vrm' '*.blend' '*.glb'
```

Expected: every focused check passes; only intended scripts/tests/docs are tracked; generated model assets remain ignored.

- [ ] **Step 4: Commit**

```powershell
git add -- README.md history.md
git commit -m "docs: record Nanachi VRM conversion"
```

## Completion Gate

- One Blender command regenerates the VRM from the immutable relinked source.
- The output is VRM 1.0 and passes T-Pose, humanoid, `happy`, Look At, spring, runtime, and fallback checks.
- Character Pool status becomes `approved` only after visual QA.
- Reference comparison is either completed through the permitted flow or explicitly reported as blocked.
- Git contains scripts, tests, and docs only, never third-party model binaries.
