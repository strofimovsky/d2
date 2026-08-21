# Repeatable Routines

## Quick Character Cleanup

Interpret this request as:

- Every unmasterworked, non-exotic weapon carried or equipped by the named
  character
- Every non-exotic weapon in that character's postmaster, regardless of
  masterwork state
- No vault scan unless explicitly requested

Fresh read-only pass:

```bash
python3 scripts/inspect_rolls.py hunter --location inventory --non-masterworked
python3 scripts/inspect_rolls.py hunter --location equipped --non-masterworked
python3 scripts/inspect_rolls.py hunter --location postmaster
```

Then:

1. Independently evaluate all hidden combinations for both PvP and PvE when
   requested, including mechanics, synergy, build fit, and player fit.
2. Assign provisional grades before looking at popularity.
3. Check exact-hash light.gg for every provisional keeper plus uncertain or
   surprising rejection, then reconcile disagreements through gameplay analysis.
4. Apply the active preferences' report and keep expectations.
5. Lock only the scores permitted by the action policy and current request.
6. Pull qualifying postmaster items to the character and transfer them to vault
   only when the movement policy permits it.
7. Transfer qualifying on-character items directly to vault when permitted.
8. Verify exact IDs, lock states, final locations, and restored shuttle items.

If the user explicitly says `4+ move to vault`, move both 5/5 and 4/5 keepers,
but preserve the action policy's independent lock thresholds unless explicitly
overridden for that pass without violating a hard block.

## Fresh Character Postmaster Assessment

```bash
python3 scripts/inspect_rolls.py hunter --location postmaster
python3 scripts/inspect_rolls.py warlock --location postmaster
```

If the result looks too small:

1. Inspect raw character inventory items in the **Lost Items** Postmaster bucket
   (`DestinyInventoryBucketDefinition` hash `215593132`).
2. Compare the raw count with the game.
3. Run `dclim`, or the path configured in `DCLIM`.
4. Rerun the inspector before rating anything.

Never say the postmaster is empty/full from a stale manifest-derived table.

## Compare Copies

For each exact copy:

1. Enumerate all four random-roll columns and masterwork.
2. Select its best valid PvP or PvE combination.
3. Compare those optimized copies, not currently selected perks.
4. Identify redundancy only after considering alternate modes/build roles.
5. Pull a fresh profile again before locking, moving, or deleting.

## Remove Non-Crafted Copies Of Unlocked Recipes

Use this only when enabled by the active player preferences:

```bash
destiny craftables all --json
destiny inventory all --kind weapon --json
```

Join each unlocked recipe to owned weapons by exact item hash. Preserve shaped
instances and exclude same-name variants with different hashes. Every ordinary
non-crafted exact-hash match is a cleanup candidate regardless of roll. Record
its location and instance ID for DIM or manual deletion, then verify any tag or
inventory mutation separately.

## Find a Weapon Account-Wide

```bash
python3 scripts/inspect_rolls.py all --location all --search "Weapon Name"
```

Search vault, every character's inventory/equipment, and every postmaster.
Report owner and location explicitly. Do not infer that a missing prior instance
was deleted until the exact instance ID is absent account-wide.

## Move Locked Postmaster Weapons to Vault

1. Pull a fresh profile and select only currently locked postmaster weapons.
2. Check the matching kinetic/energy/heavy character slot has room.
3. If necessary, temporarily vault one unlocked and unequipped carried weapon.
4. Call `PullFromPostmaster` for each exact instance.
5. Confirm the item is on the character.
6. Call `TransferItem` with `transferToVault: true`.
7. Restore any temporary shuttle weapon.
8. Verify all targets from one new raw profile.

Do not use `TransferItem` directly on a postmaster item; Bungie exposes a
separate pull action.

## Bungie Mutation Endpoints

Lock:

```text
POST /Platform/Destiny2/Actions/Items/SetLockState/
{state, itemId, characterId, membershipType}
```

Pull from postmaster:

```text
POST /Platform/Destiny2/Actions/Items/PullFromPostmaster/
{itemReferenceHash, stackSize, itemId, characterId, membershipType}
```

Transfer between character and vault:

```text
POST /Platform/Destiny2/Actions/Items/TransferItem/
{itemReferenceHash, stackSize, transferToVault, itemId, characterId, membershipType}
```

Use numeric 64-bit IDs in JSON, space calls conservatively, inspect Bungie's
`ErrorStatus`/response payload, and verify afterward. HTTP success alone is not
proof that the requested state persisted.

## DIM Tags

DIM tags are DIM-owned state and cannot be changed through Bungie's item API.
Options:

- Use an authenticated DIM browser session to tag exact instances.
- Generate/import a DIM wishlist for hash/perk matching.

Locking through Bungie is cross-client and is the preferred safety operation.

## Armor Quick Clean

Use `armor_triage.quick_storage_rule` from the action policy. If armor triage is
disabled or its rule is null, make no armor changes. Move matching non-equipped
armor to vault only when requested and permitted, without changing locks. This
is a triage rule, not a final armor-picker result. Before deleting armor,
account for:

- Current armor archetype and set bonuses
- Exotic slot constraints
- Full-build stat totals and breakpoints
- Whether a four-piece set or two two-piece bonuses is preferable
- Local targets in `private/BUILD_NOTES.md`, when present

An armor-picker pass is still needed for final set construction.

## Safety Checklist

- Fresh profile pulled immediately before action
- Exact scope and character confirmed
- Component 310 present
- Exact item hash/version checked
- Every qualifying instance ID recorded
- Slot capacity checked
- Only intended items locked/moved
- Temporary items restored
- Final raw profile verification completed
- No crafted, exotic, or locked item treated as automatic shred
