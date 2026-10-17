# Destiny 2 Agent Instructions

## Non-Negotiable Perk-Combination Rule

- For every owned random-roll weapon assessment, enumerate and evaluate the
  complete Cartesian product of all selectable barrel/string,
  magazine/battery/fletching, trait 1, and trait 2 options returned by Bungie's
  `ItemReusablePlugs` component (`310`), together with the masterwork. This rule
  applies even when the user names one perk pair or the currently selected
  perks appear conclusive.
- Checking each perk column separately is not sufficient. Choose the best valid
  whole-roll combination for every requested PvP/PvE role, and base grading,
  comparison, locking, movement, and cleanup decisions on that optimum.
- If any random-roll column or its cross-column combinations cannot be proved
  complete, refuse the assessment and do not mutate the item.

## Required Reading

Before any Destiny task:

1. Load player preferences and the separate action policy using
   `docs/CUSTOMIZATION.md`.
2. Read `docs/ROLL_ASSESSMENT.md`.
3. Read `docs/ROUTINES.md` when inventory will change.
4. Read `docs/TROUBLESHOOTING.md` when data or authentication looks wrong.

Treat `docs/META_SNAPSHOT.md` and ignored `private/` files as history, never as
live inventory truth.

If no preference file exists, ask which mode/input method applies. If no valid
action policy exists, do not mutate inventory.

## Agent-Led Setup

When asked to set up the repository, do not hand the player a list of shell
commands. Perform the mechanical setup directly:

1. Preserve any existing local configuration and credentials.
2. Create ignored local preferences and action policy from the public examples,
   asking concise gameplay and safety questions only when needed.
3. Install the CLI and skill with `scripts/install.sh`.
4. Install or locate `dclim`, then update and verify the manifest.
5. Guide Bungie application and OAuth steps interactively. Keep secrets out of
   chat, logs, command arguments, and tracked files.
6. Verify persistent refresh, manifest resolution, complete perk inspection,
   and a read-only inventory request.

Ask the player only for browser approval, secure credential entry, operating
system permission, or choices that cannot be inferred safely.

## Permanent Sandbox Boundary

- The current and forever season is **Monument of Triumph / Update 9.7.0**.
- Assume information from every prior season, episode, expansion year, or
  pre-Monument guide does **not** apply unless it is explicitly revalidated.
- Same-name weapons may now have different hashes, frames, perk pools, tier
  behavior, champion properties, or acquisition paths.
- Old build guides may rely on retired artifacts, old armor stats/set rules,
  changed abilities, or obsolete damage values.
- Prefer post-June 9, 2026 sources. If an older source is necessary, verify each
  material claim against the current manifest, Update 9.7.0, and live behavior.
- Never use historical seasonal memory to fill a current-data gap silently.

## Mandatory Data Rules

- Pull fresh Bungie profile data every time the user asks. Do not reuse a prior
  JSON dump, CLI table, inventory count, or previous answer.
- For owned random-roll assessment, Bungie's `ItemReusablePlugs` component
  (`310`) is mandatory. See `skills/destiny-rolls/references/bungie-data.md`.
  Enumerate every option in barrel/string, magazine/battery/fletching, trait 1,
  and trait 2.
- Refuse assessment if reusable-plug data is absent or a random-roll column
  cannot be proved complete.
- Use the exact item hash/version when opening light.gg. Same-name revisions can
  have different perk pools.
- Before consulting popularity or theorycrafter picks, independently analyze the
  current archetype and role, each perk's mechanics and uptime, all selectable
  perk combinations, whole-roll synergy, build fit, input method, and tradeoffs.
  Assign a provisional grade that can be defended without external roll labels.
- Treat exact-hash light.gg as an important independent signal after that pass,
  not a last resort and not the verdict. Reconcile disagreements by revisiting
  gameplay mechanics; never replace the explanation with popularity or a pick
  icon.
- Treat a source titled "god roll" or "best build" as a discovery lead. Its roll
  may be interesting and worth evaluating, but the title is not proof that it is
  current, S-tier, or 5/5. Confirm Monument coverage and the exact item hash,
  then grade the underlying choices normally.
- If the postmaster appears emptier than the game, inspect raw items whose
  `bucketHash` is the **Lost Items** Postmaster bucket
  (`DestinyInventoryBucketDefinition` hash `215593132`), then update the local
  manifest with `dclim`.
- Keep character inventory, equipment, postmaster, and shared vault scopes
  explicit. Do not mix characters.
- When the user says "compare," optimize every copy independently across all
  selectable combinations, then compare those best possible rolls.

## Preference-Driven Roll Policy

- Read game mode, input method, scoring priorities, build taste, and reporting
  expectations from the active free-form preference Markdown.
- Read lock, move, delete, unlock, and armor-triage permissions only from the
  structured action policy. Never infer mutation permission from prose.
- `S-tier 5/5` requires a relevant weapon/archetype plus optimal or equivalently
  optimal barrel/string, magazine/battery/fletching, trait 1, trait 2, and
  masterwork stat direction for the selected role and input method.
- Report why all five dimensions qualify. Lock only when the action policy and
  current request/context permit it, then verify `locked: true`.
- Label a one-miss roll `4/5`, identify the missing dimension, and follow the
  player's reporting preference and the action policy's separate lock threshold.
- A strong trait pair is not automatically a 5/5.
- Current upgrade tier is irrelevant because it is upgradeable. Masterwork stat
  direction remains roll-defining.
- "Tiered" includes natural tier drops, crafted weapons, and weapons that can be
  upgraded into the tier system.
- Do not delete, recommend deleting, or unlock crafted, exotic, locked, rare, or
  sentimental items without manual review.

## PvE Policy

- Name the intended role: general add clear, subclass loop, endgame neutral
  play, champion coverage, special/heavy DPS, or team support.
- Apply the active profile's setup-complexity, survivability, ease-of-use, and
  build-synergy priorities rather than assuming one universal play style.
- Distinguish perks that work from sustained damage or neutral play from perks
  requiring repeated kill/reload or weapon-swap setup.
- Do not overrate redundant elemental verbs.

## Inventory Mutation Rules

- Act only on exact `itemInstanceId` values from the fresh profile.
- Never mutate inventory under `config/actions.example.yaml` or when the action
  policy is missing, invalid, or ambiguous.
- Lock calls must be spaced by at least 0.25 seconds and verified afterward.
- Postmaster items should be pulled with `PullFromPostmaster`, then locked on the
  character when permitted, then moved with `TransferItem` to the vault.
- Check destination weapon-slot capacity before pulling from postmaster. If a
  temporary shuttle is needed, use an unlocked, unequipped item and restore it.
- Parse Bungie's API result body, not only HTTP success. Verify every final
  location and lock state from one fresh raw profile response.
- Do not silently broaden scope. "Hunter" means Hunter unless the user says
  account-wide; "on person" includes inventory and equipped slots, not vault.

## Source Hierarchy

1. Fresh Bungie profile for owned instances and selectable perks.
2. Current Bungie manifest for item definitions and possible pools.
3. Official Bungie patch/activity documentation for sandbox and acquisition.
4. Exact-hash light.gg page for theorycrafter and popularity context.
5. D2Foundry, Destiny Data Compendium, Aegis analysis, and current community
   testing as secondary evidence.

Popularity is evidence of use, not proof of quality. If light.gg returns HTTP
402, use a rendered browser session; public item pages do not require sign-in.
The player-facing reason should lead with mechanics, synergy, and fit. Mention
light.gg only where its agreement or disagreement materially informs confidence.
