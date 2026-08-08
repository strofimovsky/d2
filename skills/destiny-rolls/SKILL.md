---
name: destiny-rolls
description: Assess Destiny 2 weapon rolls, postmaster drops, vault cleanup candidates, and keep/shred decisions using the authenticated local `destiny` CLI, complete Bungie ItemReusablePlugs data, the current manifest, and exact-hash light.gg data. Use for PvP or PvE rolls, god rolls, DIM-style keep decisions, postmaster triage, inventory cleanup, locking or moving drops, Bungie API inventory access, dcli manifest issues, and persistent Destiny CLI authentication.
---

# Destiny Rolls

## Load Preferences and Safety Policy

Before rating, read the first existing player-preference file:

1. `$D2_PREFERENCES`
2. `~/.config/d2/preferences.md`
3. `config/preferences.local.md` in the current repository
4. `config/preferences.example.md` in the current repository
5. Legacy `~/.config/d2/preferences.yaml` when no Markdown profile exists

Interpret the Markdown as natural language. Apply its mode, input method,
scoring priorities, grading expectations, build preferences, source choices,
and presentation style. Do not require fixed headings or field names. Explicit
instructions in the current request override preference prose for that request.

Before mutating inventory, separately read the first existing action policy:

1. `$D2_ACTIONS`
2. `~/.config/d2/actions.yaml`
3. `config/actions.local.yaml` in the current repository
4. `config/actions.example.yaml` in the current repository

Never infer lock, move, delete, unlock, or armor-triage permission from
free-form prose. If preferences are absent, ask for unclear recommendation
choices. If the action policy is absent, invalid, ambiguous, or disabled,
perform no mutation. Respect `hard_blocks` even when a standing preference
would otherwise favor the action.

## Enforce the Current Era

The permanent current sandbox is **Monument of Triumph / Update 9.7.0**. Treat
previous-season, previous-episode, and previous-year information as obsolete by
default. Revalidate exact item hash, frame, perk pool, perk behavior,
acquisition, artifact, and armor interactions against Monument-era sources.
Prefer sources updated after June 9, 2026. Exclude an older claim when current
validation is unavailable.

## Inspect Complete Instance Rolls

Use the bundled strict inspector for every owned-roll assessment:

```bash
INSPECTOR="${CODEX_HOME:-$HOME/.codex}/skills/destiny-rolls/scripts/inspect_rolls.py"
python3 "$INSPECTOR" hunter --location postmaster
python3 "$INSPECTOR" hunter --location inventory --non-masterworked
python3 "$INSPECTOR" hunter --location equipped --non-masterworked
python3 "$INSPECTOR" all --location vault --search "Weapon Name"
```

The inspector fetches a fresh profile, requires Bungie's `ItemReusablePlugs`
component (`310`) for owned random-roll columns, lists every option and option
count, discovers the masterwork dynamically, and fails closed when assessment
would be active-only. Read `references/bungie-data.md` for component semantics,
response joins, plug-source caveats, and named bucket hashes. Do not replace the
inspector with `destiny inventory`; that command's `perks` field contains only
active plugs.

If postmaster output looks too small, compare raw items in the **Lost Items**
Postmaster bucket (`DestinyInventoryBucketDefinition` hash `215593132`) and run
`dclim` before concluding. Some Monument sockets legitimately contain one
option; accept that only when `ItemReusablePlugs` explicitly contains the entry.

For each instance:

1. Fetch the component set listed in `references/bungie-data.md` fresh.
2. Read all per-instance options from `itemComponents.reusablePlugs` for core
   random-roll socket indexes 1-4.
3. Resolve every plug through current `DestinyInventoryItemDefinition` data.
4. Discover the masterwork from an active plug named `Tier N: STAT` or
   `Masterworked: STAT`; never assume a fixed socket index.
5. Enumerate every valid combination and judge the best combination for each
   requested mode, not merely the selected perks.
6. Refuse final assessment if `ItemReusablePlugs`, a required random-roll column,
   option counts, or masterwork direction cannot be established.

## Use Current Roll Evidence

Use this authority order:

1. Fresh Bungie profile for the exact owned instance and selectable perks.
2. Current Bungie manifest for definitions and possible pools.
3. Official Monument/9.7.0 documentation for sandbox and acquisition.
4. Exact-hash light.gg page for theorycrafter and popularity context.
5. Monument-era D2Foundry, Data Compendium, Aegis, and current testing.

Open every rated weapon's exact page:

```text
https://www.light.gg/db/items/ITEM_HASH/
```

Record mode-specific theorycrafter picks, popular combinations and percentages,
individual perk/masterwork popularity, and sample size when shown. Confirm the
page is the exact Monument revision. Direct retrieval can return HTTP 402; use a
rendered Browser/Chrome session in that case. Public roll data does not require
light.gg sign-in.

The third-party Parse Light API is optional. Use it only when the active
preference prose opts in and `PARSE_API_KEY` exists. Treat its structured
popularity/review response as a collection aid, not as official data or a bulk
light.gg database. It does not currently separate popular trait combinations
into PvP and PvE, so it cannot replace the rendered exact-hash page and current
mode-specific evaluation.

Popularity is supporting evidence, not proof. State when light.gg validation is
unavailable and never award 5/5 from popularity alone.

Treat a source labeled "god roll" or "best build" as a discovery lead. The roll
may be interesting and worth evaluating, but the label is not a grade. Verify
the exact Monument item hash and assess all five dimensions before deciding.

## Grade Five Dimensions

First require a real current role for the weapon and archetype. Then grade:

1. Barrel, string, or launcher barrel
2. Magazine, battery, fletching, guard, or equivalent
3. Trait column 3
4. Trait column 4
5. Masterwork stat direction

The current upgrade tier level is not a dimension because it is upgradeable.
Origin traits, frames, mods, and tier interactions can break ties but do not
rescue bad core dimensions.

Apply the input method and mode priorities expressed in the preference prose.
For PvE, name the role and distinguish burst, total reserves, crit dependence,
setup complexity, subclass feedback, and neutral uptime.

Use these formats:

```text
S-tier 5/5 PvP - WEAPON
Best selectable roll: BARREL / MAG / TRAIT 1 / TRAIT 2 / MASTERWORK
Why: concise reason covering the use case and all five dimensions.
Locked: verified true | not changed by policy
```

```text
4/5 PvE - WEAPON
Best selectable roll: BARREL / MAG / TRAIT 1 / TRAIT 2 / MASTERWORK
Missing: one suboptimal dimension
Locked: verified true | false | not changed by policy
```

Do not call a strong trait pair a complete god roll. Follow the reporting
threshold described in preferences, unless the current request asks for broader
detail.

## Apply Inventory Actions Safely

Use only the structured action policy for locking and movement permissions.
Under public fallback defaults, perform no mutation. A direct current request
can authorize a one-pass exception only when it does not violate a hard block.

- Act only on exact `itemInstanceId` values from the fresh profile.
- Space lock calls by at least 0.25 seconds and verify afterward.
- Pull postmaster items with `PullFromPostmaster`, confirm them on-character,
  optionally lock, then use `TransferItem` to vault.
- Check matching weapon-slot capacity; restore any temporary unlocked,
  unequipped shuttle item.
- Parse Bungie's `ErrorStatus`, then verify every target from one new raw profile.
- Never silently broaden character/location scope.
- Treat crafted, exotic, locked, rare, and sentimental items as manual review
  before any destructive action.
- Remember that DIM tags are DIM-owned; Bungie's API can lock but cannot tag.

For a quick character cleanup, inspect unmasterworked non-exotics in inventory
and equipment plus every non-exotic postmaster weapon. Do not include vault
unless requested. Evaluate modes selected by the request/preferences, then apply
preference-based report/keep expectations and action-policy lock/movement
thresholds independently.

## Setup Reference

Read `references/setup.md` when authentication fails, `destiny` is missing, the
manifest is stale, dcli needs explanation, or the workflow must be installed.
