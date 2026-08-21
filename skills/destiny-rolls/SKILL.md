---
name: destiny-rolls
description: Assess Destiny 2 weapon rolls, postmaster drops, vault cleanup candidates, and keep/shred decisions through independent sandbox, perk-synergy, build-fit, and player-fit analysis, corroborated by complete Bungie ItemReusablePlugs data, the current manifest, and exact-hash light.gg evidence. Use for PvP or PvE rolls, god rolls, DIM-style keep decisions, postmaster triage, inventory cleanup, locking or moving drops, Bungie API inventory access, dcli manifest issues, and persistent Destiny CLI authentication.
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

## Analyze the Roll Before Popularity

Do not outsource the recommendation to light.gg, a wishlist, a perk icon, or a
community label. Before viewing popularity or theorycrafter picks, form a
provisional assessment from current Monument mechanics:

1. Establish the weapon's frame, archetype, RPM, damage type, stat baseline,
   and realistic current role. A good roll on an irrelevant archetype is not
   automatically S-tier.
2. Explain what every relevant selectable perk does now: trigger, benefit,
   duration, likely uptime, dependencies, and cost. Distinguish neutral effects
   from kill, reload, swap, low-ammo, or ability setup.
3. Optimize all selectable combinations. Analyze how the two traits reinforce,
   overlap with, or work against each other; then account for how the support
   columns and masterwork enable range, consistency, handling, recoil, ammo,
   charge time, or damage.
4. Test the combination against the requested build, subclass verbs, Exotic,
   activity, team role, and current artifact when relevant. Do not count a
   redundant elemental verb as synergy merely because its element matches.
5. Apply the player's input method, ease-of-use, forgiveness, setup tolerance,
   and other active preferences.
6. Name the meaningful tradeoff and the strongest alternative combination on
   that weapon or in that role.

Assign a provisional five-part grade only after this pass. The final rationale
must stand on these mechanics even if external popularity data vanished.

## Corroborate with Current Evidence

Use this authority order:

1. Fresh Bungie profile for the exact owned instance and selectable perks.
2. Current Bungie manifest for definitions and possible pools.
3. Official Monument/9.7.0 documentation for sandbox and acquisition.
4. Exact-hash light.gg page for theorycrafter and popularity context.
5. Monument-era D2Foundry, Data Compendium, Aegis, and current testing.

light.gg is an important independent signal, not a last resort and not the
decision-maker. After the provisional analysis, open the exact page:

```text
https://www.light.gg/db/items/ITEM_HASH/
```

For a named weapon or small assessment, check every rated weapon. For a large
cleanup, check every provisional keeper plus uncertain or surprising rejections.
Record mode-specific theorycrafter picks, popular combinations and percentages,
individual perk/masterwork popularity, and sample size when useful. Confirm the
page is the exact Monument revision. Direct retrieval can return HTTP 402; use a
rendered Browser/Chrome session in that case. Public roll data does not require
light.gg sign-in.

Reconcile light.gg with the provisional grade. Agreement raises confidence and
can reveal an overlooked combination. Disagreement requires another mechanics
and build-fit pass; it does not require conformity. Consider availability,
curated rolls, mixed modes, novelty, stale populations, and sample size. Change
the grade only when the re-examination yields a gameplay reason, and state that
reason instead of saying only that light.gg prefers a perk. Do not lead the
answer with popularity or mention light.gg when it adds nothing useful to the
player-facing explanation.

The third-party Parse Light API is optional. Use it only when the active
preference prose opts in and `PARSE_API_KEY` exists. Treat its structured
popularity/review response as a collection aid, not as official data or a bulk
light.gg database. It does not currently separate popular trait combinations
into PvP and PvE, so it cannot replace the rendered exact-hash page and current
mode-specific evaluation.

Popularity is important evidence of actual use, not proof of optimality. State
when required light.gg corroboration was unavailable and never award 5/5 from
popularity alone.

Treat a source labeled "god roll" or "best build" as a discovery lead. The roll
may be interesting and worth evaluating, but the label is not a grade. Verify
the exact Monument item hash and assess all five dimensions before deciding.

## Prove Coverage Before Cleanup

For vault cleanup, DIM junk, or keep/shred work, enumerate all selectable
combinations on every candidate and group useful combinations by gameplay role.
Select the best retained representative for each role before applying any
per-weapon duplicate limit. Never retain the top N scalar scores and infer that
the remaining copies are redundant.

A replacement must be an exact owned instance whose selectable combination
covers the same function with equal or better practical uptime, setup burden,
relevant stats, support columns, and masterwork direction for the active player
profile. Matching type, frame, element, or tier eligibility is not sufficient.
Cross-name cleanup reasons must name the role, replacement weapon, replacement
combination, and why it is equal or better. If any useful candidate role lacks
that proof, exclude the item from the safe deletion/DIM list.

Collections recovery proves only that a fixed-roll Exotic is recoverable. It
does not prove rare use. Keep such Exotics in manual review unless the player
has confirmed the usage assumption for that item.

When the active preference says unlocked crafting supersedes ordinary drops,
request Bungie's fresh `Craftables` component (`1300`). A recipe is unlocked
only when its craftable state is visible and has no failed requirements on at
least one character. Resolve the recipe definition's `crafting.outputItemHash`,
preserve crafted instances, and treat only non-crafted instances of that exact
output hash as redundant without roll grading. Do not fold Adept, Holofoil,
curated, or other same-name hashes into the rule. General manifest craftability
or ownership of a shaped copy is not proof that the current recipe is unlocked.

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
Why: role; perk interaction and uptime; support columns/MW; build and player fit.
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
detail. A valid explanation must answer why this combination works in play; a
light.gg rank, popularity percentage, or wishlist match is never the explanation.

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
