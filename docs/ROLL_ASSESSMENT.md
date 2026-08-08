# Weapon Roll Assessment

## Monument-Only Rule

This workflow targets the permanent **Monument of Triumph / Update 9.7.0**
sandbox. Pre-Monument roll guides are not baseline evidence. They frequently
refer to old versions with different item hashes, frames, pools, archetype tuning,
origin traits, champion behavior, or acquisition.

Prefer sources published or updated after June 9, 2026. When using any older
source, verify every relevant claim against the current manifest, exact item
hash, official 9.7.0 rules, and current testing. If that verification is not
possible, label the claim historical and exclude it from a 5/5 decision.

## Ground Truth Pipeline

For every assessment:

1. Load the active free-form player preferences and structured action policy
   using `CUSTOMIZATION.md`.
2. Fetch a fresh profile with the component set documented in
   `../skills/destiny-rolls/references/bungie-data.md`.
3. Select exact instances from the requested character/location scope.
4. Read active plugs from `itemComponents.sockets`.
5. Read every instance-specific selectable plug from
   `itemComponents.reusablePlugs`, returned by Bungie's `ItemReusablePlugs`
   component (`310`).
6. Resolve item and plug hashes through the current local
   `DestinyInventoryItemDefinition` manifest table.
7. Enumerate socket indexes 1-4 independently: barrel/string,
   magazine/battery/fletching, trait 1, and trait 2.
8. Discover the masterwork by resolved plug name such as `Tier N: Range` or
   `Masterworked: Stability`; never hard-code its socket index.
9. Confirm the exact weapon revision by item hash.
10. Check that exact hash on light.gg and Monument-era sandbox/acquisition sources.
11. Evaluate every valid trait combination, not only the selected pair.

Use the bundled inspector:

```bash
python3 scripts/inspect_rolls.py hunter --location postmaster
python3 scripts/inspect_rolls.py hunter --location inventory --non-masterworked
python3 scripts/inspect_rolls.py hunter --location equipped --non-masterworked
python3 scripts/inspect_rolls.py all --location vault --search Prosecutor
```

Do not make a final keep/shred/lock decision when `assessmentReady` is false.
Record every option count. A confirmed one-option Monument socket may be valid;
an absent reusable-plug entry is not.

## Strict Five-Part Grade

The prerequisite is that the weapon and archetype have a real current use case.
Then score these five roll dimensions:

1. Barrel, string, or launcher barrel
2. Magazine, battery, fletching, guard, or equivalent
3. Trait column 3
4. Trait column 4
5. Masterwork stat direction

Origin traits, frames, mods, grips, and tier interactions can decide between
equivalent rolls, but a good origin trait does not rescue two bad core slots.

Current upgrade tier is not a scoring dimension. Tier 1 versus Tier 5 can be
upgraded. The masterwork stat itself still matters.

### S-tier 5/5

Use this label only when all five dimensions are optimal or genuine equivalents
for the stated role and input method.

```text
S-tier 5/5 PvP - WEAPON
Best selectable roll: BARREL / MAG / TRAIT 1 / TRAIT 2 / MASTERWORK
Why: concise explanation of all five choices and the weapon's current role.
Locked: verified true | not changed by action policy
```

Lock the exact 5/5 instance only when the active profile permits automatic
locking and the request authorizes inventory action. Verify afterward. Never
promote a roll from the two trait columns alone.

### 4/5

Exactly one meaningful dimension is suboptimal:

```text
4/5 PvE - WEAPON
Best selectable roll: BARREL / MAG / TRAIT 1 / TRAIT 2 / MASTERWORK
Missing: the one suboptimal dimension
Not locked
```

Follow `inventory_mutations.locking.allow_4_of_5` from the action policy; the
public example leaves them unlocked. A direct current request may authorize a
one-pass exception only when it does not violate a hard block.

## Input-Method PvP Priorities

Read the input method and priorities from the active preference prose. A controller
profile commonly values:

- Stability and recoil predictability
- Aim assistance and accuracy-cone support
- Flinch resistance
- Neutral perks that work before the first kill
- Enough range to remain competitive without destroying stability/handling
- Consistency perks such as Zen Moment, Dynamic Sway Reduction, Tap the Trigger,
  Keep Away, Moving Target, Lone Wolf, Opening Shot, Eye of the Storm, Under
  Pressure, and Closing Time when appropriate to the weapon

Do not transfer recommendations between controller and mouse/keyboard without
adjustment. Full Bore and pure range stacking can be a downgrade for a profile
that prioritizes stability or handling.

For special weapons, account for ammo state and current accuracy behavior. For
primary weapons, distinguish neutral duel perks from 6v6 kill-chain perks.

## PvE Priorities

State the role before grading:

- General add clear
- Endgame neutral play
- Subclass/ability engine
- Champion or elemental utility
- Team support
- Special or heavy boss DPS

Apply the player's setup-complexity, ease-of-use, passive-kill, area-control,
and survivability priorities. Sustained-hit perks can be preferable to
kill/reload perks in harder content. Avoid redundant elemental effects when a
damage, healing, ammo, or ability perk would add a separate benefit.

For DPS, separate burst damage, total reserve damage, crit dependence, and setup
complexity. Use the natural-language preference to decide how heavily to
penalize swaps and narrow activation windows.

## Light.gg Use

Open the exact page:

```text
https://www.light.gg/db/items/ITEM_HASH/
```

Record mode-specific theorycrafter picks, popular combinations and percentages,
individual perks, masterwork popularity, and sample size when available.
Popularity is a secondary signal, not proof of a 5/5.

Plain retrieval often returns HTTP 402. Use a rendered Chrome or Codex Browser
session and inspect the public page. If both paths fail, state that light.gg
validation was unavailable.

## Common Assessment Errors

- Reading only active `plugHash` values
- Treating a strong trait pair as a complete god roll
- Ignoring masterwork direction because tier level is upgradeable
- Comparing same-name weapons without checking item hash/version
- Mixing Hunter, Warlock, vault, and postmaster scopes
- Reusing yesterday's inventory or popularity data
- Reusing a pre-Monument god-roll guide for a current same-name weapon
- Treating a "god roll" or "best build" title as a verdict instead of a lead
- Calling a niche or fun roll S-tier without a current role
- Treating light.gg popularity as an objective ranking
- Assuming every random drop has the same number of hidden options
