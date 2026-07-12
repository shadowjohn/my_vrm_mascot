# Combat Lab Procedural Pistol Design

## Goal

Turn the supplied colorful pistol reference into a code-native Three.js display prop for Alicia in `combat_lab.html`, reusing the page's existing right-hand weapon attachment and muzzle workflow.

## Scope

- Add one reusable procedural pistol factory in `js/ProceduralPistol.js`.
- Add a `procedural_pistol` choice to the existing combat-lab weapon selector and loader flow.
- Attach the returned `THREE.Group` through the existing `rightHand` path.
- Preserve the existing weapon transform calibration, axes helper, firing, and muzzle world-position behavior.

Out of scope: GLB export, a new weapon framework, projectile or damage redesign, exact texture reconstruction, and changes to the VRM model.

## Model Structure

The factory returns one grip-origin `THREE.Group` composed from existing Three.js primitives:

- frame/body
- slide and upper barrel housing
- barrel opening
- grip
- trigger guard and trigger
- small sights and accent panels
- named muzzle socket

The root exposes `userData.sculptRuntime` maps for nodes, meshes, and sockets. The muzzle socket remains a real child object so existing world-position logic can use it.

## Visual Direction

Use `MeshStandardMaterial` with orange, violet, cyan, magenta, and dark-metal zones derived from the reference. The first version prioritizes silhouette, proportion, recognizable component breaks, and readable color blocking. Fine printed patterns and exact decals are intentionally deferred.

## Integration

`combat_lab.html` imports the factory and adds `procedural_pistol` to its existing weapon selection branch. The current right-hand attachment code remains the source of truth. Only the smallest adapter needed to identify the procedural model and its muzzle socket is added.

## Failure Handling

- If the right-hand bone is missing, retain the page's existing error path.
- If the factory fails, surface the error through the combat lab's current status/error mechanism.
- If the muzzle socket is unavailable, preserve the existing hand-position fallback.

## Verification

1. Run the smallest available syntax/static checks for the new module and modified page.
2. Open `combat_lab.html`, load Alicia, and select the procedural pistol.
3. Verify right-hand attachment, orientation, scale, axes-helper calibration, and muzzle position.
4. Capture a browser screenshot and compare silhouette/color blocking against the supplied reference.

## Acceptance Criteria

- Alicia can select and hold the procedural pistol in `combat_lab.html`.
- The model is recognizable as the supplied pistol reference at normal combat-lab distance.
- Existing weapon choices and combat behavior remain functional.
- The muzzle socket follows the pistol and feeds the existing firing-origin path.
