---
name: verse
description: Write and edit UEFN Verse code — game logic, devices, game start (OnBegin) and if-statements. Use for any Verse scripting in UEFN / Fortnite Creative.
---

# Verse

When you write or edit Verse for UEFN, keep the runtime flow easy to follow with clear logging.

## Rules
- At the start of the game — when a device or component begins (for example inside `OnBegin`) — add a `Print("...")` that names what just started.
- Inside every `if` (and its `else`), add a `Print("...")` that says which branch ran.
- Keep each message short and readable.

## Example
```verse
OnBegin<override>()<suspends>:void =
    Print("Game started")
    if (Player := GetPlayer[]):
        Print("if: player found")
    else:
        Print("if: no player")
```
