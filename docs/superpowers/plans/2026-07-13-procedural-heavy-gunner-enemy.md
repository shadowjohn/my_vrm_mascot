# Procedural Heavy Gunner Enemy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add one blockout heavy-gunner enemy to Combat Lab without replacing its existing VRM enemies or AI.

**Architecture:** A focused Three.js factory returns an action-ready enemy adapter. Combat Lab adds one spawn entry that feeds the adapter into its current enemy record and shared AI loop.

**Tech Stack:** JavaScript modules, Three.js r180, existing Node contract tests, browser screenshot review.

---

### Task 1: Factory contract and blockout

**Files:**
- Create: `js/ProceduralHeavyGunner.js`
- Modify: `scratch/test_combat_lab.mjs`

- [ ] Add failing assertions for the factory export, `sculptRuntime`, `rightHand`, and `muzzle` socket.
- [ ] Run `node scratch/test_combat_lab.mjs`; expect failure because the module is absent.
- [ ] Implement the minimum grouped primitives for the helmet, head, armor, limbs, gun barrels, spikes, runtime maps, and update adapter.
- [ ] Run `node scratch/test_combat_lab.mjs`; expect PASS.

### Task 2: Combat Lab spawn adapter

**Files:**
- Modify: `combat_lab.html`
- Modify: `scratch/test_combat_lab.mjs`

- [ ] Add failing assertions for `btnSpawnProceduralEnemy`, `spawnProceduralEnemy`, and muzzle socket lookup.
- [ ] Run the contract test and confirm the missing integration failure.
- [ ] Add one UI button and spawn function that creates the existing enemy record shape and reuses health, hitbox, AI, death, and respawn paths.
- [ ] Run the contract test and module syntax check; expect PASS.

### Task 3: Visual blockout gate

**Files:**
- Create: `output/playwright/procedural-heavy-gunner-blockout.png`
- Create: `output/playwright/procedural-heavy-gunner-comparison.png`

- [ ] Start `python server.py` and open the existing Combat Lab.
- [ ] Spawn the procedural enemy and capture a readable three-quarter blockout screenshot.
- [ ] Build a side-by-side comparison with the skill helper and inspect silhouette, proportion, component structure, and critical feature systems.
- [ ] Run `node scratch/test_combat_lab.mjs`, `node --check js/ProceduralHeavyGunner.js`, and `git diff --check`; all must exit 0.
