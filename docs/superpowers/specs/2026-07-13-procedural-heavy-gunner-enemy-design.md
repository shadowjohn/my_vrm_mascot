# Procedural Heavy Gunner Enemy Design

## Suitability

The 360x360 single-view reference is conditional: it supports a stylized real-time blockout, not an exact humanoid reconstruction. Accepted limits are hidden back-side details, facial likeness, deforming skin, and VRM-compatible skeletal animation.

Scores: isolation 3/3, silhouette 3/3, depth inference 2/3, primitive decomposition 3/3, material procedurality 3/3, occlusion risk 1/3, interaction fit 2/3.

## Blockout Contract

The model must read as a short, broad heavy gunner from the front three-quarter view. Critical systems are the oversized helmet/head, broad green armored torso, bent short legs, forward-held six-barrel gun, and shoulder/boot spikes. Flat green, brown, skin, dark metal, and pale spike materials are sufficient for this pass.

The model is an action-ready `THREE.Group` with stable root, limb, gun, muzzle, collider, and death pivots exposed through `userData.sculptRuntime`. It provides the minimum `scene`, `update(dt)`, and humanoid bone lookup adapter already consumed by Combat Lab enemy AI.

## Integration

Add one button that calls a procedural enemy spawn function. Reuse the existing enemy array, patrol/shoot state machine, health billboard, raycast hitbox, damage, death rotation, and respawn flow. Do not replace the three existing VRM enemies or refactor the AI system.

The enemy adapter uses simple pivot rotation for a blockout walk cycle. The gun muzzle socket replaces the right-hand fallback for tracer origin when available.

## Verification

Static contract test covers factory export, action-ready runtime maps, UI button, spawn function, and muzzle path. Browser review captures the blockout and a reference/render comparison before further sculpt passes unlock.
