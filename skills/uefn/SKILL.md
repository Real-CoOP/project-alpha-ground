---
name: uefn
description: What UEFN (Unreal Editor for Fortnite) is, what creative devices are, and how a Fortnite island is built, wired and published. Use when explaining UEFN, devices, event binding, or Fortnite Creative basics.
---

# UEFN — Unreal Editor for Fortnite

## What UEFN is
UEFN is Epic's desktop editor, built on Unreal Engine, for making Fortnite islands (maps). You build a level with meshes, materials, lighting, VFX and audio; add gameplay with creative **devices** and **Verse** code; play-test it from the editor (Play-In-Editor or Launch Session with real Fortnite clients); then publish the island so players can load it by its island code.

## What devices are
Devices are ready-made gameplay building blocks. You drop one into the level and set it up in the Details panel — simple logic needs no code. Each device does one job and talks to other devices through events.

Common ones: Player Spawn Pad, Item Granter, Trigger, Timer, Capture Area, Button, Billboard / HUD Message, Class Selector, Mutator Zone, Conditional Button, Team Settings & Inventory, Vending Machine, Sequencer.

Each device has three things:
- **Options** — its settings in the Details panel (a Timer's duration, an Item Granter's item list).
- **Functions** (receivers) — actions you send TO it: Timer → *Start*, Item Granter → *Grant Item*.
- **Events** (senders) — things it announces: Timer → *On Success*, Button → *On Interacted*, Trigger → *On Triggered*.

## How it works — wiring
You connect devices with **Direct Event Binding**: take an event on a sender device and point it at a function on a receiver device.
Example: Button *On Interacted* → Item Granter *Grant Item*. No code needed.

For logic beyond what devices offer (custom rules, loops, saved player data, UI), use **Verse**: a Verse device holds `@editable` references to other devices, calls their functions, and subscribes to their events.

## Build & publish flow
1. Create or open a project in UEFN.
2. Build the world — geometry, assets, lighting.
3. Place devices, set their options, wire their events (or write Verse).
4. Launch Session to play-test with real Fortnite clients.
5. Publish the island → get the code players use in Fortnite.
