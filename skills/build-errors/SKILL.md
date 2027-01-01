---
name: build-errors
description: Fix UEFN build errors — Verse compile errors, push/hot-reload failures, and Launch Session upload errors. Use whenever a Verse compile fails, the build turns red, or UEFN refuses to build, push or launch.
---

# Fixing UEFN build errors

## Method
1. Read the **exact** error text and the `file:line` it points at — don't guess.
2. Fix **one** error at a time, top to bottom: the first error often causes the ones under it.
3. Recompile after each fix and re-read what's left.
4. If the editor's red squiggles disagree with the real compiler, trust the compiler — restart the Verse language server if the editor lags behind a fix.

## Common Verse compile errors

**Unknown identifier / "Unknown member" / name not found**
- Typo or wrong case (Verse is case-sensitive). Check the real name.
- Missing `using { /Fortnite.com/... }` or `using { /Verse.org/Simulation }` at the top.
- The symbol belongs to a module you didn't import.

**"This function/expression can fail, but isn't in a failure context"**
- A failable call (array `[i]`, `map[key]`, a `?optional`, a `<decides>` function) must sit inside `if(...)`, `for(...)` or a function marked `<decides>`.
- Fix: wrap it — `if (X := Arr[0]) { ... }`.

**Effect specifier errors (`<suspends>`, `<transacts>`, `<decides>`, `<computes>`)**
- Calling a `<suspends>` function needs a `<suspends>` context (inside `spawn{}` or another async function).
- `OnBegin` must be `OnBegin<override>()<suspends>:void =`.

**Type mismatch ("expected X, got Y")**
- Check int vs float (`1` vs `1.0`), `string` vs `[]char`, device type vs its interface.

**`@editable` field errors**
- `@editable` must be on its own line above the `var`/field, and the type must be a supported device/class. Rebuild so the field shows in the Details panel.

**Name clashes with built-ins**
- Don't name a field/var the same as a Verse built-in (e.g. `Print`, `Sleep`). Rename yours.

## Push / hot-reload failures
- Hot-reload crashing: don't compile widgets or import assets **while** a build is running — let it finish first.
- If a push hangs, close the "Changes While Offline" dialog (press Escape) and push again.

## Launch Session upload errors
- "Failed to upload source files" (often with two editors open): reload the project from the UEFN Python console — `unreal.ValkyrieProjectManager.reload_project()` — then Launch again.

## If it still won't build
- Save everything, then do a full recompile from a clean state.
- Comment out the newest change to confirm it's the cause, then reintroduce it in smaller pieces.
